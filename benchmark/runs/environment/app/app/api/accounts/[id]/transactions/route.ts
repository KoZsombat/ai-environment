import {
  errorResponse,
  json,
  parseAccountId,
  toErrorResponse,
} from "@/lib/api";
import { listTransactions } from "@/lib/bank";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string }> },
): Promise<Response> {
  try {
    const accountId = parseAccountId((await params).id);
    if (accountId === null) {
      return errorResponse("Invalid account id");
    }
    return json({ transactions: listTransactions(accountId) });
  } catch (error) {
    return toErrorResponse(error);
  }
}
