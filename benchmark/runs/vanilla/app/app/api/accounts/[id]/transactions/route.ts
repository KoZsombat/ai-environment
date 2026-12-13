import { NextResponse } from 'next/server';
import { listTransactions, parseAccountId } from '../../../../../lib/bank.ts';
import { getDb } from '../../../../../lib/db.ts';
import { errorResponse } from '../../../../../lib/http.ts';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export async function GET(
  _request: Request,
  context: { params: Promise<{ id: string }> },
) {
  try {
    const { id } = await context.params;
    const accountId = parseAccountId(id);
    return NextResponse.json({ transactions: listTransactions(getDb(), accountId) });
  } catch (error) {
    return errorResponse(error);
  }
}
