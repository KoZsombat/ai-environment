import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { DatabaseSync } from 'node:sqlite';

export type TransactionType = 'deposit' | 'withdraw' | 'transfer_in' | 'transfer_out';

export interface Account {
  id: number;
  name: string;
  balanceCents: number;
}

export interface TransactionRecord {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
}

export class StoreError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = 'StoreError';
  }
}

const SCHEMA = `
  CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    balance_cents INTEGER NOT NULL DEFAULT 0 CHECK (balance_cents >= 0)
  );
  CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    type TEXT NOT NULL CHECK (type IN ('deposit', 'withdraw', 'transfer_in', 'transfer_out')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    created_at TEXT NOT NULL
  );
  CREATE INDEX IF NOT EXISTS transactions_account_id ON transactions(account_id, id);
`;

export function assertAmountCents(value: unknown): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value <= 0) {
    throw new StoreError(400, 'amountCents must be a positive integer');
  }
  return value;
}

export function assertName(value: unknown): string {
  if (typeof value !== 'string') {
    throw new StoreError(400, 'name must be a string');
  }
  const name = value.trim();
  if (name.length === 0 || name.length > 200) {
    throw new StoreError(400, 'name must be between 1 and 200 characters');
  }
  return name;
}

function assertAccountId(value: number): number {
  if (!Number.isSafeInteger(value) || value <= 0) {
    throw new StoreError(404, 'Account not found');
  }
  return value;
}

function toAccount(row: Record<string, unknown>): Account {
  return {
    id: Number(row.id),
    name: String(row.name),
    balanceCents: Number(row.balanceCents),
  };
}

function toTransaction(row: Record<string, unknown>): TransactionRecord {
  return {
    id: Number(row.id),
    type: String(row.type) as TransactionType,
    amountCents: Number(row.amountCents),
    createdAt: String(row.createdAt),
  };
}

export interface BankStore {
  createAccount(name: unknown): Account;
  listAccounts(): Account[];
  getAccount(id: number): Account;
  deposit(id: number, amountCents: unknown): Account;
  withdraw(id: number, amountCents: unknown): Account;
  transfer(fromId: number, toId: number, amountCents: unknown): { from: Account; to: Account };
  listTransactions(id: number): TransactionRecord[];
  close(): void;
}

export function createStore(dbPath: string): BankStore {
  if (dbPath !== ':memory:') {
    mkdirSync(dirname(dbPath), { recursive: true });
  }

  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA foreign_keys = ON');
  db.exec('PRAGMA busy_timeout = 5000');
  if (dbPath !== ':memory:') {
    db.exec('PRAGMA journal_mode = WAL');
  }
  db.exec(SCHEMA);

  const selectAccount = db.prepare(
    'SELECT id, name, balance_cents AS "balanceCents" FROM accounts WHERE id = ?',
  );
  const selectAccounts = db.prepare(
    'SELECT id, name, balance_cents AS "balanceCents" FROM accounts ORDER BY id',
  );
  const selectTransactions = db.prepare(
    'SELECT id, type, amount_cents AS "amountCents", created_at AS "createdAt" FROM transactions WHERE account_id = ? ORDER BY id',
  );
  const insertAccount = db.prepare('INSERT INTO accounts (name, balance_cents) VALUES (?, 0)');
  const updateBalance = db.prepare('UPDATE accounts SET balance_cents = ? WHERE id = ?');
  const insertTransaction = db.prepare(
    'INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)',
  );

  function readAccount(id: number): Account {
    const row = selectAccount.get(assertAccountId(id));
    if (!row) {
      throw new StoreError(404, 'Account not found');
    }
    return toAccount(row);
  }

  function changeBalance(id: number, deltaCents: number): void {
    const account = readAccount(id);
    const balanceCents = account.balanceCents + deltaCents;
    if (balanceCents < 0) {
      throw new StoreError(400, 'Insufficient funds');
    }
    updateBalance.run(balanceCents, id);
  }

  function recordTransaction(
    accountId: number,
    type: TransactionType,
    amountCents: number,
    createdAt: string,
  ): void {
    insertTransaction.run(accountId, type, amountCents, createdAt);
  }

  function withTransaction<T>(fn: () => T): T {
    db.exec('BEGIN IMMEDIATE');
    try {
      const result = fn();
      db.exec('COMMIT');
      return result;
    } catch (error) {
      db.exec('ROLLBACK');
      throw error;
    }
  }

  return {
    createAccount(name: unknown): Account {
      const cleanName = assertName(name);
      const { lastInsertRowid } = insertAccount.run(cleanName);
      return readAccount(Number(lastInsertRowid));
    },

    listAccounts(): Account[] {
      return selectAccounts.all().map(toAccount);
    },

    getAccount(id: number): Account {
      return readAccount(id);
    },

    deposit(id: number, amountCents: unknown): Account {
      const amount = assertAmountCents(amountCents);
      return withTransaction(() => {
        readAccount(id);
        changeBalance(id, amount);
        recordTransaction(id, 'deposit', amount, new Date().toISOString());
        return readAccount(id);
      });
    },

    withdraw(id: number, amountCents: unknown): Account {
      const amount = assertAmountCents(amountCents);
      return withTransaction(() => {
        readAccount(id);
        changeBalance(id, -amount);
        recordTransaction(id, 'withdraw', amount, new Date().toISOString());
        return readAccount(id);
      });
    },

    transfer(fromId: number, toId: number, amountCents: unknown): { from: Account; to: Account } {
      const amount = assertAmountCents(amountCents);
      assertAccountId(fromId);
      assertAccountId(toId);
      if (fromId === toId) {
        throw new StoreError(400, 'Cannot transfer to the same account');
      }
      return withTransaction(() => {
        readAccount(fromId);
        readAccount(toId);
        changeBalance(fromId, -amount);
        changeBalance(toId, amount);
        const createdAt = new Date().toISOString();
        recordTransaction(fromId, 'transfer_out', amount, createdAt);
        recordTransaction(toId, 'transfer_in', amount, createdAt);
        return { from: readAccount(fromId), to: readAccount(toId) };
      });
    },

    listTransactions(id: number): TransactionRecord[] {
      readAccount(id);
      return selectTransactions.all(id).map(toTransaction);
    },

    close(): void {
      db.close();
    },
  };
}
