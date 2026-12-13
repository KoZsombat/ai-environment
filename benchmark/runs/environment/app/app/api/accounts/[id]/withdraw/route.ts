import {
  errorResponse,
  json,
  parseAccountId,
  parseAmount,
  readJsonBody,
  toErrorResponse,
} from "@/lib/api";
import { withdraw } from "@/lib/bank";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(
  request: Request,
  { params }: { params: Promise<{ id: string }> },
): Promise<Response> {
  try {
    const accountId = parseAccountId((await params).id);
    if (accountId === null) {
      return errorResponse("Invalid account id");
    }
    const body = await readJsonBody(request);
    if (!body) {
      return errorResponse("Invalid JSON body");
    }
    const amountCents = parseAmount(body.amountCents);
    if (amountCents === null) {
      return errorResponse("amountCents must be a positive integer");
    }
    return json({ account: withdraw(accountId, amountCents) });
  } catch (error) {
    return toErrorResponse(error);
  }
}
