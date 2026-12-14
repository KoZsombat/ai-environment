import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { DatabaseSync } from 'node:sqlite';
import { createStore, StoreError, type BankStore } from '../lib/store';

const isBadRequest = (error: unknown): boolean => error instanceof StoreError && error.status === 400;

const isErrorWithCode = (status: number, code: string) => (error: unknown): boolean =>
  error instanceof StoreError && error.status === status && error.code === code;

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

  const updated = store.withdraw(account.id, 400);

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

  assert.throws(() => store.withdraw(account.id, 2501), isBadRequest);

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

  for (const amount of invalidAmounts) {
    assert.throws(() => store.deposit(account.id, amount), isBadRequest);
    assert.throws(() => store.withdraw(account.id, amount), isBadRequest);
  }

  assert.equal(store.getAccount(account.id).balanceCents, 0);
  assert.deepEqual(store.listTransactions(account.id), []);
  store.close();
});

test('withdrawal may take the balance down to the overdraft limit', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);

  const limited = store.setOverdraftLimit(account.id, 500);

  assert.equal(limited.overdraftLimitCents, 500);
  assert.equal(store.withdraw(account.id, 1500, 'overdraft-withdrawal').balanceCents, -500);
  assert.equal(store.getAccount(account.id).balanceCents, -500);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => [entry.type, entry.amountCents]),
    [
      ['deposit', 1000],
      ['withdraw', 1500],
    ],
  );
  store.close();
});

test('replaying a withdrawal request id returns the same response without debiting again', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);

  const first = store.withdraw(account.id, 300, 'request-1');
  const replay = store.withdraw(account.id, 300, 'request-1');

  assert.deepEqual(replay, first);
  assert.equal(store.getAccount(account.id).balanceCents, 700);
  assert.equal(store.listTransactions(account.id).length, 2);
  store.close();
});

test('reusing a request id with a different amount conflicts and changes nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 1000);
  store.withdraw(account.id, 300, 'request-1');

  assert.throws(
    () => store.withdraw(account.id, 400, 'request-1'),
    isErrorWithCode(409, 'idempotency_conflict'),
  );

  assert.equal(store.getAccount(account.id).balanceCents, 700);
  assert.equal(store.listTransactions(account.id).length, 2);
  store.close();
});

test('withdrawal past the overdraft limit is rejected and records nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 100);
  store.setOverdraftLimit(account.id, 500);

  assert.throws(
    () => store.withdraw(account.id, 601, 'past-limit'),
    isErrorWithCode(400, 'overdraft_limit_exceeded'),
  );

  assert.equal(store.getAccount(account.id).balanceCents, 100);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => entry.type),
    ['deposit'],
  );
  store.close();
});

test('transfer honours the overdraft limit and is atomic when rejected', () => {
  const store = newStore();
  const from = fundedAccount(store, 'Ann', 100);
  const to = store.createAccount('Bob');
  store.setOverdraftLimit(from.id, 500);

  assert.throws(
    () => store.transfer(from.id, to.id, 601),
    isErrorWithCode(400, 'overdraft_limit_exceeded'),
  );

  assert.equal(store.getAccount(from.id).balanceCents, 100);
  assert.equal(store.getAccount(to.id).balanceCents, 0);
  assert.deepEqual(store.listTransactions(from.id).map((entry) => entry.type), ['deposit']);
  assert.deepEqual(store.listTransactions(to.id), []);

  assert.equal(store.transfer(from.id, to.id, 600).from.balanceCents, -500);
  store.close();
});

test('zero overdraft limit rejects overdrawing and replays change nothing', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 500);
  assert.equal(store.getAccount(account.id).overdraftLimitCents, 0);

  assert.throws(
    () => store.withdraw(account.id, 501, 'too-much'),
    isErrorWithCode(400, 'overdraft_limit_exceeded'),
  );
  assert.equal(store.getAccount(account.id).balanceCents, 500);

  const first = store.withdraw(account.id, 500, 'exact-balance');
  const replay = store.withdraw(account.id, 500, 'exact-balance');

  assert.deepEqual(replay, first);
  assert.equal(store.getAccount(account.id).balanceCents, 0);
  assert.deepEqual(
    store.listTransactions(account.id).map((entry) => entry.type),
    ['deposit', 'withdraw'],
  );
  store.close();
});

test('overdraft limits and request ids are validated', () => {
  const store = newStore();
  const account = fundedAccount(store, 'Ann', 500);

  for (const limit of [-1, 1.5, Number.NaN, Number.POSITIVE_INFINITY, '100', null, undefined]) {
    assert.throws(() => store.setOverdraftLimit(account.id, limit), isBadRequest);
  }
  for (const requestId of ['', '   ', 'x'.repeat(201), 42, null]) {
    assert.throws(() => store.withdraw(account.id, 100, requestId), isBadRequest);
  }

  assert.equal(store.getAccount(account.id).overdraftLimitCents, 0);
  assert.equal(store.getAccount(account.id).balanceCents, 500);
  store.close();
});

test('a legacy database is migrated in place without data loss', () => {
  const directory = mkdtempSync(join(tmpdir(), 'bank-legacy-'));
  const dbPath = join(directory, 'bank.db');
  try {
    const legacy = new DatabaseSync(dbPath);
    legacy.exec(`
      PRAGMA foreign_keys = ON;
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
      INSERT INTO accounts (id, name, balance_cents) VALUES (1, 'Ann', 2500), (2, 'Bob', 0);
      INSERT INTO transactions (account_id, type, amount_cents, created_at)
        VALUES (1, 'deposit', 2500, '2024-01-01T00:00:00.000Z');
    `);
    legacy.close();

    const store = createStore(dbPath);
    assert.equal(store.listAccounts().length, 2);
    const ann = store.getAccount(1);
    assert.equal(ann.name, 'Ann');
    assert.equal(ann.balanceCents, 2500);
    assert.equal(ann.overdraftLimitCents, 0);
    assert.deepEqual(
      store.listTransactions(1).map((entry) => [entry.type, entry.amountCents]),
      [['deposit', 2500]],
    );
    assert.equal(store.createAccount('Cara').id, 3);

    store.setOverdraftLimit(1, 1000);
    const first = store.withdraw(1, 3000, 'legacy-request');
    assert.equal(first.balanceCents, -500);
    assert.equal(first.overdraftLimitCents, 1000);
    assert.deepEqual(store.withdraw(1, 3000, 'legacy-request'), first);
    assert.equal(store.listTransactions(1).length, 2);
    store.close();

    const reopened = createStore(dbPath);
    assert.equal(reopened.getAccount(1).overdraftLimitCents, 1000);
    assert.equal(reopened.getAccount(1).balanceCents, -500);
    assert.deepEqual(reopened.withdraw(1, 3000, 'legacy-request'), first);
    assert.equal(reopened.listTransactions(1).length, 2);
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
    assert.equal(second.getAccount(account.id).overdraftLimitCents, 0);
    assert.equal(second.listTransactions(account.id).length, 1);
    second.close();
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});
