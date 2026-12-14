import fs from 'node:fs';
import path from 'node:path';
import { createBank, type Bank } from './bank';

const globalForBank = globalThis as unknown as { __bank?: Bank };

export function getBank(): Bank {
  if (!globalForBank.__bank) {
    const dataDirectory = path.join(process.cwd(), 'data');
    fs.mkdirSync(dataDirectory, { recursive: true });
    globalForBank.__bank = createBank(
      path.join(dataDirectory, 'bank.db'),
    );
  }
  return globalForBank.__bank;
}
