"use client";

import {
  useCallback,
  useEffect,
  useState,
  type FormEvent,
} from "react";

type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

type AccountsResponse = { accounts: Account[] };
type AccountResponse = { account: Account };

function hasErrorMessage(data: unknown): data is { error: string } {
  return (
    data !== null &&
    typeof data === "object" &&
    "error" in data &&
    typeof data.error === "string"
  );
}

async function call<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  const data: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      hasErrorMessage(data)
        ? data.error
        : `Request failed (${response.status})`,
    );
  }

  return data as T;
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "Something went wrong";
}

function formatCents(cents: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(cents / 100);
}

function parseCentsInput(value: string): number | null {
  const trimmed = value.trim();
  if (!/^[1-9]\d*$/.test(trimmed)) {
    return null;
  }
  const amount = Number(trimmed);
  return Number.isSafeInteger(amount) ? amount : null;
}

const JSON_HEADERS = { "Content-Type": "application/json" };

export default function Home() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [name, setName] = useState("");
  const [amounts, setAmounts] = useState<Record<number, string>>({});
  const [fromId, setFromId] = useState("");
  const [toId, setToId] = useState("");
  const [transferAmount, setTransferAmount] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const loadAccounts = useCallback(async () => {
    const data = await call<AccountsResponse>("/api/accounts");
    setAccounts(data.accounts);
  }, []);

  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        const data = await call<AccountsResponse>("/api/accounts");
        if (!cancelled) {
          setAccounts(data.accounts);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(errorMessage(loadError));
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    const ids = new Set(accounts.map((account) => String(account.id)));

    setFromId((current) => {
      if (ids.has(current)) {
        return current;
      }
      return accounts[0] ? String(accounts[0].id) : "";
    });

    setToId((current) => {
      if (ids.has(current)) {
        return current;
      }
      const fallback = accounts.length > 1 ? accounts[1] : accounts[0];
      return fallback ? String(fallback.id) : "";
    });
  }, [accounts]);

  async function submit(action: () => Promise<void>) {
    if (busy) {
      return;
    }
    setBusy(true);
    setError("");
    try {
      await action();
      await loadAccounts();
    } catch (actionError) {
      setError(errorMessage(actionError));
    } finally {
      setBusy(false);
    }
  }

  function handleCreateAccount(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) {
      setError("Enter an account name.");
      return;
    }

    void submit(async () => {
      await call<AccountResponse>("/api/accounts", {
        method: "POST",
        headers: JSON_HEADERS,
        body: JSON.stringify({ name: trimmed }),
      });
      setName("");
    });
  }

  function moveMoney(accountId: number, kind: "deposit" | "withdraw") {
    const amountCents = parseCentsInput(amounts[accountId] ?? "");
    if (amountCents === null) {
      setError("Enter a positive whole number of cents.");
      return;
    }

    void submit(async () => {
      await call<AccountResponse>(`/api/accounts/${accountId}/${kind}`, {
        method: "POST",
        headers: JSON_HEADERS,
        body: JSON.stringify({ amountCents }),
      });
      setAmounts((current) => ({ ...current, [accountId]: "" }));
    });
  }

  function handleTransfer(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const amountCents = parseCentsInput(transferAmount);
    if (!fromId || !toId) {
      setError("Choose both a source and a destination account.");
      return;
    }
    if (amountCents === null) {
      setError("Enter a positive whole number of cents.");
      return;
    }

    void submit(async () => {
      await call<{ from: Account; to: Account }>("/api/transfers", {
        method: "POST",
        headers: JSON_HEADERS,
        body: JSON.stringify({
          fromId: Number(fromId),
          toId: Number(toId),
          amountCents,
        }),
      });
      setTransferAmount("");
    });
  }

  return (
    <main className="shell">
      <header>
        <h1>Bank</h1>
        <p className="muted">
          Accounts, deposits, withdrawals, and transfers. Amounts are entered in
          cents.
        </p>
      </header>

      {error ? (
        <p className="error" role="alert">
          {error}
        </p>
      ) : null}

      <section className="card">
        <h2>Create account</h2>
        <form className="row" onSubmit={handleCreateAccount}>
          <input
            aria-label="Account name"
            maxLength={100}
            onChange={(event) => setName(event.target.value)}
            placeholder="Account name"
            value={name}
          />
          <button disabled={busy} type="submit">
            Create account
          </button>
        </form>
      </section>

      <section className="card">
        <h2>Accounts</h2>
        {loading ? (
          <p className="muted">Loading…</p>
        ) : accounts.length === 0 ? (
          <p className="muted">No accounts yet. Create one above.</p>
        ) : (
          <ul className="accounts">
            {accounts.map((account) => (
              <li className="account" key={account.id}>
                <div className="account-head">
                  <span className="account-name">{account.name}</span>
                  <span className="balance">
                    {formatCents(account.balanceCents)}
                  </span>
                </div>
                <div className="row">
                  <input
                    aria-label={`Amount in cents for ${account.name}`}
                    inputMode="numeric"
                    onChange={(event) =>
                      setAmounts((current) => ({
                        ...current,
                        [account.id]: event.target.value,
                      }))
                    }
                    placeholder="Amount (cents)"
                    value={amounts[account.id] ?? ""}
                  />
                  <button
                    disabled={busy}
                    onClick={() => moveMoney(account.id, "deposit")}
                    type="button"
                  >
                    Deposit
                  </button>
                  <button
                    className="secondary"
                    disabled={busy}
                    onClick={() => moveMoney(account.id, "withdraw")}
                    type="button"
                  >
                    Withdraw
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card">
        <h2>Transfer</h2>
        <form className="row wrap" onSubmit={handleTransfer}>
          <select
            aria-label="From account"
            onChange={(event) => setFromId(event.target.value)}
            value={fromId}
          >
            <option value="">From…</option>
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <select
            aria-label="To account"
            onChange={(event) => setToId(event.target.value)}
            value={toId}
          >
            <option value="">To…</option>
            {accounts.map((account) => (
              <option key={account.id} value={account.id}>
                {account.name}
              </option>
            ))}
          </select>
          <input
            aria-label="Transfer amount in cents"
            inputMode="numeric"
            onChange={(event) => setTransferAmount(event.target.value)}
            placeholder="Amount (cents)"
            value={transferAmount}
          />
          <button disabled={busy || accounts.length < 2} type="submit">
            Transfer
          </button>
        </form>
        {accounts.length < 2 ? (
          <p className="muted">Create two accounts to make a transfer.</p>
        ) : null}
      </section>
    </main>
  );
}
