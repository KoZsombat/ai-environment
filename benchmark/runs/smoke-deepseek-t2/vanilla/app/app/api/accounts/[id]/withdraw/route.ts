import { NextResponse } from 'next/server';
import { store } from '@/lib/db';
import { errorResponse, parseAccountId, readJsonBody } from '@/lib/http';
import { assertRequestId } from '@/lib/store';

export const dynamic = 'force-dynamic';

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  try {
    const { id } = await context.params;
    const body = await readJsonBody(request);
    const requestId = assertRequestId(body.requestId);
    const account = store.withdraw(parseAccountId(id), body.amountCents, requestId);
    return NextResponse.json({ account });
  } catch (error) {
    return errorResponse(error);
  }
}
