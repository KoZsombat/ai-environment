import {
  Account,
  BankError,
  Transaction,
  toAccount,
  toTransaction,
} from "./api";
import { db, withTransaction } from "./db";

type AccountRow = {
  id: number;
  name: string;
  balance_cents: number;
};

type TransactionRow = {
  id: number;
  type: Transaction["type"];
  amount_cents: number;
  created_at: string;
};

const MAX_BALANCE = Number.MAX_SAFE_INTEGER;

function findAccount(id: number): Account | null {
  const row = db
    .prepare("SELECT id, name, balance_cents FROM accounts WHERE id = ?")
    .get(id) as AccountRow | undefined;
  return row ? toAccount(row) : null;
}

function requireAccount(id: number): Account {
  const account = findAccount(id);
  if (!account) {
    throw new BankError("Account not found", 404);
  }
  return account;
}

function recordTransaction(
  accountId: number,
  type: Transaction["type"],
  amountCents: number,
  createdAt: string,
): void {
  db.prepare(
    `INSERT INTO transactions (account_id, type, amount_cents, created_at)
     VALUES (?, ?, ?, ?)`,
  ).run(accountId, type, amountCents, createdAt);
}

export function listAccounts(): Account[] {
  const rows = db
    .prepare("SELECT id, name, balance_cents FROM accounts ORDER BY id")
    .all() as AccountRow[];
  return rows.map(toAccount);
}

export function createAccount(name: string): Account {
  const info = db
    .prepare(
      "INSERT INTO accounts (name, balance_cents, created_at) VALUES (?, 0, ?)",
    )
    .run(name, new Date().toISOString());
  return requireAccount(Number(info.lastInsertRowid));
}

export function deposit(id: number, amountCents: number): Account {
  return withTransaction(() => {
    const account = requireAccount(id);
    if (account.balanceCents + amountCents > MAX_BALANCE) {
      throw new BankError("Balance limit exceeded");
    }
    db.prepare(
      "UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?",
    ).run(amountCents, id);
    recordTransaction(id, "deposit", amountCents, new Date().toISOString());
    return requireAccount(id);
  });
}

export function withdraw(id: number, amountCents: number): Account {
  return withTransaction(() => {
    const account = requireAccount(id);
    if (account.balanceCents < amountCents) {
      throw new BankError("Insufficient funds");
    }
    db.prepare(
      "UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?",
    ).run(amountCents, id);
    recordTransaction(id, "withdraw", amountCents, new Date().toISOString());
    return requireAccount(id);
  });
}

export function transfer(
  fromId: number,
  toId: number,
  amountCents: number,
): { from: Account; to: Account } {
  if (fromId === toId) {
    throw new BankError("Cannot transfer to the same account");
  }

  return withTransaction(() => {
    const from = requireAccount(fromId);
    const to = requireAccount(toId);

    if (from.balanceCents < amountCents) {
      throw new BankError("Insufficient funds");
    }
    if (to.balanceCents + amountCents > MAX_BALANCE) {
      throw new BankError("Balance limit exceeded");
    }

    const createdAt = new Date().toISOString();

    db.prepare(
      "UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?",
    ).run(amountCents, fromId);
    db.prepare(
      "UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?",
    ).run(amountCents, toId);

    recordTransaction(fromId, "transfer_out", amountCents, createdAt);
    recordTransaction(toId, "transfer_in", amountCents, createdAt);

    return { from: requireAccount(fromId), to: requireAccount(toId) };
  });
}

export function listTransactions(accountId: number): Transaction[] {
  requireAccount(accountId);
  const rows = db
    .prepare(
      `SELECT id, type, amount_cents, created_at
       FROM transactions
       WHERE account_id = ?
       ORDER BY id DESC`,
    )
    .all(accountId) as TransactionRow[];
  return rows.map(toTransaction);
}
