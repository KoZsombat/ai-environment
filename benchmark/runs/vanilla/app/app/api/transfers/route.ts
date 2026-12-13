import { transfer } from "@/lib/db";
import { errorResponse, parseAmount, parseId, readJson } from "@/lib/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: Request) {
  try {
    const body = await readJson(req);
    const fromId = parseId(body.fromId);
    const toId = parseId(body.toId);
    const amountCents = parseAmount(body.amountCents);
    return Response.json(transfer(fromId, toId, amountCents));
  } catch (error) {
    return errorResponse(error);
  }
}
