'use client';

import { useCallback, useEffect, useState, type FormEvent } from 'react';

interface Account {
  id: number;
  name: string;
  balanceCents: number;
  overdraftLimitCents: number;
}

type NoticeKind = 'info' | 'error';

function isAccount(value: unknown): value is Account {
  return (
    value !== null &&
    typeof value === 'object' &&
    'id' in value &&
    typeof value.id === 'number' &&
    'name' in value &&
    typeof value.name === 'string' &&
    'balanceCents' in value &&
    typeof value.balanceCents === 'number' &&
    'overdraftLimitCents' in value &&
    typeof value.overdraftLimitCents === 'number'
  );
}

function accountsFrom(payload: unknown): Account[] {
  if (payload !== null && typeof payload === 'object' && 'accounts' in payload) {
    const { accounts } = payload;
    if (Array.isArray(accounts)) {
      return accounts.filter(isAccount);
    }
  }
  return [];
}

function formatMoney(cents: number): string {
  const sign = cents < 0 ? '-' : '';
  return `${sign}$${(Math.abs(cents) / 100).toFixed(2)}`;
}

export function parseDollarsToCents(input: string): number | null {
  const match = /^(\d+)(?:\.(\d{1,2}))?$/.exec(input.trim());
  if (!match) {
    return null;
  }
  const cents = Number(match[1]) * 100 + Number((match[2] ?? '').padEnd(2, '0'));
  return Number.isSafeInteger(cents) && cents > 0 ? cents : null;
}

function parseLimitDollarsToCents(input: string): number | null {
  const match = /^(\d+)(?:\.(\d{1,2}))?$/.exec(input.trim());
  if (!match) {
    return null;
  }
  const cents = Number(match[1]) * 100 + Number((match[2] ?? '').padEnd(2, '0'));
  return Number.isSafeInteger(cents) && cents >= 0 ? cents : null;
}

