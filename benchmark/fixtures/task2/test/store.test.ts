import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { createStore, StoreError, type BankStore } from '../lib/store';

const isBadRequest = (error: unknown): boolean => error instanceof StoreError && error.status === 400;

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
