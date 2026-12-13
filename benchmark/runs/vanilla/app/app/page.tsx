'use client';

import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';

type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

type AccountsResponse = { accounts: Account[] };

function formatCents(cents: number): string {
  return `$${(cents / 100).toFixed(2)}`;
}

function dollarsToCents(value: string): number | null {
  const text = value.trim();
  if (!/^\d+(?:\.\d{1,2})?$/.test(text)) {
    return null;
  }
  const [whole, fraction = ''] = text.split('.');
  const cents = Number(whole) * 100 + Number((fraction + '00').slice(0, 2));
  if (!Number.isSafeInteger(cents) || cents <= 0) {
    return null;
  }
  return cents;
}

async function responseError(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { error?: unknown };
    if (typeof data.error === 'string' && data.error.length > 0) {
      return data.error;
    }
  } catch {
    // Fall through to the generic message.
  }
  return `Request failed with status ${response.status}`;
}

export default function HomePage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [notice, setNotice] = useState('');

  const [createName, setCreateName] = useState('');

  const [depositId, setDepositId] = useState('');
  const [depositAmount, setDepositAmount] = useState('');

  const [withdrawId, setWithdrawId] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');

  const [transferFrom, setTransferFrom] = useState('');
  const [transferTo, setTransferTo] = useState('');
  const [transferAmount, setTransferAmount] = useState('');

  const loadAccounts = useCallback(async () => {
    const response = await fetch('/api/accounts', { cache: 'no-store' });
    if (!response.ok) {
      setNotice(await responseError(response));
      return;
    }
    const data = (await response.json()) as AccountsResponse;
    setAccounts(data.accounts);
  }, []);

  useEffect(() => {
    void loadAccounts();
  }, [loadAccounts]);

  useEffect(() => {
    if (accounts.length === 0) {
      return;
    }
    const ids = accounts.map((account) => String(account.id));
    const first = ids[0];
    const validFrom = ids.includes(transferFrom) ? transferFrom : first;

    setDepositId((current) => (ids.includes(current) ? current : first));
    setWithdrawId((current) => (ids.includes(current) ? current : first));
    setTransferFrom(validFrom);
    setTransferTo((current) => {
      if (ids.includes(current) && current !== validFrom) {
        return current;
      }
      return ids.find((id) => id !== validFrom) ?? validFrom;
    });
  }, [accounts]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = createName.trim();
    if (!name) {
      setNotice('Enter an account name.');
      return;
    }

    const response = await fetch('/api/accounts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    });
    if (!response.ok) {
      setNotice(await responseError(response));
      return;
    }

    setCreateName('');
    await loadAccounts();
    setNotice(`Created account "${name}".`);
  }

  async function handleDeposit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!depositId) {
      setNotice('Select an account to deposit into.');
      return;
    }
    const cents = dollarsToCents(depositAmount);
    if (cents === null) {
      setNotice('Enter a positive dollar amount with up to two decimals, e.g. 12.34.');
      return;
    }

    const response = await fetch(`/api/accounts/${depositId}/deposit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ amountCents: cents }),
    });
    if (!response.ok) {
      setNotice(await responseError(response));
      return;
    }

    setDepositAmount('');
    await loadAccounts();
    setNotice(`Deposited ${formatCents(cents)}.`);
  }

  async function handleWithdraw(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!withdrawId) {
      setNotice('Select an account to withdraw from.');
      return;
    }
    const cents = dollarsToCents(withdrawAmount);
    if (cents === null) {
      setNotice('Enter a positive dollar amount with up to two decimals, e.g. 12.34.');
      return;
    }

    const response = await fetch(`/api/accounts/${withdrawId}/withdraw`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ amountCents: cents }),
    });
    if (!response.ok) {
      setNotice(await responseError(response));
      return;
    }

    setWithdrawAmount('');
    await loadAccounts();
    setNotice(`Withdrew ${formatCents(cents)}.`);
  }

  async function handleTransfer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!transferFrom || !transferTo) {
      setNotice('Select both a source and a destination account.');
      return;
    }
    if (transferFrom === transferTo) {
      setNotice('Choose two different accounts for a transfer.');
      return;
    }
    const cents = dollarsToCents(transferAmount);
    if (cents === null) {
      setNotice('Enter a positive dollar amount with up to two decimals, e.g. 12.34.');
      return;
    }

    const response = await fetch('/api/transfers', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        fromId: Number(transferFrom),
        toId: Number(transferTo),
        amountCents: cents,
      }),
    });
    if (!response.ok) {
      setNotice(await responseError(response));
      return;
    }

    setTransferAmount('');
    await loadAccounts();
    setNotice(`Transferred ${formatCents(cents)}.`);
  }

  return (
    <main>
      <h1>Bank</h1>
      <p className="subtitle">Create accounts, move money, and watch the balances update.</p>

      <div id="notice" data-testid="notice" role="status" aria-live="polite">
        {notice}
      </div>

      <section className="panel">
        <h2>Accounts</h2>
        <ul id="account-list" data-testid="account-list">
          {accounts.length === 0 ? (
            <li className="empty">No accounts yet.</li>
          ) : (
            accounts.map((account) => (
              <li key={account.id} data-testid="account-row" data-account-id={account.id}>
                <span className="account-name">{account.name}</span>
                <span className="account-balance">{formatCents(account.balanceCents)}</span>
              </li>
            ))
          )}
        </ul>
      </section>

      <section className="panel">
        <h2>Create account</h2>
        <form onSubmit={handleCreate}>
          <label>
            Account name
            <input
              data-testid="create-name"
              value={createName}
              onChange={(event) => setCreateName(event.target.value)}
              placeholder="Checking"
            />
          </label>
          <button type="submit" data-testid="create-submit">
            Create account
          </button>
        </form>
      </section>

      <div className="grid">
        <section className="panel">
          <h2>Deposit</h2>
          <form onSubmit={handleDeposit}>
            <label>
              Account
              <select
                data-testid="deposit-account"
                value={depositId}
                onChange={(event) => setDepositId(event.target.value)}
              >
                {accounts.map((account) => (
                  <option key={account.id} value={String(account.id)}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Amount (dollars)
              <input
                data-testid="deposit-amount"
                inputMode="decimal"
                value={depositAmount}
                onChange={(event) => setDepositAmount(event.target.value)}
                placeholder="12.34"
              />
            </label>
            <button type="submit" data-testid="deposit-submit">
              Deposit
            </button>
          </form>
        </section>

        <section className="panel">
          <h2>Withdraw</h2>
          <form onSubmit={handleWithdraw}>
            <label>
              Account
              <select
                data-testid="withdraw-account"
                value={withdrawId}
                onChange={(event) => setWithdrawId(event.target.value)}
              >
                {accounts.map((account) => (
                  <option key={account.id} value={String(account.id)}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Amount (dollars)
              <input
                data-testid="withdraw-amount"
                inputMode="decimal"
                value={withdrawAmount}
                onChange={(event) => setWithdrawAmount(event.target.value)}
                placeholder="12.34"
              />
            </label>
            <button type="submit" data-testid="withdraw-submit">
              Withdraw
            </button>
          </form>
        </section>

        <section className="panel">
          <h2>Transfer</h2>
          <form onSubmit={handleTransfer}>
            <label>
              From
              <select
                data-testid="transfer-from"
                value={transferFrom}
                onChange={(event) => setTransferFrom(event.target.value)}
              >
                {accounts.map((account) => (
                  <option key={account.id} value={String(account.id)}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              To
              <select
                data-testid="transfer-to"
                value={transferTo}
                onChange={(event) => setTransferTo(event.target.value)}
              >
                {accounts.map((account) => (
                  <option key={account.id} value={String(account.id)}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Amount (dollars)
              <input
                data-testid="transfer-amount"
                inputMode="decimal"
                value={transferAmount}
                onChange={(event) => setTransferAmount(event.target.value)}
                placeholder="12.34"
              />
            </label>
            <button type="submit" data-testid="transfer-submit">
              Transfer
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}
