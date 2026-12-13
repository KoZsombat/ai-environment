"use client";

import { useCallback, useEffect, useState } from "react";

type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

type TransactionType = "deposit" | "withdraw" | "transfer_in" | "transfer_out";

type Transaction = {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
};

const currency = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function formatCents(cents: number): string {
  return currency.format(cents / 100);
}

function parseDollars(input: string): number | null {
  const value = input.trim();
  if (!/^\d+(\.\d{1,2})?$/.test(value)) return null;
  const [whole, fraction = ""] = value.split(".");
  const cents = Number(whole) * 100 + Number(fraction.padEnd(2, "0"));
  return Number.isSafeInteger(cents) && cents > 0 ? cents : null;
}

async function api<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(
    path,
    body === undefined
      ? { cache: "no-store" }
      : {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
  );
  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const message =
      data !== null && typeof data === "object" && "error" in data
        ? String((data as { error: unknown }).error)
        : `Request failed with status ${response.status}`;
    throw new Error(message);
  }
  return data as T;
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "Something went wrong";
}

export default function Home() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);

  const [name, setName] = useState("");
  const [amounts, setAmounts] = useState<Record<number, string>>({});

  const [transferFrom, setTransferFrom] = useState("");
  const [transferTo, setTransferTo] = useState("");
  const [transferAmount, setTransferAmount] = useState("");

  const [historyId, setHistoryId] = useState<number | null>(null);
  const [history, setHistory] = useState<Transaction[]>([]);

  const refresh = useCallback(async () => {
    const data = await api<{ accounts: Account[] }>("/api/accounts");
    setAccounts(data.accounts);
  }, []);

  useEffect(() => {
    refresh()
      .catch((error) => setNotice({ kind: "error", text: errorMessage(error) }))
      .finally(() => setLoading(false));
  }, [refresh]);

  useEffect(() => {
    if (accounts.length === 0) return;
    setTransferFrom((current) =>
      accounts.some((account) => String(account.id) === current)
        ? current
        : String(accounts[0].id)
    );
    setTransferTo((current) =>
      accounts.some((account) => String(account.id) === current)
        ? current
        : String(accounts[accounts.length - 1].id)
    );
  }, [accounts]);

  const run = useCallback(async (action: () => Promise<void>) => {
    setBusy(true);
    setNotice(null);
    try {
      await action();
    } catch (error) {
      setNotice({ kind: "error", text: errorMessage(error) });
    } finally {
      setBusy(false);
    }
  }, []);

  const loadHistory = useCallback(async (accountId: number) => {
    const data = await api<{ transactions: Transaction[] }>(
      `/api/accounts/${accountId}/transactions`
    );
    setHistory(data.transactions);
  }, []);

  const handleCreate = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    void run(async () => {
      const data = await api<{ account: Account }>("/api/accounts", { name });
      setName("");
      setNotice({ kind: "success", text: `Created account ${data.account.name}` });
      await refresh();
    });
  };

  const handleMove = (account: Account, kind: "deposit" | "withdraw") => {
    const amountCents = parseDollars(amounts[account.id] ?? "");
    if (amountCents === null) {
      setNotice({ kind: "error", text: "Enter a positive amount with at most two decimals." });
      return;
    }
    void run(async () => {
      const data = await api<{ account: Account }>(
        `/api/accounts/${account.id}/${kind}`,
        { amountCents }
      );
      setAmounts((current) => ({ ...current, [account.id]: "" }));
      setNotice({
        kind: "success",
        text: `${kind === "deposit" ? "Deposited" : "Withdrew"} ${formatCents(amountCents)} ${
          kind === "deposit" ? "into" : "from"
        } ${data.account.name}`,
      });
      await refresh();
      if (historyId === account.id) await loadHistory(account.id);
    });
  };

  const handleTransfer = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const amountCents = parseDollars(transferAmount);
    const fromId = Number(transferFrom);
    const toId = Number(transferTo);
    if (amountCents === null) {
      setNotice({ kind: "error", text: "Enter a positive amount with at most two decimals." });
      return;
    }
    if (!fromId || !toId || fromId === toId) {
      setNotice({ kind: "error", text: "Choose two different accounts." });
      return;
    }
    void run(async () => {
      const data = await api<{ from: Account; to: Account }>("/api/transfers", {
        fromId,
        toId,
        amountCents,
      });
      setTransferAmount("");
      setNotice({
        kind: "success",
        text: `Transferred ${formatCents(amountCents)} from ${data.from.name} to ${data.to.name}`,
      });
      await refresh();
      if (historyId === fromId || historyId === toId) await loadHistory(historyId);
    });
  };

  const toggleHistory = (accountId: number) => {
    if (historyId === accountId) {
      setHistoryId(null);
      setHistory([]);
      return;
    }
    setHistoryId(accountId);
    setHistory([]);
    void run(async () => {
      await loadHistory(accountId);
    });
  };

  return (
    <main>
      <h1>Bank</h1>
      <p className="subtitle">Create accounts, move money, and check balances.</p>

      {notice ? <div className={`notice ${notice.kind}`}>{notice.text}</div> : null}

      <section className="card">
        <h2>New account</h2>
        <form className="row" onSubmit={handleCreate}>
          <input
            type="text"
            placeholder="Account name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            required
            maxLength={200}
          />
          <button type="submit" disabled={busy || name.trim().length === 0}>
            Create account
          </button>
        </form>
      </section>

      <section className="card">
        <h2>Accounts</h2>
        {loading ? (
          <p className="empty">Loading…</p>
        ) : accounts.length === 0 ? (
          <p className="empty">No accounts yet.</p>
        ) : (
          <div className="account-list">
            {accounts.map((account) => (
              <div className="account" key={account.id}>
                <div className="account-head">
                  <span className="account-name">{account.name}</span>
                  <span className="balance">{formatCents(account.balanceCents)}</span>
                </div>
                <div className="account-actions">
                  <input
                    type="text"
                    inputMode="decimal"
                    placeholder="Amount (USD)"
                    aria-label={`Amount for ${account.name}`}
                    value={amounts[account.id] ?? ""}
                    onChange={(event) =>
                      setAmounts((current) => ({
                        ...current,
                        [account.id]: event.target.value,
                      }))
                    }
                  />
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => handleMove(account, "deposit")}
                  >
                    Deposit
                  </button>
                  <button
                    type="button"
                    className="secondary"
                    disabled={busy}
                    onClick={() => handleMove(account, "withdraw")}
                  >
                    Withdraw
                  </button>
                  <button
                    type="button"
                    className="secondary"
                    disabled={busy}
                    onClick={() => toggleHistory(account.id)}
                  >
                    {historyId === account.id ? "Hide history" : "History"}
                  </button>
                </div>
                {historyId === account.id ? (
                  <div className="transactions">
                    {history.length === 0 ? (
                      <p className="empty">No transactions yet.</p>
                    ) : (
                      <table>
                        <thead>
                          <tr>
                            <th>Type</th>
                            <th>Amount</th>
                            <th>Date</th>
                          </tr>
                        </thead>
                        <tbody>
                          {history.map((transaction) => {
                            const incoming =
                              transaction.type === "deposit" ||
                              transaction.type === "transfer_in";
                            return (
                              <tr key={transaction.id}>
                                <td>{transaction.type.replace("_", " ")}</td>
                                <td className={incoming ? "amount-in" : "amount-out"}>
                                  {incoming ? "+" : "−"}
                                  {formatCents(transaction.amountCents)}
                                </td>
                                <td className="muted">
                                  {new Date(transaction.createdAt).toLocaleString()}
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    )}
                  </div>
                ) : null}
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="card">
        <h2>Transfer</h2>
        <form className="row" onSubmit={handleTransfer}>
          <select
            aria-label="From account"
            value={transferFrom}
            onChange={(event) => setTransferFrom(event.target.value)}
            disabled={accounts.length === 0}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                From: {account.name}
              </option>
            ))}
          </select>
          <select
            aria-label="To account"
            value={transferTo}
            onChange={(event) => setTransferTo(event.target.value)}
            disabled={accounts.length === 0}
          >
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                To: {account.name}
              </option>
            ))}
          </select>
          <input
            type="text"
            inputMode="decimal"
            placeholder="Amount (USD)"
            aria-label="Transfer amount"
            value={transferAmount}
            onChange={(event) => setTransferAmount(event.target.value)}
          />
          <button type="submit" disabled={busy || accounts.length === 0}>
            Transfer
          </button>
        </form>
      </section>
    </main>
  );
}