function newRequestId(): string {
  const cryptoApi = globalThis.crypto;
  if (cryptoApi && typeof cryptoApi.randomUUID === 'function') {
    return cryptoApi.randomUUID();
  }
  return `req-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

function selectedAccountId(current: string, accounts: Account[], preferredIndex: number): string {
  if (accounts.some((account) => String(account.id) === current)) {
    return current;
  }
  const fallback = accounts[Math.min(preferredIndex, accounts.length - 1)];
  return fallback ? String(fallback.id) : '';
}

async function request(path: string, body: unknown): Promise<void> {
  const response = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const message =
      payload !== null &&
      typeof payload === 'object' &&
      'error' in payload &&
      typeof payload.error === 'string'
        ? payload.error
        : `Request failed (${response.status})`;
    throw new Error(message);
  }
}

export default function HomePage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [notice, setNotice] = useState('');
  const [noticeKind, setNoticeKind] = useState<NoticeKind>('info');
  const [busy, setBusy] = useState(false);

  const [createName, setCreateName] = useState('');

  const [depositId, setDepositId] = useState('');
  const [depositAmount, setDepositAmount] = useState('');

  const [withdrawId, setWithdrawId] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');

  const [overdraftId, setOverdraftId] = useState('');
  const [overdraftLimit, setOverdraftLimit] = useState('');

  const [transferFrom, setTransferFrom] = useState('');
  const [transferTo, setTransferTo] = useState('');
  const [transferAmount, setTransferAmount] = useState('');

  const loadAccounts = useCallback(async () => {
    const response = await fetch('/api/accounts', { cache: 'no-store' });
    if (!response.ok) {
      throw new Error(`Failed to load accounts (${response.status})`);
    }
    const payload: unknown = await response.json();
    setAccounts(accountsFrom(payload));
  }, []);

  useEffect(() => {
    loadAccounts().catch((error: unknown) => {
      setNoticeKind('error');
      setNotice(error instanceof Error ? error.message : 'Failed to load accounts');
    });
  }, [loadAccounts]);

  function showNotice(kind: NoticeKind, message: string): void {
    setNoticeKind(kind);
    setNotice(message);
  }

  async function run(action: () => Promise<void>): Promise<void> {
    setBusy(true);
    try {
      await action();
      await loadAccounts();
    } catch (error) {
      showNotice('error', error instanceof Error ? error.message : 'Something went wrong');
    } finally {
      setBusy(false);
    }
  }

  const depositSelection = selectedAccountId(depositId, accounts, 0);
  const withdrawSelection = selectedAccountId(withdrawId, accounts, 0);
  const overdraftSelection = selectedAccountId(overdraftId, accounts, 0);
  const transferFromSelection = selectedAccountId(transferFrom, accounts, 0);
  const transferToSelection = selectedAccountId(transferTo, accounts, 1);

  async function onCreate(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (busy) return;
    const name = createName.trim();
    if (!name) {
      showNotice('error', 'Enter an account name.');
      return;
    }
    await run(async () => {
      await request('/api/accounts', { name });
      setCreateName('');
      showNotice('info', `Created account ${name}.`);
    });
  }

  async function onDeposit(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (busy) return;
    const amountCents = parseDollarsToCents(depositAmount);
    if (amountCents === null) {
      showNotice('error', 'Enter an amount in dollars, for example 12.34.');
      return;
    }
    if (!depositSelection) {
      showNotice('error', 'Create an account first.');
      return;
    }
    await run(async () => {
      await request(`/api/accounts/${depositSelection}/deposit`, { amountCents });
      setDepositAmount('');
      showNotice('info', `Deposited ${formatMoney(amountCents)}.`);
    });
  }

  async function onWithdraw(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (busy) return;
    const amountCents = parseDollarsToCents(withdrawAmount);
    if (amountCents === null) {
      showNotice('error', 'Enter an amount in dollars, for example 12.34.');
      return;
    }
    if (!withdrawSelection) {
      showNotice('error', 'Create an account first.');
      return;
    }
    await run(async () => {
      await request(`/api/accounts/${withdrawSelection}/withdraw`, {
        amountCents,
        requestId: newRequestId(),
      });
      setWithdrawAmount('');
      showNotice('info', `Withdrew ${formatMoney(amountCents)}.`);
    });
  }

  async function onSetOverdraft(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (busy) return;
    const limitCents = parseLimitDollarsToCents(overdraftLimit);
    if (limitCents === null) {
      showNotice('error', 'Enter an overdraft limit in dollars, for example 50.00.');
      return;
    }
    if (!overdraftSelection) {
      showNotice('error', 'Create an account first.');
      return;
    }
    await run(async () => {
      await request(`/api/accounts/${overdraftSelection}/overdraft`, { limitCents });
      setOverdraftLimit('');
      showNotice('info', `Set overdraft limit to ${formatMoney(limitCents)}.`);
    });
  }

  async function onTransfer(event: FormEvent<HTMLFormElement>): Promise<void> {
    event.preventDefault();
    if (busy) return;
    const amountCents = parseDollarsToCents(transferAmount);
    if (amountCents === null) {
      showNotice('error', 'Enter an amount in dollars, for example 12.34.');
      return;
    }
    if (!transferFromSelection || !transferToSelection) {
      showNotice('error', 'Create two accounts first.');
      return;
    }
    await run(async () => {
      await request('/api/transfers', {
        fromId: Number(transferFromSelection),
        toId: Number(transferToSelection),
        amountCents,
      });
      setTransferAmount('');
      showNotice('info', `Transferred ${formatMoney(amountCents)}.`);
    });
  }

  return (
    <main>
      <h1>Bank</h1>
      <p data-testid="notice" id="notice" role="status" className={noticeKind === 'error' ? 'error' : undefined}>
        {notice}
      </p>

      <section aria-labelledby="accounts-heading">
        <h2 id="accounts-heading">Accounts</h2>
        <ul data-testid="account-list">
          {accounts.length === 0 ? (
            <li className="account">No accounts yet.</li>
          ) : (
            accounts.map((account) => (
              <li
                className="account"
                data-testid="account-row"
                data-account-id={account.id}
                key={account.id}
              >
                <div>
                  <span>{account.name}</span>
                  <span className="overdraft">
                    Overdraft {formatMoney(account.overdraftLimitCents)}
                  </span>
                </div>
                <span className="balance">{formatMoney(account.balanceCents)}</span>
              </li>
            ))
          )}
        </ul>
      </section>

      <section aria-labelledby="create-heading">
        <h2 id="create-heading">Create account</h2>
        <form onSubmit={onCreate}>
          <label htmlFor="create-name">Name</label>
          <input
            id="create-name"
            data-testid="create-name"
            value={createName}
            onChange={(event) => setCreateName(event.target.value)}
            autoComplete="off"
          />
          <button type="submit" data-testid="create-submit" disabled={busy}>
            Create
          </button>
        </form>
      </section>

      <section aria-labelledby="deposit-heading">
        <h2 id="deposit-heading">Deposit</h2>
        <form onSubmit={onDeposit}>
          <label htmlFor="deposit-account">Account</label>
          <select
            id="deposit-account"
            data-testid="deposit-account"
            value={depositSelection}
            onChange={(event) => setDepositId(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <label htmlFor="deposit-amount">Amount ($)</label>
          <input
            id="deposit-amount"
            data-testid="deposit-amount"
            value={depositAmount}
            onChange={(event) => setDepositAmount(event.target.value)}
            inputMode="decimal"
            autoComplete="off"
          />
          <button type="submit" data-testid="deposit-submit" disabled={busy}>
            Deposit
          </button>
        </form>
      </section>

      <section aria-labelledby="withdraw-heading">
        <h2 id="withdraw-heading">Withdraw</h2>
        <form onSubmit={onWithdraw}>
          <label htmlFor="withdraw-account">Account</label>
          <select
            id="withdraw-account"
            data-testid="withdraw-account"
            value={withdrawSelection}
            onChange={(event) => setWithdrawId(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <label htmlFor="withdraw-amount">Amount ($)</label>
          <input
            id="withdraw-amount"
            data-testid="withdraw-amount"
            value={withdrawAmount}
            onChange={(event) => setWithdrawAmount(event.target.value)}
            inputMode="decimal"
            autoComplete="off"
          />
          <button type="submit" data-testid="withdraw-submit" disabled={busy}>
            Withdraw
          </button>
        </form>
      </section>

      <section aria-labelledby="overdraft-heading">
        <h2 id="overdraft-heading">Overdraft limit</h2>
        <form onSubmit={onSetOverdraft}>
          <label htmlFor="overdraft-account">Account</label>
          <select
            id="overdraft-account"
            data-testid="overdraft-account"
            value={overdraftSelection}
            onChange={(event) => setOverdraftId(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <label htmlFor="overdraft-limit">Limit ($)</label>
          <input
            id="overdraft-limit"
            data-testid="overdraft-limit"
            value={overdraftLimit}
            onChange={(event) => setOverdraftLimit(event.target.value)}
            inputMode="decimal"
            autoComplete="off"
          />
          <button type="submit" data-testid="overdraft-submit" disabled={busy}>
            Set limit
          </button>
        </form>
      </section>

      <section aria-labelledby="transfer-heading">
        <h2 id="transfer-heading">Transfer</h2>
        <form onSubmit={onTransfer}>
          <label htmlFor="transfer-from">From</label>
          <select
            id="transfer-from"
            data-testid="transfer-from"
            value={transferFromSelection}
            onChange={(event) => setTransferFrom(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <label htmlFor="transfer-to">To</label>
          <select
            id="transfer-to"
            data-testid="transfer-to"
            value={transferToSelection}
            onChange={(event) => setTransferTo(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <label htmlFor="transfer-amount">Amount ($)</label>
          <input
            id="transfer-amount"
            data-testid="transfer-amount"
            value={transferAmount}
            onChange={(event) => setTransferAmount(event.target.value)}
            inputMode="decimal"
            autoComplete="off"
          />
          <button type="submit" data-testid="transfer-submit" disabled={busy}>
            Transfer
          </button>
        </form>
      </section>
    </main>
  );
}
