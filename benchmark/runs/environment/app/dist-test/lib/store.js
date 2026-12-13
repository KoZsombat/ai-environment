"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.StoreError = void 0;
exports.assertAmountCents = assertAmountCents;
exports.assertName = assertName;
exports.createStore = createStore;
const node_fs_1 = require("node:fs");
const node_path_1 = require("node:path");
const node_sqlite_1 = require("node:sqlite");
class StoreError extends Error {
    status;
    constructor(status, message) {
        super(message);
        this.status = status;
        this.name = 'StoreError';
    }
}
exports.StoreError = StoreError;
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
function assertAmountCents(value) {
    if (typeof value !== 'number' || !Number.isSafeInteger(value) || value <= 0) {
        throw new StoreError(400, 'amountCents must be a positive integer');
    }
    return value;
}
function assertName(value) {
    if (typeof value !== 'string') {
        throw new StoreError(400, 'name must be a string');
    }
    const name = value.trim();
    if (name.length === 0 || name.length > 200) {
        throw new StoreError(400, 'name must be between 1 and 200 characters');
    }
    return name;
}
function assertAccountId(value) {
    if (!Number.isSafeInteger(value) || value <= 0) {
        throw new StoreError(404, 'Account not found');
    }
    return value;
}
function toAccount(row) {
    return {
        id: Number(row.id),
        name: String(row.name),
        balanceCents: Number(row.balanceCents),
    };
}
function toTransaction(row) {
    return {
        id: Number(row.id),
        type: String(row.type),
        amountCents: Number(row.amountCents),
        createdAt: String(row.createdAt),
    };
}
function createStore(dbPath) {
    if (dbPath !== ':memory:') {
        (0, node_fs_1.mkdirSync)((0, node_path_1.dirname)(dbPath), { recursive: true });
    }
    const db = new node_sqlite_1.DatabaseSync(dbPath);
    db.exec('PRAGMA foreign_keys = ON');
    db.exec('PRAGMA busy_timeout = 5000');
    if (dbPath !== ':memory:') {
        db.exec('PRAGMA journal_mode = WAL');
    }
    db.exec(SCHEMA);
    const selectAccount = db.prepare('SELECT id, name, balance_cents AS "balanceCents" FROM accounts WHERE id = ?');
    const selectAccounts = db.prepare('SELECT id, name, balance_cents AS "balanceCents" FROM accounts ORDER BY id');
    const selectTransactions = db.prepare('SELECT id, type, amount_cents AS "amountCents", created_at AS "createdAt" FROM transactions WHERE account_id = ? ORDER BY id');
    const insertAccount = db.prepare('INSERT INTO accounts (name, balance_cents) VALUES (?, 0)');
    const updateBalance = db.prepare('UPDATE accounts SET balance_cents = ? WHERE id = ?');
    const insertTransaction = db.prepare('INSERT INTO transactions (account_id, type, amount_cents, created_at) VALUES (?, ?, ?, ?)');
    function readAccount(id) {
        const row = selectAccount.get(assertAccountId(id));
        if (!row) {
            throw new StoreError(404, 'Account not found');
        }
        return toAccount(row);
    }
    function changeBalance(id, deltaCents) {
        const account = readAccount(id);
        const balanceCents = account.balanceCents + deltaCents;
        if (balanceCents < 0) {
            throw new StoreError(400, 'Insufficient funds');
        }
        updateBalance.run(balanceCents, id);
    }
    function recordTransaction(accountId, type, amountCents, createdAt) {
        insertTransaction.run(accountId, type, amountCents, createdAt);
    }
    function withTransaction(fn) {
        db.exec('BEGIN IMMEDIATE');
        try {
            const result = fn();
            db.exec('COMMIT');
            return result;
        }
        catch (error) {
            db.exec('ROLLBACK');
            throw error;
        }
    }
    return {
        createAccount(name) {
            const cleanName = assertName(name);
            const { lastInsertRowid } = insertAccount.run(cleanName);
            return readAccount(Number(lastInsertRowid));
        },
        listAccounts() {
            return selectAccounts.all().map(toAccount);
        },
        getAccount(id) {
            return readAccount(id);
        },
        deposit(id, amountCents) {
            const amount = assertAmountCents(amountCents);
            return withTransaction(() => {
                readAccount(id);
                changeBalance(id, amount);
                recordTransaction(id, 'deposit', amount, new Date().toISOString());
                return readAccount(id);
            });
        },
        withdraw(id, amountCents) {
            const amount = assertAmountCents(amountCents);
            return withTransaction(() => {
                readAccount(id);
                changeBalance(id, -amount);
                recordTransaction(id, 'withdraw', amount, new Date().toISOString());
                return readAccount(id);
            });
        },
        transfer(fromId, toId, amountCents) {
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
        listTransactions(id) {
            readAccount(id);
            return selectTransactions.all(id).map(toTransaction);
        },
        close() {
            db.close();
        },
    };
}
