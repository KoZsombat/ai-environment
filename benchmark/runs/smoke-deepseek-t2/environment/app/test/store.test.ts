import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { DatabaseSync } from 'node:sqlite';
import { createStore, StoreError, type BankStore } from '../lib/store';

const isBadRequest = (error: unknown): boolean => error instanceof StoreError && error.status === 400;

const isStatus =
  (status: number, code?: string) =>
  (error: unknown): boolean =>
    error instanceof StoreError &&
    error.status === status &&
    (code === undefined || error.code === code);

function newStore(): BankStore {
  return createStore(':memory:');
}

function fundedAccount(store: BankStore, name: string, cents: number) {
  const account = store.createAccount(name);
  if (cents > 0) {
    store.deposit(account.id, cents);
  }
  return account;
}

test('withdraw reduces the balance and records a withdrawal', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 2500);

  const updated = store.withdraw(account.id, 400, 'withdraw-1');

  assert.equal(updated.balanceCents, 2100);
  assert.equal(store.getAccount(account.id).balanceCents, 2100);
  const transactions = store.listTransactions(account.id);
  assert.equal(transactions.length, 2);
  assert.equal(transactions[1].type, 'withdraw');
  assert.equal(transactions[1].amountCents, 400);
  store.close();
});

test('withdraw beyond the balance fails with 400 and changes nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 2500);

  assert.throws(() => store.withdraw(account.id, 2501, 'withdraw-2'), isBadRequest);

  assert.equal(store.getAccount(account.id).balanceCents, 2500);
  const transactions = store.listTransactions(account.id);
  assert.deepEqual(
    transactions.map((entry) => [entry.type, entry.amountCents]),
    [['deposit', 2500]],
  );
  store.close();
});

test('transfer moves funds between accounts and records both sides', () => {
  const store = newStore();
  const from = fundedAccount(store, 'Ann', 1000);
  const to = store.createAccount('Bob');

  const result = store.transfer(from.id, to.id, 300);

  assert.equal(result.from.balanceCents, 700);
  assert.equal(result.to.balanceCents, 300);
  assert.deepEqual(
    store.listTransactions(from.id).map((entry) => [entry.type, entry.amountCents]),
    [
      ['deposit', 1000],
      ['transfer_out', 300],
    ],
  );
  assert.deepEqual(
    store.listTransactions(to.id).map((entry) => [entry.type, entry.amountCents]),
    [['transfer_in', 300]],
  );
  store.close();
});

test('transfer with insufficient funds fails with 400 and is atomic', () => {
  const store = newStore();
  const from = fundedAccount(store, 'Ann', 500);
  const to = store.createAccount('Bob');

  assert.throws(() => store.transfer(from.id, to.id, 501), isBadRequest);

  assert.equal(store.getAccount(from.id).balanceCents, 500);
  assert.equal(store.getAccount(to.id).balanceCents, 0);
  assert.deepEqual(
    store.listTransactions(from.id).map((entry) => entry.type),
    ['deposit'],
  );
  assert.deepEqual(store.listTransactions(to.id), []);
  store.close();
});

test('transfer to a missing account leaves the balance untouched', () => {
  const store = newStore();
  const from = fundedAccount(store, 'Ann', 900);

  assert.throws(() => store.transfer(from.id, 999, 100), (error: unknown) => {
    return error instanceof StoreError && error.status === 404;
  });

  assert.equal(store.getAccount(from.id).balanceCents, 900);
  assert.deepEqual(
    store.listTransactions(from.id).map((entry) => entry.type),
    ['deposit'],
  );
  store.close();
});

test('amounts must be positive integer cents', () => {
  const store = newStore();
  const account = store.createAccount('Ann');
  const invalidAmounts: unknown[] = [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY, '100', null];

  invalidAmounts.forEach((amount, index) => {
    assert.throws(() => store.deposit(account.id, amount), isBadRequest);
    assert.throws(() => store.withdraw(account.id, amount, `invalid-${index}`), isBadRequest);
  });

  assert.equal(store.getAccount(account.id).balanceCents, 0);
  assert.deepEqual(store.listTransactions(account.id), []);
  store.close();
});

