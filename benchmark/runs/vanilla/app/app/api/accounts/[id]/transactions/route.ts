import { listTransactions } from "@/lib/db";
import { errorResponse, parsePathId } from "@/lib/http";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(_req: Request, ctx: { params: Promise<{ id: string }> }) {
  try {
    const { id } = await ctx.params;
    return Response.json({ transactions: listTransactions(parsePathId(id)) });
  } catch (error) {
    return errorResponse(error);
  }
}
