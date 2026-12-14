import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
import { DatabaseSync } from 'node:sqlite';

export type TransactionType = 'deposit' | 'withdraw' | 'transfer_in' | 'transfer_out';

export interface Account {
  id: number;
  name: string;
  balanceCents: number;
  overdraftLimitCents: number;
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
    public readonly code?: string,
  ) {
    super(message);
    this.name = 'StoreError';
  }
}

const SCHEMA = `
  CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    balance_cents INTEGER NOT NULL DEFAULT 0,
    overdraft_limit_cents INTEGER NOT NULL DEFAULT 0 CHECK (overdraft_limit_cents >= 0)
  );
  CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    type TEXT NOT NULL CHECK (type IN ('deposit', 'withdraw', 'transfer_in', 'transfer_out')),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    created_at TEXT NOT NULL
  );
  CREATE INDEX IF NOT EXISTS transactions_account_id ON transactions(account_id, id);
  CREATE TABLE IF NOT EXISTS withdrawal_requests (
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    request_id TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    response_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (account_id, request_id)
  );
`;

const ACCOUNTS_TABLE_SQL = `SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'accounts'`;

function migrateLegacyAccounts(db: DatabaseSync): void {
  const row = db.prepare(ACCOUNTS_TABLE_SQL).get() as { sql: string } | undefined;
  if (!row) {
    return;
  }
  const hasOverdraftColumn = /\boverdraft_limit_cents\b/.test(row.sql);
  const forbidsNegativeBalance = /balance_cents\s*>=\s*0/.test(row.sql);
  if (hasOverdraftColumn && !forbidsNegativeBalance) {
    return;
  }

  db.exec('PRAGMA foreign_keys = OFF');
  try {
    db.exec('BEGIN IMMEDIATE');
    try {
      db.exec('DROP TABLE IF EXISTS accounts_migrated');
      db.exec(`
        CREATE TABLE accounts_migrated (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          balance_cents INTEGER NOT NULL DEFAULT 0,
          overdraft_limit_cents INTEGER NOT NULL DEFAULT 0 CHECK (overdraft_limit_cents >= 0)
        );
      `);
      db.exec(`
        INSERT INTO accounts_migrated (id, name, balance_cents, overdraft_limit_cents)
        SELECT id, name, balance_cents, 0 FROM accounts;
      `);
      db.exec('DROP TABLE accounts');
      db.exec('ALTER TABLE accounts_migrated RENAME TO accounts');
      db.exec('COMMIT');
    } catch (error) {
      db.exec('ROLLBACK');
      throw error;
    }
  } finally {
    db.exec('PRAGMA foreign_keys = ON');
  }
}

export function assertAmountCents(value: unknown): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value <= 0) {
    throw new StoreError(400, 'amountCents must be a positive integer');
  }
  return value;
}

export function assertOverdraftLimitCents(value: unknown): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value < 0) {
    throw new StoreError(400, 'limitCents must be a non-negative integer');
  }
  return value;
}

