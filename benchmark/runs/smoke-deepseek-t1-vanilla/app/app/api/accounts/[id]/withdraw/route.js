import { NextResponse } from 'next/server';
import { getDb } from '@/lib/db';
import { parseAccountId, withdraw } from '@/lib/bank';
import { readJson, errorResponse } from '@/lib/api';

export const dynamic = 'force-dynamic';

export async function POST(request, { params }) {
  try {
    const { id } = await params;
    const body = await readJson(request);
    const account = withdraw(getDb(), parseAccountId(id), body.amountCents);
    return NextResponse.json({ account });
  } catch (error) {
    return errorResponse(error);
  }
}
