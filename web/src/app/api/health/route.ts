import { db } from "@/db";
import { sql } from "drizzle-orm";

export const dynamic = "force-dynamic";

export async function GET() {
  if (!db) {
    return Response.json({ ok: true, mode: "static-fallback", database: false });
  }
  try {
    await db.execute(sql`select 1`);
    return Response.json({ ok: true, mode: "postgresql", database: true });
  } catch {
    return Response.json(
      { ok: false, mode: "static-fallback", database: false },
      { status: 503 },
    );
  }
}
