import { NextResponse } from 'next/server';
import { store } from '@/lib/db';
import { errorResponse, readJsonBody } from '@/lib/http';
import { StoreError } from '@/lib/store';

export const dynamic = 'force-dynamic';

function parseId(value: unknown, field: string): number {
  if (typeof value !== 'number' || !Number.isSafeInteger(value) || value <= 0) {
    throw new StoreError(400, `${field} must be a positive integer account id`);
  }
  return value;
}

export async function POST(request: Request) {
  try {
    const body = await readJsonBody(request);
    const fromId = parseId(body.fromId, 'fromId');
    const toId = parseId(body.toId, 'toId');
    const result = store.transfer(fromId, toId, body.amountCents);
    return NextResponse.json(result);
  } catch (error) {
    return errorResponse(error);
  }
}
