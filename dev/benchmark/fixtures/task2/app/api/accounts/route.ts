import { NextResponse } from 'next/server';
import { store } from '@/lib/db';
import { errorResponse, readJsonBody } from '@/lib/http';

export const dynamic = 'force-dynamic';

export async function GET() {
  return NextResponse.json({ accounts: store.listAccounts() });
}

export async function POST(request: Request) {
  try {
    const body = await readJsonBody(request);
    const account = store.createAccount(body.name);
    return NextResponse.json({ account }, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}
