import { desc, eq, sql } from "drizzle-orm";
import { db, requireDb } from "@/db";
import { liftScenarios, type LiftScenario } from "@/db/schema";

export type ScenarioInput = {
  label: string;
  massT: number;
  segments: number;
  padLoadT: number;
  plateM: number;
  depthM: number;
};

let tableReady: Promise<void> | null = null;

/** Filet de sécurité : la table existe même si `drizzle-kit push` n'a pas tourné. */
function ensureTable() {
  const database = requireDb();
  tableReady ??= database
    .execute(
      sql`create table if not exists lift_scenarios (
        id serial primary key,
        label text not null,
        mass_t real not null,
        segments integer not null,
        pad_load_t real not null,
        plate_m real not null,
        depth_m real not null,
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

export async function listScenarios(): Promise<LiftScenario[]> {
  if (!db) return [];
  await ensureTable();
  return db
    .select()
    .from(liftScenarios)
    .orderBy(desc(liftScenarios.createdAt))
    .limit(30);
}

export async function createScenario(input: ScenarioInput): Promise<LiftScenario> {
  const database = requireDb();
  await ensureTable();
  const [created] = await database.insert(liftScenarios).values(input).returning();
  return created;
}

export async function deleteScenario(id: number): Promise<boolean> {
  const database = requireDb();
  await ensureTable();
  const deleted = await database
    .delete(liftScenarios)
    .where(eq(liftScenarios.id, id))
    .returning({ id: liftScenarios.id });
  return deleted.length > 0;
}
