'use client';

import { useCallback, useEffect, useState, type FormEvent } from 'react';
import { dollarsToCents, formatCents } from '@/lib/money';

type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

type AccountsResponse = { accounts: Account[] };
type AccountResponse = { account: Account };
type TransferResponse = { from: Account; to: Account };

async function postJson<T>(url: string, body: unknown): Promise<T> {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  let data: ({ error?: string } & Partial<T>) = {};
  try {
    data = (await response.json()) as { error?: string } & Partial<T>;
  } catch {
    // The status below still produces a useful message.
  }
  if (!response.ok) {
    throw new Error(data.error ?? `Request failed (${response.status}).`);
  }
  return data as T;
}

function describeError(error: unknown): string {
  return error instanceof Error ? error.message : 'Something went wrong.';
}

export default function BankApp() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [notice, setNotice] = useState('');
  const [newName, setNewName] = useState('');
  const [depositAccountId, setDepositAccountId] = useState('');
  const [depositAmount, setDepositAmount] = useState('');
  const [withdrawAccountId, setWithdrawAccountId] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');
  const [transferFromId, setTransferFromId] = useState('');
  const [transferToId, setTransferToId] = useState('');
  const [transferAmount, setTransferAmount] = useState('');

  const loadAccounts = useCallback(async () => {
    try {
      const response = await fetch('/api/accounts', { cache: 'no-store' });
      if (!response.ok) {
        throw new Error(`Could not load accounts (${response.status}).`);
      }
      const data = (await response.json()) as AccountsResponse;
      setAccounts(data.accounts);
    } catch (error) {
      setNotice(describeError(error));
    }
  }, []);

  useEffect(() => {
    void loadAccounts();
  }, [loadAccounts]);

  useEffect(() => {
    if (accounts.length === 0) {
      setDepositAccountId('');
      setWithdrawAccountId('');
      setTransferFromId('');
      setTransferToId('');
      return;
    }
    const ids = new Set(accounts.map((account) => String(account.id)));
    const firstId = String(accounts[0].id);
    setDepositAccountId((current) => (ids.has(current) ? current : firstId));
    setWithdrawAccountId((current) => (ids.has(current) ? current : firstId));
    setTransferFromId((current) => (ids.has(current) ? current : firstId));
    setTransferToId((current) => {
      if (ids.has(current)) {
        return current;
      }
      return accounts.length > 1 ? String(accounts[1].id) : '';
    });
  }, [accounts]);

  function amountOrNotice(input: string): number | null {
    const amountCents = dollarsToCents(input);
    if (amountCents === null) {
      setNotice(
        'Enter a positive dollar amount with up to two decimals, such as 12.34.',
      );
      return null;
    }
    return amountCents;
  }

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = newName.trim();
    if (!name) {
      setNotice('Enter a name for the account.');
      return;
    }
    try {
      const { account } = await postJson<AccountResponse>('/api/accounts', {
        name,
      });
      setNewName('');
      setNotice(`Created ${account.name}.`);
      await loadAccounts();
    } catch (error) {
      setNotice(describeError(error));
    }
  }

  async function handleDeposit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!depositAccountId) {
      setNotice('Choose an account to deposit into.');
      return;
    }
    const amountCents = amountOrNotice(depositAmount);
    if (amountCents === null) {
      return;
    }
    try {
      const { account } = await postJson<AccountResponse>(
        `/api/accounts/${depositAccountId}/deposit`,
        { amountCents },
      );
      setDepositAmount('');
      setNotice(`Deposited ${formatCents(amountCents)} into ${account.name}.`);
      await loadAccounts();
    } catch (error) {
      setNotice(describeError(error));
    }
  }

  async function handleWithdraw(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!withdrawAccountId) {
      setNotice('Choose an account to withdraw from.');
      return;
    }
    const amountCents = amountOrNotice(withdrawAmount);
    if (amountCents === null) {
      return;
    }
    try {
      const { account } = await postJson<AccountResponse>(
        `/api/accounts/${withdrawAccountId}/withdraw`,
        { amountCents },
      );
      setWithdrawAmount('');
      setNotice(
        `Withdrew ${formatCents(amountCents)} from ${account.name}.`,
      );
      await loadAccounts();
    } catch (error) {
      setNotice(describeError(error));
    }
  }

  async function handleTransfer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!transferFromId || !transferToId) {
      setNotice('Choose both a source and a destination account.');
      return;
    }
    if (transferFromId === transferToId) {
      setNotice('Choose two different accounts.');
      return;
    }
    const amountCents = amountOrNotice(transferAmount);
    if (amountCents === null) {
      return;
    }
    try {
      const result = await postJson<TransferResponse>('/api/transfers', {
        fromId: Number(transferFromId),
        toId: Number(transferToId),
        amountCents,
      });
      setTransferAmount('');
      setNotice(
        `Transferred ${formatCents(amountCents)} from ${result.from.name} to ${result.to.name}.`,
      );
      await loadAccounts();
    } catch (error) {
      setNotice(describeError(error));
    }
  }

  return (
    <div className="bank">
      <p
        data-testid="notice"
        className={notice ? 'notice' : 'notice notice-empty'}
        role="status"
        aria-live="polite"
      >
        {notice}
      </p>

      <section className="panel">
        <h2>Accounts</h2>
        <ul data-testid="account-list" className="account-list">
          {accounts.length === 0 ? (
            <li className="account-empty">No accounts yet.</li>
          ) : (
            accounts.map((account) => (
              <li
                key={account.id}
                data-testid="account-row"
                data-account-id={account.id}
                className="account-row"
              >
                <span className="account-name">{account.name}</span>{' '}
                <span className="account-balance">
                  {formatCents(account.balanceCents)}
                </span>
              </li>
            ))
          )}
        </ul>

        <form className="form create-form" onSubmit={handleCreate}>
          <label>
            <span>New account name</span>
            <input
              data-testid="create-name"
              value={newName}
              onChange={(event) => setNewName(event.target.value)}
              placeholder="e.g. Checking"
              aria-label="New account name"
              autoComplete="off"
            />
          </label>
          <button data-testid="create-submit" type="submit">
            Create account
          </button>
        </form>
      </section>

      <div className="panel-grid">
        <section className="panel">
          <h2>Deposit</h2>
          <form className="form" onSubmit={handleDeposit}>
            <label>
              <span>Account</span>
              <select
                data-testid="deposit-account"
                value={depositAccountId}
                onChange={(event) => setDepositAccountId(event.target.value)}
                aria-label="Deposit account"
              >
                <option value="">Select an account</option>
                {accounts.map((account) => (
                  <option key={account.id} value={account.id}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <span>Amount (USD)</span>
              <input
                data-testid="deposit-amount"
                value={depositAmount}
                onChange={(event) => setDepositAmount(event.target.value)}
                placeholder="12.34"
                inputMode="decimal"
                aria-label="Deposit amount"
                autoComplete="off"
              />
            </label>
            <button data-testid="deposit-submit" type="submit">
              Deposit
            </button>
          </form>
        </section>

        <section className="panel">
          <h2>Withdraw</h2>
          <form className="form" onSubmit={handleWithdraw}>
            <label>
              <span>Account</span>
              <select
                data-testid="withdraw-account"
                value={withdrawAccountId}
                onChange={(event) => setWithdrawAccountId(event.target.value)}
                aria-label="Withdrawal account"
              >
                <option value="">Select an account</option>
                {accounts.map((account) => (
                  <option key={account.id} value={account.id}>
                    {account.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              <span>Amount (USD)</span>
              <input
                data-testid="withdraw-amount"
                value={withdrawAmount}
                onChange={(event) => setWithdrawAmount(event.target.value)}
                placeholder="12.34"
                inputMode="decimal"
                aria-label="Withdrawal amount"
                autoComplete="off"
              />
            </label>
            <button data-testid="withdraw-submit" type="submit">
              Withdraw
            </button>
          </form>
        </section>
      </div>

      <section className="panel">
        <h2>Transfer</h2>
        <form className="form transfer-form" onSubmit={handleTransfer}>
          <label>
            <span>From</span>
            <select
              data-testid="transfer-from"
              value={transferFromId}
              onChange={(event) => setTransferFromId(event.target.value)}
              aria-label="Transfer from account"
            >
              <option value="">Select an account</option>
              {accounts.map((account) => (
                <option key={account.id} value={account.id}>
                  {account.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            <span>To</span>
            <select
              data-testid="transfer-to"
              value={transferToId}
              onChange={(event) => setTransferToId(event.target.value)}
              aria-label="Transfer to account"
            >
              <option value="">Select an account</option>
              {accounts.map((account) => (
                <option key={account.id} value={account.id}>
                  {account.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            <span>Amount (USD)</span>
            <input
              data-testid="transfer-amount"
              value={transferAmount}
              onChange={(event) => setTransferAmount(event.target.value)}
              placeholder="12.34"
              inputMode="decimal"
              aria-label="Transfer amount"
              autoComplete="off"
            />
          </label>
          <button data-testid="transfer-submit" type="submit">
            Transfer
          </button>
        </form>
      </section>
    </div>
  );
}