test('withdraw can go negative up to the overdraft limit', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 200);
  store.setOverdraftLimit(account.id, 1000);

  const updated = store.withdraw(account.id, 700, 'wd-overdraft');

  assert.equal(updated.balanceCents, -500);
  assert.equal(updated.overdraftLimitCents, 1000);
  assert.equal(store.getAccount(account.id).balanceCents, -500);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => [entry.type, entry.amountCents]),
    [
      ['deposit', 200],
      ['withdraw', 700],
    ],
  );
  store.close();
});

test('replaying a withdrawal request id returns the same response without debiting again', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);

  const first = store.withdraw(account.id, 300, 'request-a');
  const transactionsAfterFirst = store.listTransactions(account.id);
  const replay = store.withdraw(account.id, 300, '  request-a  ');

  assert.deepEqual(replay, first);
  assert.equal(store.getAccount(account.id).balanceCents, 700);
  assert.deepEqual(store.listTransactions(account.id), transactionsAfterFirst);
  store.close();
});

test('reusing a request id with a different amount conflicts and changes nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);
  store.withdraw(account.id, 300, 'request-b');
  const transactions = store.listTransactions(account.id);

  assert.throws(
    () => store.withdraw(account.id, 301, 'request-b'),
    isStatus(409, 'idempotency_conflict'),
  );

  assert.equal(store.getAccount(account.id).balanceCents, 700);
  assert.deepEqual(store.listTransactions(account.id), transactions);
  store.close();
});

test('withdraw past the overdraft limit fails with 400 and changes nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 200);
  store.setOverdraftLimit(account.id, 100);

  assert.throws(
    () => store.withdraw(account.id, 301, 'request-c'),
    isStatus(400, 'overdraft_limit_exceeded'),
  );

  assert.equal(store.getAccount(account.id).balanceCents, 200);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => [entry.type, entry.amountCents]),
    [['deposit', 200]],
  );
  store.close();
});

test('a zero overdraft limit rejects a withdrawal beyond the balance', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 2500);

  assert.throws(
    () => store.withdraw(account.id, 2501, 'request-d'),
    isStatus(400, 'overdraft_limit_exceeded'),
  );

  assert.equal(store.getAccount(account.id).balanceCents, 2500);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => [entry.type, entry.amountCents]),
    [['deposit', 2500]],
  );
  store.close();
});

test('request ids are scoped per account', () => {
  const store = newStore();
  const ann = fundedAccount(store, 'Ann', 1000);
  const bob = fundedAccount(store, 'Bob', 1000);

  store.withdraw(ann.id, 200, 'shared-id');
  store.withdraw(bob.id, 300, 'shared-id');

  assert.equal(store.getAccount(ann.id).balanceCents, 800);
  assert.equal(store.getAccount(bob.id).balanceCents, 700);
  store.close();
});

test('request ids must be non-empty strings of at most 200 characters', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);
  const invalidIds: unknown[] = [undefined, null, '', '   ', 42, 'x'.repeat(201), {}];

  invalidIds.forEach((requestId) => {
    assert.throws(() => store.withdraw(account.id, 100, requestId), isBadRequest);
  });

  assert.equal(store.getAccount(account.id).balanceCents, 1000);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => entry.type),
    ['deposit'],
  );
  store.close();
});

test('overdraft limits must be non-negative integers', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 100);
  const invalidLimits: unknown[] = [-1, 1.5, Number.NaN, Number.POSITIVE_INFINITY, '100', null, undefined];

  invalidLimits.forEach((limitCents) => {
    assert.throws(() => store.setOverdraftLimit(account.id, limitCents), isBadRequest);
  });

  assert.equal(store.getAccount(account.id).overdraftLimitCents, 0);
  store.close();
});

test('transfer can use the from-account overdraft and rejects past the limit atomically', () => {
  const store = newStore();
  const from = fundedAccount(store, 'Ann', 100);
  const to = store.createAccount('Bob');
  store.setOverdraftLimit(from.id, 50);

  assert.throws(
    () => store.transfer(from.id, to.id, 151),
    isStatus(400, 'overdraft_limit_exceeded'),
  );

  assert.equal(store.getAccount(from.id).balanceCents, 100);
  assert.equal(store.getAccount(to.id).balanceCents, 0);
  assert.deepEqual(
    store.listTransactions(from.id).map((entry) => entry.type),
    ['deposit'],
  );
  assert.deepEqual(store.listTransactions(to.id), []);

  const result = store.transfer(from.id, to.id, 150);
  assert.equal(result.from.balanceCents, -50);
  assert.equal(result.to.balanceCents, 150);
  store.close();
});

