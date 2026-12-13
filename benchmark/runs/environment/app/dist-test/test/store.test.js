"use strict";
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
const strict_1 = __importDefault(require("node:assert/strict"));
const node_fs_1 = require("node:fs");
const node_os_1 = require("node:os");
const node_path_1 = require("node:path");
const node_test_1 = __importDefault(require("node:test"));
const store_1 = require("../lib/store");
const isBadRequest = (error) => error instanceof store_1.StoreError && error.status === 400;
function newStore() {
    return (0, store_1.createStore)(':memory:');
}
function fundedAccount(store, name, cents) {
    const account = store.createAccount(name);
    if (cents > 0) {
        store.deposit(account.id, cents);
    }
    return account;
}
(0, node_test_1.default)('withdraw reduces the balance and records a withdrawal', () => {
    const store = newStore();
    const account = fundedAccount(store, 'Ann', 2500);
    const updated = store.withdraw(account.id, 400);
    strict_1.default.equal(updated.balanceCents, 2100);
    strict_1.default.equal(store.getAccount(account.id).balanceCents, 2100);
    const transactions = store.listTransactions(account.id);
    strict_1.default.equal(transactions.length, 2);
    strict_1.default.equal(transactions[1].type, 'withdraw');
    strict_1.default.equal(transactions[1].amountCents, 400);
    store.close();
});
(0, node_test_1.default)('withdraw beyond the balance fails with 400 and changes nothing', () => {
    const store = newStore();
    const account = fundedAccount(store, 'Ann', 2500);
    strict_1.default.throws(() => store.withdraw(account.id, 2501), isBadRequest);
    strict_1.default.equal(store.getAccount(account.id).balanceCents, 2500);
    const transactions = store.listTransactions(account.id);
    strict_1.default.deepEqual(transactions.map((entry) => [entry.type, entry.amountCents]), [['deposit', 2500]]);
    store.close();
});
(0, node_test_1.default)('transfer moves funds between accounts and records both sides', () => {
    const store = newStore();
    const from = fundedAccount(store, 'Ann', 1000);
    const to = store.createAccount('Bob');
    const result = store.transfer(from.id, to.id, 300);
    strict_1.default.equal(result.from.balanceCents, 700);
    strict_1.default.equal(result.to.balanceCents, 300);
    strict_1.default.deepEqual(store.listTransactions(from.id).map((entry) => [entry.type, entry.amountCents]), [
        ['deposit', 1000],
        ['transfer_out', 300],
    ]);
    strict_1.default.deepEqual(store.listTransactions(to.id).map((entry) => [entry.type, entry.amountCents]), [['transfer_in', 300]]);
    store.close();
});
(0, node_test_1.default)('transfer with insufficient funds fails with 400 and is atomic', () => {
    const store = newStore();
    const from = fundedAccount(store, 'Ann', 500);
    const to = store.createAccount('Bob');
    strict_1.default.throws(() => store.transfer(from.id, to.id, 501), isBadRequest);
    strict_1.default.equal(store.getAccount(from.id).balanceCents, 500);
    strict_1.default.equal(store.getAccount(to.id).balanceCents, 0);
    strict_1.default.deepEqual(store.listTransactions(from.id).map((entry) => entry.type), ['deposit']);
    strict_1.default.deepEqual(store.listTransactions(to.id), []);
    store.close();
});
(0, node_test_1.default)('transfer to a missing account leaves the balance untouched', () => {
    const store = newStore();
    const from = fundedAccount(store, 'Ann', 900);
    strict_1.default.throws(() => store.transfer(from.id, 999, 100), (error) => {
        return error instanceof store_1.StoreError && error.status === 404;
    });
    strict_1.default.equal(store.getAccount(from.id).balanceCents, 900);
    strict_1.default.deepEqual(store.listTransactions(from.id).map((entry) => entry.type), ['deposit']);
    store.close();
});
(0, node_test_1.default)('amounts must be positive integer cents', () => {
    const store = newStore();
    const account = store.createAccount('Ann');
    const invalidAmounts = [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY, '100', null];
    for (const amount of invalidAmounts) {
        strict_1.default.throws(() => store.deposit(account.id, amount), isBadRequest);
        strict_1.default.throws(() => store.withdraw(account.id, amount), isBadRequest);
    }
    strict_1.default.equal(store.getAccount(account.id).balanceCents, 0);
    strict_1.default.deepEqual(store.listTransactions(account.id), []);
    store.close();
});
(0, node_test_1.default)('balances persist when the database is reopened', () => {
    const directory = (0, node_fs_1.mkdtempSync)((0, node_path_1.join)((0, node_os_1.tmpdir)(), 'bank-test-'));
    const dbPath = (0, node_path_1.join)(directory, 'bank.db');
    try {
        const first = (0, store_1.createStore)(dbPath);
        const account = fundedAccount(first, 'Ann', 1234);
        first.close();
        const second = (0, store_1.createStore)(dbPath);
        strict_1.default.equal(second.getAccount(account.id).balanceCents, 1234);
        strict_1.default.equal(second.listTransactions(account.id).length, 1);
        second.close();
    }
    finally {
        (0, node_fs_1.rmSync)(directory, { recursive: true, force: true });
    }
});
