import { drizzle, type NodePgDatabase } from "drizzle-orm/node-postgres";
import { Pool } from "pg";

const databaseUrl = process.env.DATABASE_URL;

const globalForDb = globalThis as typeof globalThis & {
  __passerellePgPool?: Pool;
  __passerelleDb?: NodePgDatabase;
};

export const pool: Pool | null = databaseUrl
  ? (globalForDb.__passerellePgPool ??
      new Pool({
        connectionString: databaseUrl,
      }))
  : null;

if (pool && process.env.NODE_ENV !== "production") {
  globalForDb.__passerellePgPool = pool;
}

export const db: NodePgDatabase | null = pool
  ? (globalForDb.__passerelleDb ?? drizzle(pool))
  : null;

if (db && process.env.NODE_ENV !== "production") {
  globalForDb.__passerelleDb = db;
}

export function requireDb(): NodePgDatabase {
  if (!db) {
    throw new Error("DATABASE_URL n'est pas configurée");
  }
  return db;
}
