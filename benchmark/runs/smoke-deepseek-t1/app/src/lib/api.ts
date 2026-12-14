import { NextResponse } from 'next/server';
import { BankError } from './bank';

export async function readJsonObject(
  request: Request,
): Promise<Record<string, unknown>> {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    throw new BankError('request body must be valid JSON');
  }
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    throw new BankError('request body must be a JSON object');
  }
  return body as Record<string, unknown>;
}

export function parsePathId(value: string): number {
  if (!/^[1-9]\d*$/.test(value)) {
    throw new BankError('account not found', 404);
  }
  const id = Number(value);
  if (!Number.isSafeInteger(id)) {
    throw new BankError('account not found', 404);
  }
  return id;
}

export function handleError(error: unknown): NextResponse {
  if (error instanceof BankError) {
    return NextResponse.json(
      { error: error.message },
      { status: error.status },
    );
  }
  console.error(error);
  return NextResponse.json(
    { error: 'internal server error' },
    { status: 500 },
  );
}
