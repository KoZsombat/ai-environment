import { join } from 'node:path';
import { createStore, type BankStore } from './store';

const globalForStore = globalThis as typeof globalThis & { __bankStore?: BankStore };

export const store: BankStore =
  globalForStore.__bankStore ??
  createStore(process.env.BANK_DB_PATH ?? join(process.cwd(), 'data', 'bank.db'));

if (process.env.NODE_ENV !== 'production') {
  globalForStore.__bankStore = store;
}