export function assertRequestId(value: unknown): string {
  if (typeof value !== 'string') {
    throw new StoreError(400, 'requestId must be a string');
  }
  const requestId = value.trim();
  if (requestId.length === 0 || requestId.length > 200) {
    throw new StoreError(400, 'requestId must be between 1 and 200 characters');
  }
  return requestId;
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
    overdraftLimitCents: Number(row.overdraftLimitCents),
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
  setOverdraftLimit(id: number, limitCents: unknown): Account;
  deposit(id: number, amountCents: unknown): Account;
  withdraw(id: number, amountCents: unknown, requestId: unknown): Account;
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
  migrateLegacyAccounts(db);
  db.exec(SCHEMA);

  const selectAccount = db.prepare(
    'SELECT id, name, balance_cents AS "balanceCents", overdraft_limit_cents AS "overdraftLimitCents" FROM accounts WHERE id = ?',
  );
  const selectAccounts = db.prepare(
    'SELECT id, name, balance_cents AS "balanceCents", overdraft_limit_cents AS "overdraftLimitCents" FROM accounts ORDER BY id',
  );
  const selectTransactions = db.prepare(
    'SELECT id, type, amount_cents AS "amountCents", created_at AS "createdAt" FROM transactions WHERE account_id = ? ORDER BY id',
  );
  const insertAccount = db.prepare('INSERT INTO accounts (name, balance_cents) VALUES (?, 0)');
  const updateBalance = db.prepare('UPDATE accounts SET balance_cents = ? WHERE id = ?');
  const updateOverdraftLimit = db.prepare(
    'UPDATE accounts SET overdraft_limit_cents = ? WHERE id = ?',
  );
  const insertTransaction = db.prepare(
    'INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)',
  );
  const selectWithdrawalRequest = db.prepare(
    'SELECT amount_cents AS "amountCents", response_json AS "responseJson" FROM withdrawal_requests WHERE account_id = ? AND request_id = ?',
  );
  const insertWithdrawalRequest = db.prepare(
    'INSERT INTO withdrawal_requests (account_id, request_id, amount_cents, response_json, created_at) VALUES (?, ?, ?, ?, ?)',
  );

  function readAccount(id: number): Account {
    const row = selectAccount.get(assertAccountId(id));
    if (!row) {
      throw new StoreError(404, 'Account not found');
    }
    return toAccount(row);
  }

  function debit(id: number, amountCents: number): Account {
    const account = readAccount(id);
    const balanceCents = account.balanceCents - amountCents;
    if (balanceCents < -account.overdraftLimitCents) {
      throw new StoreError(
        400,
        'Withdrawal exceeds the overdraft limit',
        'overdraft_limit_exceeded',
      );
    }
    updateBalance.run(balanceCents, id);
    return { ...account, balanceCents };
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

    setOverdraftLimit(id: number, limitCents: unknown): Account {
      const limit = assertOverdraftLimitCents(limitCents);
      return withTransaction(() => {
        readAccount(id);
        updateOverdraftLimit.run(limit, id);
        return readAccount(id);
      });
    },

    deposit(id: number, amountCents: unknown): Account {
      const amount = assertAmountCents(amountCents);
      return withTransaction(() => {
        const account = readAccount(id);
        const balanceCents = account.balanceCents + amount;
        updateBalance.run(balanceCents, id);
        recordTransaction(id, 'deposit', amount, new Date().toISOString());
        return { ...account, balanceCents };
      });
    },

    withdraw(id: number, amountCents: unknown, requestId: unknown): Account {
      const amount = assertAmountCents(amountCents);
      const cleanRequestId = assertRequestId(requestId);
      return withTransaction(() => {
        readAccount(id);
        const existing = selectWithdrawalRequest.get(id, cleanRequestId) as
          | { amountCents: number; responseJson: string }
          | undefined;
        if (existing) {
          if (Number(existing.amountCents) !== amount) {
            throw new StoreError(
              409,
              'requestId was already used with a different amount',
              'idempotency_conflict',
            );
          }
          return JSON.parse(existing.responseJson) as Account;
        }
        const account = debit(id, amount);
        recordTransaction(id, 'withdraw', amount, new Date().toISOString());
        insertWithdrawalRequest.run(
          id,
          cleanRequestId,
          amount,
          JSON.stringify(account),
          new Date().toISOString(),
        );
        return account;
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
        const from = debit(fromId, amount);
        const toAccount = readAccount(toId);
        const to = { ...toAccount, balanceCents: toAccount.balanceCents + amount };
        updateBalance.run(to.balanceCents, toId);
        const createdAt = new Date().toISOString();
        recordTransaction(fromId, 'transfer_out', amount, createdAt);
        recordTransaction(toId, 'transfer_in', amount, createdAt);
        return { from, to };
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
