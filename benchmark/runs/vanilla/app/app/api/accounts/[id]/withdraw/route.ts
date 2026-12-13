import { NextResponse } from 'next/server';
import { assertPositiveCents, parseAccountId, withdraw } from '../../../../../lib/bank.ts';
import { getDb } from '../../../../../lib/db.ts';
import { errorResponse, readJsonBody } from '../../../../../lib/http.ts';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export async function POST(
  request: Request,
  context: { params: Promise<{ id: string }> },
) {
  try {
    const { id } = await context.params;
    const accountId = parseAccountId(id);
    const body = await readJsonBody(request);
    assertPositiveCents(body.amountCents);
    const account = withdraw(getDb(), accountId, body.amountCents);
    return NextResponse.json({ account });
  } catch (error) {
    return errorResponse(error);
  }
}
