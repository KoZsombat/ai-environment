import {
  errorResponse,
  json,
  parseAmount,
  parsePositiveInt,
  readJsonBody,
  toErrorResponse,
} from "@/lib/api";
import { transfer } from "@/lib/bank";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(request: Request): Promise<Response> {
  try {
    const body = await readJsonBody(request);
    if (!body) {
      return errorResponse("Invalid JSON body");
    }

    const fromId = parsePositiveInt(body.fromId);
    const toId = parsePositiveInt(body.toId);
    if (fromId === null || toId === null) {
      return errorResponse("fromId and toId must be positive integer account ids");
    }

    const amountCents = parseAmount(body.amountCents);
    if (amountCents === null) {
      return errorResponse("amountCents must be a positive integer");
    }

    return json(transfer(fromId, toId, amountCents));
  } catch (error) {
    return toErrorResponse(error);
  }
}
