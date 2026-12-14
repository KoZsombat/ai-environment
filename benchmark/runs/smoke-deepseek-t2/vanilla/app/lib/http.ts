import { NextResponse } from 'next/server';
import { StoreError } from './store';

export async function readJsonBody(request: Request): Promise<Record<string, unknown>> {
  let body: unknown;
  try {
    body = await request.json();
  } catch {
    throw new StoreError(400, 'Invalid JSON body');
  }
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    throw new StoreError(400, 'JSON body must be an object');
  }
  return body as Record<string, unknown>;
}

export function parseAccountId(raw: string): number {
  if (!/^\d+$/.test(raw)) {
    throw new StoreError(404, 'Account not found');
  }
  const id = Number(raw);
  if (!Number.isSafeInteger(id) || id <= 0) {
    throw new StoreError(404, 'Account not found');
  }
  return id;
}

export function errorResponse(error: unknown): NextResponse {
  if (error instanceof StoreError) {
    const body: { error: string; code?: string } = { error: error.message };
    if (error.code) {
      body.code = error.code;
    }
    return NextResponse.json(body, { status: error.status });
  }
  console.error(error);
  return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
}
