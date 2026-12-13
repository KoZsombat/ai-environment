import { json } from "@/lib/api";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function GET(): Response {
  return json({ ok: true });
}
