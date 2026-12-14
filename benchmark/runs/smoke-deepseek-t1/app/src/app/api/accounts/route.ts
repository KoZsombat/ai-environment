import { NextResponse } from 'next/server';
import { handleError, readJsonObject } from '@/lib/api';
import { getBank } from '@/lib/server-bank';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export function GET(): NextResponse {
  try {
    return NextResponse.json({ accounts: getBank().listAccounts() });
  } catch (error) {
    return handleError(error);
  }
}

export async function POST(request: Request): Promise<NextResponse> {
  try {
    const body = await readJsonObject(request);
    const account = getBank().createAccount(body.name);
    return NextResponse.json({ account }, { status: 201 });
  } catch (error) {
    return handleError(error);
  }
}
