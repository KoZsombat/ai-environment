import { NextResponse } from 'next/server';
import { BankError } from './bank.ts';

export function errorResponse(error: unknown): NextResponse {
  if (error instanceof BankError) {
    return NextResponse.json({ error: error.message }, { status: error.status });
  }
  console.error(error);
  return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
}

export async function readJsonBody(request: Request): Promise<Record<string, unknown>> {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    throw new BankError('Request body must be valid JSON', 400);
  }
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    throw new BankError('Request body must be a JSON object', 400);
  }
  return body as Record<string, unknown>;
}
