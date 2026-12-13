export type Account = {
  id: number;
  name: string;
  balanceCents: number;
};

export type TransactionType =
  | "deposit"
  | "withdraw"
  | "transfer_in"
  | "transfer_out";

export type Transaction = {
  id: number;
  type: TransactionType;
  amountCents: number;
  createdAt: string;
};

export class BankError extends Error {
  status: number;

  constructor(message: string, status = 400) {
    super(message);
    this.name = "BankError";
    this.status = status;
  }
}

export function json(body: unknown, status = 200): Response {
  return Response.json(body, { status });
}

export function errorResponse(message: string, status = 400): Response {
  return json({ error: message }, status);
}

export function toErrorResponse(error: unknown): Response {
  if (error instanceof BankError) {
    return errorResponse(error.message, error.status);
  }
  console.error(error);
  return errorResponse("Internal server error", 500);
}

export async function readJsonBody(
  request: Request,
): Promise<Record<string, unknown> | null> {
  try {
    const body: unknown = await request.json();
    if (body === null || typeof body !== "object" || Array.isArray(body)) {
      return null;
    }
    return body as Record<string, unknown>;
  } catch {
    return null;
  }
}

export function parseAmount(value: unknown): number | null {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0) {
    return null;
  }
  return value;
}

export function parsePositiveInt(value: unknown): number | null {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0) {
    return null;
  }
  return value;
}

export function parseAccountId(value: string): number | null {
  if (!/^[1-9]\d*$/.test(value)) {
    return null;
  }
  return parsePositiveInt(Number(value));
}

export function parseName(value: unknown): string | null {
  if (typeof value !== "string") {
    return null;
  }
  const name = value.trim();
  if (name.length === 0 || name.length > 100) {
    return null;
  }
  return name;
}

type AccountRow = {
  id: number;
  name: string;
  balance_cents: number;
};

type TransactionRow = {
  id: number;
  type: TransactionType;
  amount_cents: number;
  created_at: string;
};

export function toAccount(row: AccountRow): Account {
  return {
    id: row.id,
    name: row.name,
    balanceCents: row.balance_cents,
  };
}

export function toTransaction(row: TransactionRow): Transaction {
  return {
    id: row.id,
    type: row.type,
    amountCents: row.amount_cents,
    createdAt: row.created_at,
  };
}
