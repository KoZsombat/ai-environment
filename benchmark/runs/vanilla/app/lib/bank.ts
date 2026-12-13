import type { DatabaseSync } from 'node:sqlite';

export type TransactionType = 'deposit' | 'withdraw' | 'transfer_in' | 'transfer_out';

export type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

export type Transaction = {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
};

export class BankError extends Error {
  status: number;

  constructor(message: string, status = 400) {
    super(message);
    this.name = 'BankError';
    this.status = status;
  }
}

export function isPositiveCents(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
}

export function assertPositiveCents(value: unknown): asserts value is number {
  if (!isPositiveCents(value)) {
    throw new BankError('amountCents must be a positive integer', 400);
  }
}

export function parseAccountId(raw: string): number {
  if (!/^[1-9]\d*$/.test(raw)) {
    throw new BankError('Account not found', 404);
  }
  const id = Number(raw);
  if (!Number.isSafeInteger(id)) {
    throw new BankError('Account not found', 404);
  }
  return id;
}

type AccountRow = {
  id: number | bigint;
  name: string;
  balance_cents: number | bigint;
};

function toAccount(row: AccountRow): Account {
  return {
    id: Number(row.id),
    name: String(row.name),
    balanceCents: Number(row.balance_cents),
  };
}

function withTransaction<T>(db: DatabaseSync, work: () => T): T {
  db.exec('BEGIN IMMEDIATE');
  try {
    const result = work();
    db.exec('COMMIT');
    return result;
  } catch (error) {
    try {
      db.exec('ROLLBACK');
    } catch {
      // The transaction may already be unwound; the original error matters most.
    }
    throw error;
  }
}

export function createAccount(db: DatabaseSync, name: unknown): Account {
  if (typeof name !== 'string' || name.trim().length === 0) {
    throw new BankError('name must be a non-empty string', 400);
  }
  const cleanName = name.trim();
  if (cleanName.length > 120) {
    throw new BankError('name must be at most 120 characters', 400);
  }

  const result = db
    .prepare('INSERT INTO accounts (name, balance_cents, created_at) VALUES (?, 0, ?)')
    .run(cleanName, new Date().toISOString());

  return {
    id: Number(result.lastInsertRowid),
    name: cleanName,
    balanceCents: 0,
  };
}

export function listAccounts(db: DatabaseSync): Account[] {
  const rows = db
    .prepare('SELECT id, name, balance_cents FROM accounts ORDER BY id')
    .all() as AccountRow[];
  return rows.map(toAccount);
}

export function getAccountOrThrow(db: DatabaseSync, id: number): Account {
  const row = db
    .prepare('SELECT id, name, balance_cents FROM accounts WHERE id = ?')
    .get(id) as AccountRow | undefined;
  if (!row) {
    throw new BankError('Account not found', 404);
  }
  return toAccount(row);
}

function recordTransaction(
  db: DatabaseSync,
  accountId: number,
  type: TransactionType,
  amountCents: number,
  createdAt: string,
): void {
  db.prepare(
    'INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)',
  ).run(accountId, type, amountCents, createdAt);
}

export function deposit(db: DatabaseSync, accountId: number, amountCents: number): Account {
  assertPositiveCents(amountCents);
  getAccountOrThrow(db, accountId);

  withTransaction(db, () => {
    db.prepare('UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?').run(
      amountCents,
      accountId,
    );
    recordTransaction(db, accountId, 'deposit', amountCents, new Date().toISOString());
  });

  return getAccountOrThrow(db, accountId);
}

export function withdraw(db: DatabaseSync, accountId: number, amountCents: number): Account {
  assertPositiveCents(amountCents);
  getAccountOrThrow(db, accountId);

  withTransaction(db, () => {
    const result = db
      .prepare(
        'UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ? AND balance_cents >= ?',
      )
      .run(amountCents, accountId, amountCents);
    if (Number(result.changes) === 0) {
      throw new BankError('Insufficient funds', 400);
    }
    recordTransaction(db, accountId, 'withdraw', amountCents, new Date().toISOString());
  });

  return getAccountOrThrow(db, accountId);
}

export function transfer(
  db: DatabaseSync,
  fromId: number,
  toId: number,
  amountCents: number,
): { from: Account; to: Account } {
  assertPositiveCents(amountCents);
  if (fromId === toId) {
    throw new BankError('fromId and toId must be different accounts', 400);
  }
  getAccountOrThrow(db, fromId);
  getAccountOrThrow(db, toId);

  withTransaction(db, () => {
    const createdAt = new Date().toISOString();
    const result = db
      .prepare(
        'UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ? AND balance_cents >= ?',
      )
      .run(amountCents, fromId, amountCents);
    if (Number(result.changes) === 0) {
      throw new BankError('Insufficient funds', 400);
    }
    db.prepare('UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?').run(
      amountCents,
      toId,
    );
    recordTransaction(db, fromId, 'transfer_out', amountCents, createdAt);
    recordTransaction(db, toId, 'transfer_in', amountCents, createdAt);
  });

  return {
    from: getAccountOrThrow(db, fromId),
    to: getAccountOrThrow(db, toId),
  };
}

export function listTransactions(db: DatabaseSync, accountId: number): Transaction[] {
  getAccountOrThrow(db, accountId);
  const rows = db
    .prepare(
      'SELECT id, type, amount_cents, created_at FROM transactions WHERE account_id = ? ORDER BY id DESC',
    )
    .all(accountId) as Array<{
    id: number | bigint;
    type: string;
    amount_cents: number | bigint;
    created_at: string;
  }>;

  return rows.map((row) => ({
    id: Number(row.id),
    type: row.type as TransactionType,
    amountCents: Number(row.amount_cents),
    createdAt: String(row.created_at),
  }));
}
