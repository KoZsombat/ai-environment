import { NextResponse } from 'next/server';
import { assertPositiveCents, transfer } from '../../../lib/bank.ts';
import { getDb } from '../../../lib/db.ts';
import { errorResponse, readJsonBody } from '../../../lib/http.ts';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export async function POST(request: Request) {
  try {
    const body = await readJsonBody(request);
    if (typeof body.fromId !== 'number' || !Number.isSafeInteger(body.fromId) || body.fromId < 1) {
      return NextResponse.json({ error: 'fromId must be a valid account id' }, { status: 400 });
    }
    if (typeof body.toId !== 'number' || !Number.isSafeInteger(body.toId) || body.toId < 1) {
      return NextResponse.json({ error: 'toId must be a valid account id' }, { status: 400 });
    }
    assertPositiveCents(body.amountCents);
    const result = transfer(getDb(), body.fromId, body.toId, body.amountCents);
    return NextResponse.json(result);
  } catch (error) {
    return errorResponse(error);
  }
}
