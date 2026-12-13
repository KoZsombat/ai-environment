import { createAccount, listAccounts } from "@/lib/db";
import { errorResponse, parseName, readJson } from "@/lib/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  try {
    return Response.json({ accounts: listAccounts() });
  } catch (error) {
    return errorResponse(error);
  }
}

export async function POST(req: Request) {
  try {
    const body = await readJson(req);
    const account = createAccount(parseName(body.name));
    return Response.json({ account }, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}
