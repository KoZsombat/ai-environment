'use client';

import { useCallback, useEffect, useState } from 'react';
import { dollarsToCents, formatCents } from '../lib/money';

async function apiRequest(path, options) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  let data = {};
  try {
    data = await response.json();
  } catch {
    // Ignore non-JSON error responses.
  }
  if (!response.ok) {
    throw new Error(data.error || `Request failed (${response.status})`);
  }
  return data;
}

export default function Home() {
  const [accounts, setAccounts] = useState([]);
  const [notice, setNotice] = useState({ text: '', kind: '' });
  const [busy, setBusy] = useState(false);

  const [name, setName] = useState('');
  const [depositAccount, setDepositAccount] = useState('');
  const [depositAmount, setDepositAmount] = useState('');
  const [withdrawAccount, setWithdrawAccount] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');
  const [transferFrom, setTransferFrom] = useState('');
  const [transferTo, setTransferTo] = useState('');
  const [transferAmount, setTransferAmount] = useState('');

  const refresh = useCallback(async () => {
    const data = await apiRequest('/api/accounts');
    setAccounts(data.accounts);
    return data.accounts;
  }, []);

  useEffect(() => {
    refresh().catch((error) => setNotice({ text: error.message, kind: 'error' }));
  }, [refresh]);

  useEffect(() => {
    const ids = new Set(accounts.map((account) => String(account.id)));
    const first = accounts.length > 0 ? String(accounts[0].id) : '';
    const second = accounts.length > 1 ? String(accounts[1].id) : first;

    setDepositAccount((current) => (ids.has(current) ? current : first));
    setWithdrawAccount((current) => (ids.has(current) ? current : first));
    setTransferFrom((current) => (ids.has(current) ? current : first));
    setTransferTo((current) => (ids.has(current) ? current : second));
  }, [accounts]);

  async function run(action, successMessage) {
    if (busy) return;
    setBusy(true);
    try {
      await action();
      await refresh();
      setNotice({ text: successMessage, kind: 'success' });
    } catch (error) {
      setNotice({ text: error.message, kind: 'error' });
    } finally {
      setBusy(false);
    }
  }

  function parseAmount(value) {
    const cents = dollarsToCents(value);
    if (cents === null) {
      setNotice({ text: 'Enter a valid amount in dollars, for example 12.34', kind: 'error' });
      return null;
    }
    return cents;
  }

  function handleCreate(event) {
    event.preventDefault();
    if (!name.trim()) {
      setNotice({ text: 'Enter an account name', kind: 'error' });
      return;
    }
    run(async () => {
      const data = await apiRequest('/api/accounts', {
        method: 'POST',
        body: JSON.stringify({ name }),
      });
      setName('');
      return data;
    }, 'Account created');
  }

  function handleDeposit(event) {
    event.preventDefault();
    const cents = parseAmount(depositAmount);
    if (cents === null) return;
    if (!depositAccount) {
      setNotice({ text: 'Select an account', kind: 'error' });
      return;
    }
    run(async () => {
      const data = await apiRequest(`/api/accounts/${depositAccount}/deposit`, {
        method: 'POST',
        body: JSON.stringify({ amountCents: cents }),
      });
      setDepositAmount('');
      return data;
    }, `Deposited ${formatCents(cents)}`);
  }

  function handleWithdraw(event) {
    event.preventDefault();
    const cents = parseAmount(withdrawAmount);
    if (cents === null) return;
    if (!withdrawAccount) {
      setNotice({ text: 'Select an account', kind: 'error' });
      return;
    }
    run(async () => {
      const data = await apiRequest(`/api/accounts/${withdrawAccount}/withdraw`, {
        method: 'POST',
        body: JSON.stringify({ amountCents: cents }),
      });
      setWithdrawAmount('');
      return data;
    }, `Withdrew ${formatCents(cents)}`);
  }

  function handleTransfer(event) {
    event.preventDefault();
    const cents = parseAmount(transferAmount);
    if (cents === null) return;
    if (!transferFrom || !transferTo) {
      setNotice({ text: 'Select both accounts', kind: 'error' });
      return;
    }
    run(async () => {
      const data = await apiRequest('/api/transfers', {
        method: 'POST',
        body: JSON.stringify({
          fromId: Number(transferFrom),
          toId: Number(transferTo),
          amountCents: cents,
        }),
      });
      setTransferAmount('');
      return data;
    }, `Transferred ${formatCents(cents)}`);
  }

  return (
    <main>
      <h1>Bank</h1>

      <p data-testid="notice" className={`notice ${notice.kind}`} role="status">
        {notice.text}
      </p>

      <section>
        <h2>Create account</h2>
        <form onSubmit={handleCreate}>
          <input
            data-testid="create-name"
            type="text"
            placeholder="Account name"
            value={name}
            onChange={(event) => setName(event.target.value)}
          />
          <button data-testid="create-submit" type="submit" disabled={busy}>
            Create
          </button>
        </form>
      </section>

      <section>
        <h2>Accounts</h2>
        <ul data-testid="account-list">
          {accounts.map((account) => (
            <li
              key={account.id}
              data-testid="account-row"
              data-account-id={account.id}
              className="account-row"
            >
              <span className="account-name">{account.name}</span>
              <span className="account-balance">{formatCents(account.balanceCents)}</span>
            </li>
          ))}
        </ul>
        {accounts.length === 0 && <p className="empty">No accounts yet.</p>}
      </section>

      <section>
        <h2>Deposit</h2>
        <form onSubmit={handleDeposit}>
          <select
            data-testid="deposit-account"
            aria-label="Deposit account"
            value={depositAccount}
            onChange={(event) => setDepositAccount(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={String(account.id)}>
                {account.name}
              </option>
            ))}
          </select>
          <input
            data-testid="deposit-amount"
            type="text"
            inputMode="decimal"
            placeholder="12.34"
            value={depositAmount}
            onChange={(event) => setDepositAmount(event.target.value)}
          />
          <button data-testid="deposit-submit" type="submit" disabled={busy}>
            Deposit
          </button>
        </form>
      </section>

      <section>
        <h2>Withdraw</h2>
        <form onSubmit={handleWithdraw}>
          <select
            data-testid="withdraw-account"
            aria-label="Withdraw account"
            value={withdrawAccount}
            onChange={(event) => setWithdrawAccount(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={String(account.id)}>
                {account.name}
              </option>
            ))}
          </select>
          <input
            data-testid="withdraw-amount"
            type="text"
            inputMode="decimal"
            placeholder="12.34"
            value={withdrawAmount}
            onChange={(event) => setWithdrawAmount(event.target.value)}
          />
          <button data-testid="withdraw-submit" type="submit" disabled={busy}>
            Withdraw
          </button>
        </form>
      </section>

      <section>
        <h2>Transfer</h2>
        <form onSubmit={handleTransfer}>
          <select
            data-testid="transfer-from"
            aria-label="Transfer from"
            value={transferFrom}
            onChange={(event) => setTransferFrom(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={String(account.id)}>
                {account.name}
              </option>
            ))}
          </select>
          <select
            data-testid="transfer-to"
            aria-label="Transfer to"
            value={transferTo}
            onChange={(event) => setTransferTo(event.target.value)}
          >
            {accounts.map((account) => (
              <option key={account.id} value={String(account.id)}>
                {account.name}
              </option>
            ))}
          </select>
          <input
            data-testid="transfer-amount"
            type="text"
            inputMode="decimal"
            placeholder="12.34"
            value={transferAmount}
            onChange={(event) => setTransferAmount(event.target.value)}
          />
          <button data-testid="transfer-submit" type="submit" disabled={busy}>
            Transfer
          </button>
        </form>
      </section>
    </main>
  );
}
