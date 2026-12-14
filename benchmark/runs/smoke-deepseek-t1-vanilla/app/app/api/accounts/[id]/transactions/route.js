import { NextResponse } from 'next/server';
import { getDb } from '@/lib/db';
import { listTransactions, parseAccountId } from '@/lib/bank';
import { errorResponse } from '@/lib/api';

export const dynamic = 'force-dynamic';

export async function GET(_request, { params }) {
  try {
    const { id } = await params;
    const transactions = listTransactions(getDb(), parseAccountId(id));
    return NextResponse.json({ transactions });
  } catch (error) {
    return errorResponse(error);
  }
}
