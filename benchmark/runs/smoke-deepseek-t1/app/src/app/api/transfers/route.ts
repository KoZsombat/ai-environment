import { NextResponse } from 'next/server';
import { handleError, readJsonObject } from '@/lib/api';
import { getBank } from '@/lib/server-bank';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

export async function POST(request: Request): Promise<NextResponse> {
  try {
    const body = await readJsonObject(request);
    const result = getBank().transfer(
      body.fromId,
      body.toId,
      body.amountCents,
    );
    return NextResponse.json(result);
  } catch (error) {
    return handleError(error);
  }
}
