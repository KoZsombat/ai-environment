import { NextResponse } from 'next/server';
import { handleError, parsePathId } from '@/lib/api';
import { getBank } from '@/lib/server-bank';

export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

type Context = { params: Promise<{ id: string }> };

export async function GET(
  _request: Request,
  context: Context,
): Promise<NextResponse> {
  try {
    const { id } = await context.params;
    const transactions = getBank().listTransactions(parsePathId(id));
    return NextResponse.json({ transactions });
  } catch (error) {
    return handleError(error);
  }
}
