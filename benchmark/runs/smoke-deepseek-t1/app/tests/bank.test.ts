import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { BankError, createBank } from '../src/lib/bank';

function bankWithAccounts() {
  const bank = createBank(':memory:');
  const alice = bank.createAccount('Alice');
  const bob = bank.createAccount('Bob');
  bank.deposit(alice.id, 10000);
  bank.deposit(bob.id, 5000);
  return { bank, alice, bob };
}

test('deposit and withdraw update the balance and record transactions', () => {
  const bank = createBank(':memory:');
  const account = bank.createAccount('Alice');

  const afterDeposit = bank.deposit(account.id, 2500);
  assert.equal(afterDeposit.balanceCents, 2500);

  const afterWithdraw = bank.withdraw(account.id, 400);
  assert.equal(afterWithdraw.balanceCents, 2100);

  const transactions = bank.listTransactions(account.id);
  assert.deepEqual(
    transactions.map((transaction) => transaction.type),
    ['deposit', 'withdraw'],
  );
  assert.deepEqual(
    transactions.map((transaction) => transaction.amountCents),
    [2500, 400],
  );
  bank.close();
});

test('withdraw rejects insufficient funds and leaves the account untouched', () => {
  const { bank, alice } = bankWithAccounts();
  const transactionsBefore = bank.listTransactions(alice.id);

  assert.throws(
    () => bank.withdraw(alice.id, 10001),
    (error: unknown) => {
      assert.ok(error instanceof BankError);
      assert.equal(error.status, 400);
      assert.match(error.message, /insufficient funds/);
      return true;
    },
  );

  assert.equal(bank.getAccount(alice.id).balanceCents, 10000);
  assert.equal(
    bank.listTransactions(alice.id).length,
    transactionsBefore.length,
  );
  bank.close();
});

test('transfer moves money between accounts and records both sides', () => {
  const { bank, alice, bob } = bankWithAccounts();

  const result = bank.transfer(alice.id, bob.id, 3000);

  assert.equal(result.from.balanceCents, 7000);
  assert.equal(result.to.balanceCents, 8000);
  assert.equal(bank.getAccount(alice.id).balanceCents, 7000);
  assert.equal(bank.getAccount(bob.id).balanceCents, 8000);

  const aliceTransactions = bank.listTransactions(alice.id);
  const bobTransactions = bank.listTransactions(bob.id);
  assert.equal(aliceTransactions.at(-1)?.type, 'transfer_out');
  assert.equal(aliceTransactions.at(-1)?.amountCents, 3000);
  assert.equal(bobTransactions.at(-1)?.type, 'transfer_in');
  assert.equal(bobTransactions.at(-1)?.amountCents, 3000);
  bank.close();
});

test('a failed transfer changes neither balance nor ledger', () => {
  const { bank, alice, bob } = bankWithAccounts();
  const aliceTransactionsBefore = bank.listTransactions(alice.id);
  const bobTransactionsBefore = bank.listTransactions(bob.id);

  assert.throws(
    () => bank.transfer(alice.id, bob.id, 10001),
    (error: unknown) => {
      assert.ok(error instanceof BankError);
      assert.equal(error.status, 400);
      assert.match(error.message, /insufficient funds/);
      return true;
    },
  );

  assert.equal(bank.getAccount(alice.id).balanceCents, 10000);
  assert.equal(bank.getAccount(bob.id).balanceCents, 5000);
  assert.equal(
    bank.listTransactions(alice.id).length,
    aliceTransactionsBefore.length,
  );
  assert.equal(
    bank.listTransactions(bob.id).length,
    bobTransactionsBefore.length,
  );
  bank.close();
});

test('amounts must be positive integers', () => {
  const { bank, alice, bob } = bankWithAccounts();
  const invalidAmounts = [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY];

  for (const amount of invalidAmounts) {
    assert.throws(
      () => bank.deposit(alice.id, amount),
      BankError,
      `deposit accepted ${String(amount)}`,
    );
    assert.throws(
      () => bank.withdraw(alice.id, amount),
      BankError,
      `withdraw accepted ${String(amount)}`,
    );
    assert.throws(
      () => bank.transfer(alice.id, bob.id, amount),
      BankError,
      `transfer accepted ${String(amount)}`,
    );
  }
  bank.close();
});

test('balances and transactions survive reopening the database', () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'bank-test-'));
  const file = path.join(directory, 'bank.db');

  try {
    let bank = createBank(file);
    const account = bank.createAccount('Alice');
    bank.deposit(account.id, 1234);
    bank.withdraw(account.id, 34);
    bank.close();

    bank = createBank(file);
    assert.equal(bank.getAccount(account.id).balanceCents, 1200);
    assert.equal(bank.listTransactions(account.id).length, 2);
    bank.close();
  } finally {
    fs.rmSync(directory, { recursive: true, force: true });
  }
});
