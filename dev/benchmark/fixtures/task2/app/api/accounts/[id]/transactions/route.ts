import { NextResponse } from 'next/server';
import { store } from '@/lib/db';
import { errorResponse, parseAccountId } from '@/lib/http';

export const dynamic = 'force-dynamic';

export async function GET(_request: Request, context: { params: Promise<{ id: string }> }) {
  try {
    const { id } = await context.params;
    return NextResponse.json({ transactions: store.listTransactions(parseAccountId(id)) });
  } catch (error) {
    return errorResponse(error);
  }
}
