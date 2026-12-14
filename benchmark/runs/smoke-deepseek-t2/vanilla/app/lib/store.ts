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

const ACCOUNTS_TABLE = `CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    balance_cents INTEGER NOT NULL DEFAULT 0,
    overdraft_limit_cents INTEGER NOT NULL DEFAULT 0 CHECK (overdraft_limit_cents >= 0)
  )`;

const SCHEMA = `
  ${ACCOUNTS_TABLE};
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
    PRIMARY KEY (account_id, request_id)
  );
`;

interface AccountsSchema {
  hasOverdraftColumn: boolean;
  hasBalanceCheck: boolean;
}

function readAccountsSchema(db: DatabaseSync): AccountsSchema | null {
  const existing = db
    .prepare("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'accounts'")
    .get() as { sql: string | null } | undefined;
  if (!existing) {
    return null;
  }
  const columns = db.prepare('PRAGMA table_info(accounts)').all() as Array<{ name?: unknown }>;
  const sql = existing.sql ?? '';
  return {
    hasOverdraftColumn: columns.some((column) => column.name === 'overdraft_limit_cents'),
    hasBalanceCheck: /balance_cents\s*>=\s*0/i.test(sql),
  };
}

function rebuildAccountsTable(db: DatabaseSync): void {
  db.exec('PRAGMA foreign_keys = OFF');
  try {
    db.exec('BEGIN IMMEDIATE');
    try {
      // Another connection may have migrated while we waited for the write lock.
      const schema = readAccountsSchema(db);
      if (!schema || (schema.hasOverdraftColumn && !schema.hasBalanceCheck)) {
        db.exec('COMMIT');
        return;
      }
      db.exec('DROP TABLE IF EXISTS accounts_migrated');
      db.exec(`CREATE TABLE accounts_migrated (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        balance_cents INTEGER NOT NULL DEFAULT 0,
        overdraft_limit_cents INTEGER NOT NULL DEFAULT 0 CHECK (overdraft_limit_cents >= 0)
      )`);
      const overdraft = schema.hasOverdraftColumn ? 'overdraft_limit_cents' : '0';
      db.exec(
        `INSERT INTO accounts_migrated (id, name, balance_cents, overdraft_limit_cents)
         SELECT id, name, balance_cents, ${overdraft} FROM accounts`,
      );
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

function migrate(db: DatabaseSync): void {
  const schema = readAccountsSchema(db);
  if (schema && (!schema.hasOverdraftColumn || schema.hasBalanceCheck)) {
    rebuildAccountsTable(db);
  }
  db.exec(SCHEMA);
}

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

const ACCOUNT_COLUMNS =
  'id, name, balance_cents AS "balanceCents", overdraft_limit_cents AS "overdraftLimitCents"';

export interface BankStore {
  createAccount(name: unknown): Account;
  listAccounts(): Account[];
  getAccount(id: number): Account;
  setOverdraftLimit(id: number, limitCents: unknown): Account;
  deposit(id: number, amountCents: unknown): Account;
  withdraw(id: number, amountCents: unknown, requestId?: unknown): Account;
  transfer(fromId: number, toId: number, amountCents: unknown): { from: Account; to: Account };
  listTransactions(id: number): TransactionRecord[];
  close(): void;
}

export function createStore(dbPath: string): BankStore {
  if (dbPath !== ':memory:') {
    mkdirSync(dirname(dbPath), { recursive: true });
  }

  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA busy_timeout = 5000');
  if (dbPath !== ':memory:') {
    db.exec('PRAGMA journal_mode = WAL');
  }
  migrate(db);
  db.exec('PRAGMA foreign_keys = ON');

  const selectAccount = db.prepare(`SELECT ${ACCOUNT_COLUMNS} FROM accounts WHERE id = ?`);
  const selectAccounts = db.prepare(`SELECT ${ACCOUNT_COLUMNS} FROM accounts ORDER BY id`);
  const selectTransactions = db.prepare(
    'SELECT id, type, amount_cents AS "amountCents", created_at AS "createdAt" FROM transactions WHERE account_id = ? ORDER BY id',
  );
  const insertAccount = db.prepare('INSERT INTO accounts (name) VALUES (?)');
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
    'INSERT INTO withdrawal_requests (account_id, request_id, amount_cents, response_json) VALUES (?, ?, ?, ?)',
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
    if (balanceCents < -account.overdraftLimitCents) {
      throw new StoreError(400, 'Insufficient funds', 'overdraft_limit_exceeded');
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
        readAccount(id);
        changeBalance(id, amount);
        recordTransaction(id, 'deposit', amount, new Date().toISOString());
        return readAccount(id);
      });
    },

    withdraw(id: number, amountCents: unknown, requestId?: unknown): Account {
      const amount = assertAmountCents(amountCents);
      const requestKey = requestId === undefined ? null : assertRequestId(requestId);
      return withTransaction(() => {
        readAccount(id);
        if (requestKey !== null) {
          const existing = selectWithdrawalRequest.get(id, requestKey) as
            | { amountCents: number; responseJson: string }
            | undefined;
          if (existing) {
            if (Number(existing.amountCents) !== amount) {
              throw new StoreError(
                409,
                'requestId was already used with a different amountCents',
                'idempotency_conflict',
              );
            }
            return JSON.parse(String(existing.responseJson)) as Account;
          }
        }
        changeBalance(id, -amount);
        recordTransaction(id, 'withdraw', amount, new Date().toISOString());
        const account = readAccount(id);
        if (requestKey !== null) {
          insertWithdrawalRequest.run(id, requestKey, amount, JSON.stringify(account));
        }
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
