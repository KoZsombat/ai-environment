import { NextResponse } from 'next/server';
import { handleError, parsePathId, readJsonObject } from '@/lib/api';
import { getBank } from '@/lib/server-bank';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

type Context = { params: Promise<{ id: string }> };

export async function POST(
  request: Request,
  context: Context,
): Promise<NextResponse> {
  try {
    const { id } = await context.params;
    const body = await readJsonObject(request);
    const account = getBank().withdraw(parsePathId(id), body.amountCents);
    return NextResponse.json({ account });
  } catch (error) {
    return handleError(error);
  }
}
