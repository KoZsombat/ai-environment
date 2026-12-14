import { NextResponse } from 'next/server';
import { getDb } from '@/lib/db';
import { transfer } from '@/lib/bank';
import { readJson, errorResponse } from '@/lib/api';

export const dynamic = 'force-dynamic';

export async function POST(request) {
  try {
    const body = await readJson(request);
    const result = transfer(getDb(), body.fromId, body.toId, body.amountCents);
    return NextResponse.json(result);
  } catch (error) {
    return errorResponse(error);
  }
}
