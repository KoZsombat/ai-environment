import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import type { DatabaseSync } from 'node:sqlite';
import {
  BankError,
  createAccount,
  deposit,
  getAccountOrThrow,
  listAccounts,
  listTransactions,
  transfer,
  withdraw,
} from '../lib/bank.ts';
import { openDatabase } from '../lib/db.ts';

type TestDb = {
  db: DatabaseSync;
  file: string;
  cleanup: () => void;
};

function freshDb(): TestDb {
  const dir = mkdtempSync(join(tmpdir(), 'bank-test-'));
  const file = join(dir, 'bank.db');
  const db = openDatabase(file);
  return {
    db,
    file,
    cleanup: () => {
      db.close();
      rmSync(dir, { recursive: true, force: true });
    },
  };
}

function withDb(run: (context: TestDb) => void): void {
  const context = freshDb();
  try {
    run(context);
  } finally {
    context.cleanup();
  }
}

function expectBankError(fn: () => unknown, status: number, message?: RegExp): void {
  assert.throws(fn, (error: unknown) => {
    assert.ok(error instanceof BankError, 'expected a BankError');
    assert.equal(error.status, status);
    if (message) {
      assert.match(error.message, message);
    }
    return true;
  });
}

test('transfer moves funds and records both legs', () => {
  withDb(({ db }) => {
    const alice = createAccount(db, 'Alice');
    const bob = createAccount(db, 'Bob');
    deposit(db, alice.id, 10_00);

    const result = transfer(db, alice.id, bob.id, 3_50);

    assert.equal(result.from.balanceCents, 6_50);
    assert.equal(result.to.balanceCents, 3_50);
    assert.equal(getAccountOrThrow(db, alice.id).balanceCents, 6_50);
    assert.equal(getAccountOrThrow(db, bob.id).balanceCents, 3_50);

    assert.deepEqual(
      listTransactions(db, alice.id).map((tx) => tx.type),
      ['transfer_out', 'deposit'],
    );
    assert.deepEqual(
      listTransactions(db, bob.id).map((tx) => tx.type),
      ['transfer_in'],
    );
    assert.equal(listTransactions(db, bob.id)[0].amountCents, 3_50);
  });
});

test('transfer with insufficient funds is rejected and leaves balances unchanged', () => {
  withDb(({ db }) => {
    const alice = createAccount(db, 'Alice');
    const bob = createAccount(db, 'Bob');
    deposit(db, alice.id, 5_00);

    expectBankError(() => transfer(db, alice.id, bob.id, 5_01), 400, /insufficient/i);

    assert.equal(getAccountOrThrow(db, alice.id).balanceCents, 5_00);
    assert.equal(getAccountOrThrow(db, bob.id).balanceCents, 0);
    assert.deepEqual(
      listTransactions(db, alice.id).map((tx) => tx.type),
      ['deposit'],
    );
    assert.equal(listTransactions(db, bob.id).length, 0);
  });
});

test('withdraw with insufficient funds is rejected and leaves the balance unchanged', () => {
  withDb(({ db }) => {
    const account = createAccount(db, 'Checking');
    deposit(db, account.id, 2_00);

    expectBankError(() => withdraw(db, account.id, 2_01), 400, /insufficient/i);

    assert.equal(getAccountOrThrow(db, account.id).balanceCents, 2_00);
    assert.deepEqual(
      listTransactions(db, account.id).map((tx) => tx.type),
      ['deposit'],
    );
  });
});

test('withdraw reduces the balance and records a withdraw transaction', () => {
  withDb(({ db }) => {
    const account = createAccount(db, 'Savings');
    deposit(db, account.id, 10_00);

    const updated = withdraw(db, account.id, 4_25);

    assert.equal(updated.balanceCents, 5_75);
    const transactions = listTransactions(db, account.id);
    assert.equal(transactions[0].type, 'withdraw');
    assert.equal(transactions[0].amountCents, 4_25);
    assert.equal(transactions[1].type, 'deposit');
  });
});

test('rejects non-positive, fractional, and malformed amounts', () => {
  withDb(({ db }) => {
    const account = createAccount(db, 'Checking');

    const invalidAmounts: Array<number | string | null | undefined> = [
      0,
      -1,
      1.5,
      Number.NaN,
      Number.POSITIVE_INFINITY,
      '100' as unknown as number,
      null as unknown as number,
      undefined as unknown as number,
    ];

    for (const amount of invalidAmounts) {
      expectBankError(() => deposit(db, account.id, amount as number), 400);
    }

    expectBankError(() => transfer(db, account.id, account.id, 1), 400);
    expectBankError(() => withdraw(db, 9999, 1), 404);
  });
});

test('balances survive reopening the database', () => {
  const dir = mkdtempSync(join(tmpdir(), 'bank-persist-'));
  const file = join(dir, 'bank.db');
  try {
    const first = openDatabase(file);
    const account = createAccount(first, 'Persisted');
    deposit(first, account.id, 12_34);
    first.close();

    const second = openDatabase(file);
    try {
      assert.equal(getAccountOrThrow(second, account.id).balanceCents, 12_34);
      assert.deepEqual(
        listAccounts(second).map((row) => row.name),
        ['Persisted'],
      );
    } finally {
      second.close();
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
