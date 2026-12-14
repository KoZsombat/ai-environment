import { NextResponse } from 'next/server';
import { getDb } from '@/lib/db';
import { createAccount, listAccounts } from '@/lib/bank';
import { readJson, errorResponse } from '@/lib/api';

export const dynamic = 'force-dynamic';

export async function GET() {
  try {
    return NextResponse.json({ accounts: listAccounts(getDb()) });
  } catch (error) {
    return errorResponse(error);
  }
}

export async function POST(request) {
  try {
    const body = await readJson(request);
    const account = createAccount(getDb(), body.name);
    return NextResponse.json({ account }, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}
