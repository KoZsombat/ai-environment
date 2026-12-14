import Database from 'better-sqlite3';

export type TransactionType =
  | 'deposit'
  | 'withdraw'
  | 'transfer_in'
  | 'transfer_out';

export type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

export type TransferResult = {
  from: Account;
  to: Account;
};

export type Transaction = {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
};

type AccountRow = {
  id: number;
  name: string;
  balance_cents: number;
};

type TransactionRow = {
  id: number;
  type: TransactionType;
  amount_cents: number;
  created_at: string;
};

export class BankError extends Error {
  readonly status: number;

  constructor(message: string, status = 400) {
    super(message);
    this.name = 'BankError';
    this.status = status;
  }
}

export function assertAccountId(value: unknown): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value <= 0) {
    throw new BankError('account id must be a positive integer');
  }
  return value;
}

export function assertAmountCents(value: unknown): number {
  if (
    typeof value !== 'number' ||
    !Number.isSafeInteger(value) ||
    value <= 0
  ) {
    throw new BankError('amountCents must be a positive integer');
  }
  return value;
}

export function assertName(value: unknown): string {
  if (typeof value !== 'string') {
    throw new BankError('name must be a string');
  }
  const name = value.trim();
  if (name.length === 0) {
    throw new BankError('name must not be empty');
  }
  return name;
}

export interface Bank {
  createAccount(nameInput: unknown): Account;
  getAccount(idInput: unknown): Account;
  listAccounts(): Account[];
  deposit(idInput: unknown, amountInput: unknown): Account;
  withdraw(idInput: unknown, amountInput: unknown): Account;
  transfer(
    fromInput: unknown,
    toInput: unknown,
    amountInput: unknown,
  ): TransferResult;
  listTransactions(idInput: unknown): Transaction[];
  close(): void;
}

export function createBank(dbPath = ':memory:'): Bank {
  const db = new Database(dbPath);
  db.pragma('journal_mode = WAL');
  db.pragma('busy_timeout = 5000');
  db.pragma('foreign_keys = ON');
  db.exec(`
    CREATE TABLE IF NOT EXISTS accounts (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      balance_cents INTEGER NOT NULL DEFAULT 0 CHECK (balance_cents >= 0)
    );

    CREATE TABLE IF NOT EXISTS transactions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
      type TEXT NOT NULL CHECK (
        type IN ('deposit', 'withdraw', 'transfer_in', 'transfer_out')
      ),
      amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
      created_at TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_transactions_account_id
      ON transactions(account_id);
  `);

  const selectAccount = db.prepare(
    'SELECT id, name, balance_cents FROM accounts WHERE id = ?',
  );
  const selectAccounts = db.prepare(
    'SELECT id, name, balance_cents FROM accounts ORDER BY id ASC',
  );
  const insertAccount = db.prepare(
    'INSERT INTO accounts (name, balance_cents) VALUES (?, 0)',
  );
  const updateBalance = db.prepare(
    'UPDATE accounts SET balance_cents = ? WHERE id = ?',
  );
  const insertTransaction = db.prepare(
    `INSERT INTO transactions (account_id, type, amount_cents, created_at)
     VALUES (?, ?, ?, ?)`,
  );
  const selectTransactions = db.prepare(
    `SELECT id, type, amount_cents, created_at
     FROM transactions WHERE account_id = ? ORDER BY id ASC`,
  );

  function toAccount(row: AccountRow): Account {
    return {
      id: row.id,
      name: row.name,
      balanceCents: row.balance_cents,
    };
  }

  function findAccount(id: number): AccountRow {
    const row = selectAccount.get(id) as AccountRow | undefined;
    if (!row) {
      throw new BankError('account not found', 404);
    }
    return row;
  }

  function createAccount(nameInput: unknown): Account {
    const name = assertName(nameInput);
    const result = insertAccount.run(name);
    return {
      id: Number(result.lastInsertRowid),
      name,
      balanceCents: 0,
    };
  }

  function getAccount(idInput: unknown): Account {
    const id = assertAccountId(idInput);
    return toAccount(findAccount(id));
  }

  function listAccounts(): Account[] {
    return (selectAccounts.all() as AccountRow[]).map(toAccount);
  }

  const depositInTransaction = db.transaction(
    (id: number, amountCents: number): Account => {
      const account = findAccount(id);
      const balanceCents = account.balance_cents + amountCents;
      if (!Number.isSafeInteger(balanceCents)) {
        throw new BankError('balance limit exceeded');
      }
      updateBalance.run(balanceCents, id);
      insertTransaction.run(
        id,
        'deposit',
        amountCents,
        new Date().toISOString(),
      );
      return { id: account.id, name: account.name, balanceCents };
    },
  );

  function deposit(idInput: unknown, amountInput: unknown): Account {
    return depositInTransaction(
      assertAccountId(idInput),
      assertAmountCents(amountInput),
    );
  }

  const withdrawInTransaction = db.transaction(
    (id: number, amountCents: number): Account => {
      const account = findAccount(id);
      if (account.balance_cents < amountCents) {
        throw new BankError('insufficient funds');
      }
      const balanceCents = account.balance_cents - amountCents;
      updateBalance.run(balanceCents, id);
      insertTransaction.run(
        id,
        'withdraw',
        amountCents,
        new Date().toISOString(),
      );
      return { id: account.id, name: account.name, balanceCents };
    },
  );

  function withdraw(idInput: unknown, amountInput: unknown): Account {
    return withdrawInTransaction(
      assertAccountId(idInput),
      assertAmountCents(amountInput),
    );
  }

  const transferInTransaction = db.transaction(
    (
      fromId: number,
      toId: number,
      amountCents: number,
    ): TransferResult => {
      if (fromId === toId) {
        throw new BankError('fromId and toId must be different');
      }
      const from = findAccount(fromId);
      const to = findAccount(toId);
      if (from.balance_cents < amountCents) {
        throw new BankError('insufficient funds');
      }
      const toBalanceCents = to.balance_cents + amountCents;
      if (!Number.isSafeInteger(toBalanceCents)) {
        throw new BankError('balance limit exceeded');
      }
      const fromBalanceCents = from.balance_cents - amountCents;
      updateBalance.run(fromBalanceCents, fromId);
      updateBalance.run(toBalanceCents, toId);
      const createdAt = new Date().toISOString();
      insertTransaction.run(fromId, 'transfer_out', amountCents, createdAt);
      insertTransaction.run(toId, 'transfer_in', amountCents, createdAt);
      return {
        from: { id: from.id, name: from.name, balanceCents: fromBalanceCents },
        to: { id: to.id, name: to.name, balanceCents: toBalanceCents },
      };
    },
  );

  function transfer(
    fromInput: unknown,
    toInput: unknown,
    amountInput: unknown,
  ): TransferResult {
    return transferInTransaction(
      assertAccountId(fromInput),
      assertAccountId(toInput),
      assertAmountCents(amountInput),
    );
  }

  function listTransactions(idInput: unknown): Transaction[] {
    const id = assertAccountId(idInput);
    findAccount(id);
    return (selectTransactions.all(id) as TransactionRow[]).map((row) => ({
      id: row.id,
      type: row.type,
      amountCents: row.amount_cents,
      createdAt: row.created_at,
    }));
  }

  function close(): void {
    db.close();
  }

  return {
    createAccount,
    getAccount,
    listAccounts,
    deposit,
    withdraw,
    transfer,
    listTransactions,
    close,
  };
}
