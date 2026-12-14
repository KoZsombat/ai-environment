const MAX_NAME_LENGTH = 100;

export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

function nowIso() {
  return new Date().toISOString();
}

function withTransaction(db, fn) {
  db.exec('BEGIN IMMEDIATE');
  try {
    const result = fn();
    db.exec('COMMIT');
    return result;
  } catch (error) {
    try {
      db.exec('ROLLBACK');
    } catch {
      // The transaction may already have been rolled back by SQLite.
    }
    throw error;
  }
}

function toAccount(row) {
  return {
    id: row.id,
    name: row.name,
    balanceCents: row.balance_cents,
  };
}

export function validateAmountCents(amountCents) {
  if (typeof amountCents !== 'number' || !Number.isSafeInteger(amountCents) || amountCents <= 0) {
    throw new ApiError(400, 'amountCents must be a positive integer number of cents');
  }
  return amountCents;
}

export function parseAccountId(rawId) {
  if (typeof rawId !== 'string' || !/^[1-9]\d*$/.test(rawId)) {
    throw new ApiError(400, 'Invalid account id');
  }
  const id = Number(rawId);
  if (!Number.isSafeInteger(id)) {
    throw new ApiError(400, 'Invalid account id');
  }
  return id;
}

export function createAccount(db, name) {
  const trimmed = typeof name === 'string' ? name.trim() : '';
  if (!trimmed || trimmed.length > MAX_NAME_LENGTH) {
    throw new ApiError(400, `name must be a non-empty string of at most ${MAX_NAME_LENGTH} characters`);
  }
  const result = db
    .prepare('INSERT INTO accounts (name, balance_cents, created_at) VALUES (?, 0, ?)')
    .run(trimmed, nowIso());
  return getAccount(db, Number(result.lastInsertRowid));
}

export function getAccount(db, id) {
  const row = db.prepare('SELECT id, name, balance_cents FROM accounts WHERE id = ?').get(id);
  return row ? toAccount(row) : null;
}

export function requireAccount(db, id) {
  const account = getAccount(db, id);
  if (!account) {
    throw new ApiError(404, 'Account not found');
  }
  return account;
}

export function listAccounts(db) {
  return db
    .prepare('SELECT id, name, balance_cents FROM accounts ORDER BY id')
    .all()
    .map(toAccount);
}

function recordTransaction(db, accountId, type, amountCents) {
  db.prepare(
    'INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)'
  ).run(accountId, type, amountCents, nowIso());
}

export function deposit(db, id, amountCents) {
  const amount = validateAmountCents(amountCents);
  return withTransaction(db, () => {
    requireAccount(db, id);
    db.prepare('UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?').run(amount, id);
    recordTransaction(db, id, 'deposit', amount);
    return requireAccount(db, id);
  });
}

export function withdraw(db, id, amountCents) {
  const amount = validateAmountCents(amountCents);
  return withTransaction(db, () => {
    const account = requireAccount(db, id);
    if (account.balanceCents < amount) {
      throw new ApiError(400, 'Insufficient funds');
    }
    db.prepare('UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?').run(amount, id);
    recordTransaction(db, id, 'withdraw', amount);
    return requireAccount(db, id);
  });
}

export function transfer(db, fromId, toId, amountCents) {
  const amount = validateAmountCents(amountCents);
  if (!Number.isSafeInteger(fromId) || fromId <= 0 || !Number.isSafeInteger(toId) || toId <= 0) {
    throw new ApiError(400, 'fromId and toId must be positive integer account ids');
  }
  if (fromId === toId) {
    throw new ApiError(400, 'fromId and toId must be different accounts');
  }
  return withTransaction(db, () => {
    const from = requireAccount(db, fromId);
    requireAccount(db, toId);
    if (from.balanceCents < amount) {
      throw new ApiError(400, 'Insufficient funds');
    }
    db.prepare('UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ?').run(amount, fromId);
    db.prepare('UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?').run(amount, toId);
    recordTransaction(db, fromId, 'transfer_out', amount);
    recordTransaction(db, toId, 'transfer_in', amount);
    return { from: requireAccount(db, fromId), to: requireAccount(db, toId) };
  });
}

export function listTransactions(db, accountId) {
  requireAccount(db, accountId);
  return db
    .prepare(
      'SELECT id, type, amount_cents AS amountCents, created_at AS createdAt FROM transactions WHERE account_id = ? ORDER BY id DESC'
    )
    .all(accountId);
}
