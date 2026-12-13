"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.store = void 0;
const node_path_1 = require("node:path");
const store_1 = require("./store");
const globalForStore = globalThis;
exports.store = globalForStore.__bankStore ??
    (0, store_1.createStore)(process.env.BANK_DB_PATH ?? (0, node_path_1.join)(process.cwd(), 'data', 'bank.db'));
if (process.env.NODE_ENV !== 'production') {
    globalForStore.__bankStore = exports.store;
}