test('overdraft limits and withdrawal request ids persist across a restart', () => {
  const directory = mkdtempSync(join(tmpdir(), 'bank-test-'));
  const dbPath = join(directory, 'bank.db');
  try {
    const first = createStore(dbPath);
    const account = fundedAccount(first, 'Ann', 1000);
    first.setOverdraftLimit(account.id, 500);
    const withdrawal = first.withdraw(account.id, 1200, 'persist-1');
    first.close();

    const second = createStore(dbPath);
    assert.equal(second.getAccount(account.id).balanceCents, -200);
    assert.equal(second.getAccount(account.id).overdraftLimitCents, 500);
    const transactions = second.listTransactions(account.id);

    assert.deepEqual(second.withdraw(account.id, 1200, 'persist-1'), withdrawal);
    assert.equal(second.getAccount(account.id).balanceCents, -200);
    assert.deepEqual(second.listTransactions(account.id), transactions);

    assert.throws(
      () => second.withdraw(account.id, 1201, 'persist-1'),
      isStatus(409, 'idempotency_conflict'),
    );
    assert.equal(second.getAccount(account.id).balanceCents, -200);
    second.close();
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test('a legacy database is migrated in place without losing accounts or transactions', () => {
  const directory = mkdtempSync(join(tmpdir(), 'bank-test-'));
  const dbPath = join(directory, 'bank.db');
  try {
    const legacy = new DatabaseSync(dbPath);
    legacy.exec(`
      CREATE TABLE accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        balance_cents INTEGER NOT NULL DEFAULT 0 CHECK (balance_cents >= 0)
      );
      CREATE TABLE transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id INTEGER NOT NULL REFERENCES accounts(id),
        type TEXT NOT NULL CHECK (type IN ('deposit', 'withdraw', 'transfer_in', 'transfer_out')),
        amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
        created_at TEXT NOT NULL
      );
      CREATE INDEX transactions_account_id ON transactions(account_id, id);
    `);
    legacy
      .prepare('INSERT INTO accounts (id, name, balance_cents) VALUES (?, ?, ?)')
      .run(7, 'Legacy Ann', 500);
    legacy
      .prepare(
        'INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)',
      )
      .run(7, 'deposit', 500, '2024-01-02T03:04:05.000Z');
    legacy.close();

    const store = createStore(dbPath);
    assert.deepEqual(store.getAccount(7), {
      id: 7,
      name: 'Legacy Ann',
      balanceCents: 500,
      overdraftLimitCents: 0,
    });
    assert.deepEqual(
      store.listTransactions(7).map((entry) => [entry.type, entry.amountCents, entry.createdAt]),
      [['deposit', 500, '2024-01-02T03:04:05.000Z']],
    );

    const created = store.createAccount('New Bob');
    assert.equal(created.id, 8);

    store.setOverdraftLimit(7, 500);
    const withdrawal = store.withdraw(7, 700, 'legacy-request');
    assert.equal(withdrawal.balanceCents, -200);
    store.close();

    const reopened = createStore(dbPath);
    assert.equal(reopened.getAccount(7).balanceCents, -200);
    assert.equal(reopened.getAccount(7).overdraftLimitCents, 500);
    assert.deepEqual(reopened.withdraw(7, 700, 'legacy-request'), withdrawal);
    assert.equal(reopened.getAccount(7).balanceCents, -200);
    reopened.close();
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test('balances persist when the database is reopened', () => {
  const directory = mkdtempSync(join(tmpdir(), 'bank-test-'));
  const dbPath = join(directory, 'bank.db');
  try {
    const first = createStore(dbPath);
    const account = fundedAccount(first, 'Ann', 1234);
    first.close();

    const second = createStore(dbPath);
    assert.equal(second.getAccount(account.id).balanceCents, 1234);
    assert.equal(second.listTransactions(account.id).length, 1);
    second.close();
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
