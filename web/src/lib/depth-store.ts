import { desc, eq, sql } from "drizzle-orm";
import { db, requireDb } from "@/db";
import { depthScenarios, type DepthScenario } from "@/db/schema";
import type { DepthSettings } from "@/lib/depth-model";

export type ScenarioInput = {
  label: string;
  settings: DepthSettings;
  okCount: number;
  blockedCount: number;
};

let tableReady: Promise<void> | null = null;

/** Filet de sécurité si `drizzle-kit push` n'a pas été joué sur cette base. */
function ensureTable() {
  const database = requireDb();
  tableReady ??= database
    .execute(
      sql`create table if not exists depth_scenarios (
        id serial primary key,
        label text not null,
        beta real not null,
        z_fond real not null,
        charge_t real not null,
        seuil_kpa real not null,
        marge real not null,
        depths text not null,
        ok_count integer not null,
        blocked_count integer not null,
        created_at timestamp with time zone not null default now()
      )`,
    )
    .then(() => undefined)
    .catch((error) => {
      tableReady = null;
      throw error;
    });
  return tableReady;
}

export async function listDepthScenarios(): Promise<DepthScenario[]> {
  if (!db) return [];
  await ensureTable();
  return db
    .select()
    .from(depthScenarios)
    .orderBy(desc(depthScenarios.createdAt))
    .limit(30);
}

export async function createDepthScenario(
  input: ScenarioInput,
): Promise<DepthScenario> {
  const database = requireDb();
  await ensureTable();
  const { settings } = input;
  const [created] = await database
    .insert(depthScenarios)
    .values({
      label: input.label,
      beta: settings.beta,
      zFond: settings.zFond,
      chargeT: settings.chargeT,
      seuilKpa: settings.seuilKpa,
      marge: settings.marge,
      depths: JSON.stringify(settings.depths),
      okCount: input.okCount,
      blockedCount: input.blockedCount,
    })
    .returning();
  return created;
}

export async function deleteDepthScenario(id: number): Promise<boolean> {
  const database = requireDb();
  await ensureTable();
  const deleted = await database
    .delete(depthScenarios)
    .where(eq(depthScenarios.id, id))
    .returning({ id: depthScenarios.id });
  return deleted.length > 0;
}
