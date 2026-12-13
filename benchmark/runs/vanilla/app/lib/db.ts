import { DatabaseSync } from "node:sqlite";
import fs from "node:fs";
import path from "node:path";
import { ApiError } from "./http";

export interface Account {
  id: number;
  name: string;
  balanceCents: number;
}

export type TransactionType = "deposit" | "withdraw" | "transfer_in" | "transfer_out";

export interface Transaction {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
}

const globalForDb = globalThis as unknown as { __bankDb?: DatabaseSync };

function createDb(): DatabaseSync {
  const dataDir = path.join(process.cwd(), "data");
  fs.mkdirSync(dataDir, { recursive: true });
  const db = new DatabaseSync(path.join(dataDir, "bank.db"));
  db.exec("PRAGMA journal_mode = WAL");
  db.exec("PRAGMA busy_timeout = 5000");
  db.exec("PRAGMA foreign_keys = ON");
  db.exec(`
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

    CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account_id, id);
  `);
  return db;
}

export function getDb(): DatabaseSync {
  if (!globalForDb.__bankDb) {
    globalForDb.__bankDb = createDb();
  }
  return globalForDb.__bankDb;
}

function withTransaction<T>(db: DatabaseSync, fn: () => T): T {
  db.exec("BEGIN IMMEDIATE");
  try {
    const result = fn();
    db.exec("COMMIT");
    return result;
  } catch (error) {
    try {
      db.exec("ROLLBACK");
    } catch {
      // Ignore rollback failures; surface the original error.
    }
    throw error;
  }
}

function accountById(db: DatabaseSync, id: number): Account {
  const account = db
    .prepare("SELECT id, name, balance_cents AS balanceCents FROM accounts WHERE id = ?")
    .get(id) as Account | undefined;
  if (!account) {
    throw new ApiError(404, "Account not found");
  }
  return account;
}

function insertTransaction(
  db: DatabaseSync,
  accountId: number,
  type: TransactionType,
  amountCents: number,
  createdAt: string
): void {
  db.prepare(
    "INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)"
  ).run(accountId, type, amountCents, createdAt);
}

function checkedBalance(balanceCents: number, delta: number): number {
  const next = balanceCents + delta;
  if (!Number.isSafeInteger(next)) {
    throw new ApiError(400, "Amount is too large");
  }
  return next;
}

export function listAccounts(): Account[] {
  const db = getDb();
  return db
    .prepare("SELECT id, name, balance_cents AS balanceCents FROM accounts ORDER BY id")
    .all() as unknown as Account[];
}

export function createAccount(name: string): Account {
  const db = getDb();
  const result = db.prepare("INSERT INTO accounts (name, balance_cents) VALUES (?, 0)").run(name);
  return accountById(db, Number(result.lastInsertRowid));
}

export function deposit(id: number, amountCents: number): Account {
  const db = getDb();
  return withTransaction(db, () => {
    const account = accountById(db, id);
    const balanceCents = checkedBalance(account.balanceCents, amountCents);
    db.prepare("UPDATE accounts SET balance_cents = ? WHERE id = ?").run(balanceCents, id);
    insertTransaction(db, id, "deposit", amountCents, new Date().toISOString());
    return { ...account, balanceCents };
  });
}

export function withdraw(id: number, amountCents: number): Account {
  const db = getDb();
  return withTransaction(db, () => {
    const account = accountById(db, id);
    if (account.balanceCents < amountCents) {
      throw new ApiError(400, "Insufficient funds");
    }
    const balanceCents = account.balanceCents - amountCents;
    db.prepare("UPDATE accounts SET balance_cents = ? WHERE id = ?").run(balanceCents, id);
    insertTransaction(db, id, "withdraw", amountCents, new Date().toISOString());
    return { ...account, balanceCents };
  });
}

export function transfer(fromId: number, toId: number, amountCents: number): { from: Account; to: Account } {
  if (fromId === toId) {
    throw new ApiError(400, "Cannot transfer to the same account");
  }
  const db = getDb();
  return withTransaction(db, () => {
    const from = accountById(db, fromId);
    const to = accountById(db, toId);
    if (from.balanceCents < amountCents) {
      throw new ApiError(400, "Insufficient funds");
    }
    const fromBalance = from.balanceCents - amountCents;
    const toBalance = checkedBalance(to.balanceCents, amountCents);
    db.prepare("UPDATE accounts SET balance_cents = ? WHERE id = ?").run(fromBalance, fromId);
    db.prepare("UPDATE accounts SET balance_cents = ? WHERE id = ?").run(toBalance, toId);
    const createdAt = new Date().toISOString();
    insertTransaction(db, fromId, "transfer_out", amountCents, createdAt);
    insertTransaction(db, toId, "transfer_in", amountCents, createdAt);
    return {
      from: { ...from, balanceCents: fromBalance },
      to: { ...to, balanceCents: toBalance },
    };
  });
}

export function listTransactions(accountId: number): Transaction[] {
  const db = getDb();
  accountById(db, accountId);
  return db
    .prepare(
      `SELECT id, type, amount_cents AS amountCents, created_at AS createdAt
       FROM transactions WHERE account_id = ? ORDER BY id DESC`
    )
    .all(accountId) as unknown as Transaction[];
}
