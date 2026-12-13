import { withdraw } from "@/lib/db";
import { errorResponse, parseAmount, parsePathId, readJson } from "@/lib/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function POST(req: Request, ctx: { params: Promise<{ id: string }> }) {
  try {
    const { id } = await ctx.params;
    const body = await readJson(req);
    const account = withdraw(parsePathId(id), parseAmount(body.amountCents));
    return Response.json({ account });
  } catch (error) {
    return errorResponse(error);
  }
}
