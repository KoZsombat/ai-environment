import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';

import { openDatabase } from '../lib/db.js';
import {
  ApiError,
  createAccount,
  deposit,
  listAccounts,
  listTransactions,
  transfer,
  withdraw,
} from '../lib/bank.js';
import { dollarsToCents, formatCents } from '../lib/money.js';

function freshDb() {
  return openDatabase(':memory:');
}

test('deposit and withdraw update the balance and record transactions', () => {
  const db = freshDb();
  const account = createAccount(db, 'Alice');

  assert.equal(account.balanceCents, 0);
  const afterDeposit = deposit(db, account.id, 5000);
  assert.equal(afterDeposit.balanceCents, 5000);

  const afterWithdraw = withdraw(db, account.id, 1250);
  assert.equal(afterWithdraw.balanceCents, 3750);

  const transactions = listTransactions(db, account.id);
  assert.deepEqual(
    transactions.map((transaction) => transaction.type),
    ['withdraw', 'deposit']
  );
  assert.deepEqual(
    transactions.map((transaction) => transaction.amountCents),
    [1250, 5000]
  );
});

test('withdraw rejects insufficient funds and leaves the balance untouched', () => {
  const db = freshDb();
  const account = createAccount(db, 'Bob');
  deposit(db, account.id, 1000);

  assert.throws(
    () => withdraw(db, account.id, 1001),
    (error) => error instanceof ApiError && error.status === 400 && /insufficient/i.test(error.message)
  );

  const [unchanged] = listAccounts(db);
  assert.equal(unchanged.balanceCents, 1000);
  assert.deepEqual(
    listTransactions(db, account.id).map((transaction) => transaction.type),
    ['deposit']
  );
});

test('transfer moves funds atomically between accounts', () => {
  const db = freshDb();
  const from = createAccount(db, 'From');
  const to = createAccount(db, 'To');
  deposit(db, from.id, 10000);

  const result = transfer(db, from.id, to.id, 2500);

  assert.equal(result.from.balanceCents, 7500);
  assert.equal(result.to.balanceCents, 2500);
  assert.equal(listAccounts(db).find((account) => account.id === from.id).balanceCents, 7500);
  assert.equal(listAccounts(db).find((account) => account.id === to.id).balanceCents, 2500);

  assert.deepEqual(
    listTransactions(db, from.id).map((transaction) => [transaction.type, transaction.amountCents]),
    [
      ['transfer_out', 2500],
      ['deposit', 10000],
    ]
  );
  assert.deepEqual(
    listTransactions(db, to.id).map((transaction) => [transaction.type, transaction.amountCents]),
    [['transfer_in', 2500]]
  );
});

test('failed transfer due to insufficient funds changes neither balance nor ledger', () => {
  const db = freshDb();
  const from = createAccount(db, 'From');
  const to = createAccount(db, 'To');
  deposit(db, from.id, 500);

  assert.throws(
    () => transfer(db, from.id, to.id, 501),
    (error) => error instanceof ApiError && error.status === 400 && /insufficient/i.test(error.message)
  );

  assert.equal(listAccounts(db).find((account) => account.id === from.id).balanceCents, 500);
  assert.equal(listAccounts(db).find((account) => account.id === to.id).balanceCents, 0);
  assert.deepEqual(
    listTransactions(db, from.id).map((transaction) => transaction.type),
    ['deposit']
  );
  assert.deepEqual(listTransactions(db, to.id), []);
});

test('amounts must be positive integer cents', () => {
  const db = freshDb();
  const account = createAccount(db, 'Carol');

  for (const invalid of [0, -1, -100, 1.5, 0.5, Number.NaN, Number.POSITIVE_INFINITY, '100', null, undefined, true]) {
    assert.throws(
      () => deposit(db, account.id, invalid),
      (error) => error instanceof ApiError && error.status === 400,
      `deposit should reject ${String(invalid)}`
    );
  }

  assert.equal(listAccounts(db)[0].balanceCents, 0);
});

test('transfer rejects the same account and unknown accounts', () => {
  const db = freshDb();
  const account = createAccount(db, 'Dave');
  deposit(db, account.id, 1000);

  assert.throws(
    () => transfer(db, account.id, account.id, 100),
    (error) => error instanceof ApiError && error.status === 400
  );
  assert.throws(
    () => transfer(db, account.id, 9999, 100),
    (error) => error instanceof ApiError && error.status === 404
  );
  assert.equal(listAccounts(db)[0].balanceCents, 1000);
});

test('accounts and balances survive closing and reopening the database', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bank-test-'));
  const filename = path.join(dir, 'bank.db');
  try {
    const first = openDatabase(filename);
    const account = createAccount(first, 'Persisted');
    deposit(first, account.id, 1234);
    first.close();

    const second = openDatabase(filename);
    assert.deepEqual(listAccounts(second), [
      { id: account.id, name: 'Persisted', balanceCents: 1234 },
    ]);
    second.close();
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('dollar inputs convert to integer cents and balances format as dollars', () => {
  assert.equal(dollarsToCents('12.34'), 1234);
  assert.equal(dollarsToCents('12.3'), 1230);
  assert.equal(dollarsToCents('0.01'), 1);
  assert.equal(dollarsToCents(' 5 '), 500);
  for (const invalid of ['', '0', '0.00', '-1', '1.234', 'abc', '1,00', '.5', '12.']) {
    assert.equal(dollarsToCents(invalid), null, `should reject ${JSON.stringify(invalid)}`);
  }
  assert.equal(formatCents(1234), '$12.34');
  assert.equal(formatCents(5), '$0.05');
});
