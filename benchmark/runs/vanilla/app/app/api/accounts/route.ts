import { NextResponse } from 'next/server';
import { createAccount, listAccounts } from '../../../lib/bank.ts';
import { getDb } from '../../../lib/db.ts';
import { errorResponse, readJsonBody } from '../../../lib/http.ts';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export function GET() {
  try {
    return NextResponse.json({ accounts: listAccounts(getDb()) });
  } catch (error) {
    return errorResponse(error);
  }
}

export async function POST(request: Request) {
  try {
    const body = await readJsonBody(request);
    const account = createAccount(getDb(), body.name);
    return NextResponse.json({ account }, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}
