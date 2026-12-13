import {
  errorResponse,
  json,
  parseName,
  readJsonBody,
  toErrorResponse,
} from "@/lib/api";
import { createAccount, listAccounts } from "@/lib/bank";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function GET(): Response {
  try {
    return json({ accounts: listAccounts() });
  } catch (error) {
    return toErrorResponse(error);
  }
}

export async function POST(request: Request): Promise<Response> {
  try {
    const body = await readJsonBody(request);
    if (!body) {
      return errorResponse("Invalid JSON body");
    }
    const name = parseName(body.name);
    if (name === null) {
      return errorResponse("name must be a non-empty string of at most 100 characters");
    }
    return json({ account: createAccount(name) }, 201);
  } catch (error) {
    return toErrorResponse(error);
  }
}
