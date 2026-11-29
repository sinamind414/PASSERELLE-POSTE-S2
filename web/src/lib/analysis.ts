import { asc, desc, eq, sql } from "drizzle-orm";
import { db, requireDb } from "@/db";
import {
  conditions,
  costs,
  craneZones,
  networkConflicts,
  options,
  profilePoints,
  repoAssets,
  reserveEvents,
  reserves,
  risks,
  supports,
  type Condition,
  type CostRow,
  type CraneZone,
  type NetworkConflict,
  type OptionRow,
  type ProfilePoint,
  type RepoAsset,
  type Reserve,
  type ReserveEvent,
  type Risk,
  type Support,
} from "@/db/schema";
import {
  CONDITIONS,
  COSTS,
  OPTIONS,
  PROFILE_POINTS,
  REPO_ASSETS,
  RESERVES,
  RISKS,
  SUPPORTS,
} from "@/lib/analysis-data";
import { LIFT_ZONES } from "@/lib/levage-data";

/** Zones de grutage : une seule source (levage-data), reprise pour la base. */
const CRANE_ZONES = LIFT_ZONES.map((zone) => ({
  code: zone.code,
  label: zone.label,
  coords: zone.coords,
  porteeM: zone.porteeM,
  constraints: [
    ...zone.pads.map((pad) => `${pad.network} (${pad.distance})`),
    zone.extra,
  ].join(" · "),
  verdict: zone.status,
}));

const globalForSeed = globalThis as typeof globalThis & {
  __passerelleSeeded?: boolean;
  __passerelleSeedPromise?: Promise<void>;
};

async function seedIfEmpty() {
  if (!db) return;

  const [row] = await db
    .select({ count: sql<number>`count(*)::int` })
    .from(supports);

  if ((row?.count ?? 0) > 0) {
    globalForSeed.__passerelleSeeded = true;
    return;
  }

  await db.transaction(async (tx) => {
    await tx
      .insert(supports)
      .values(
        SUPPORTS.map((support, index) => ({
          code: support.code,
          sortOrder: index,
          branch: support.branch,
          zone: support.zone,
          abscisse: support.abscisse,
          terrain: support.terrain,
          slope: support.slope,
          status: support.status,
          verdict: support.verdict,
          note: support.note,
          minDistanceCm: support.minDistanceCm,
        })),
      )
      .onConflictDoNothing();

    const conflictRows = SUPPORTS.flatMap((support) =>
      support.conflicts.map((conflict, index) => ({
        supportCode: support.code,
        network: conflict.network,
        networkType: conflict.networkType,
        distanceM: conflict.distanceM,
        severity: conflict.severity,
        detail: conflict.detail,
        sortOrder: index,
      })),
    );
    if (conflictRows.length > 0) {
      await tx.insert(networkConflicts).values(conflictRows).onConflictDoNothing();
    }

    await tx
      .insert(reserves)
      .values(
        RESERVES.map((reserve, index) => ({
          code: reserve.code,
          sortOrder: index,
          title: reserve.title,
          axis: reserve.axis,
          responsible: reserve.responsible,
          proof: reserve.proof,
          authority: reserve.authority,
          conditionCode: reserve.conditionCode,
          status: reserve.status,
          statusNote: reserve.statusNote,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(risks)
      .values(
        RISKS.map((risk) => ({
          code: risk.code,
          axis: risk.axis,
          axisLabel: risk.axisLabel,
          description: risk.description,
          probability: risk.probability,
          gravity: risk.gravity,
          score:
            risk.probability !== null && risk.gravity !== null
              ? risk.probability * risk.gravity
              : null,
          level: risk.level,
          linkedReserve: risk.linkedReserve,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(craneZones)
      .values(
        CRANE_ZONES.map((zone, index) => ({
          code: zone.code,
          sortOrder: index,
          label: zone.label,
          coords: zone.coords,
          porteeM: zone.porteeM,
          constraints: zone.constraints,
          verdict: zone.verdict,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(conditions)
      .values(
        CONDITIONS.map((condition, index) => ({
          code: condition.code,
          sortOrder: index,
          echelon: condition.echelon,
          content: condition.content,
          responsible: condition.responsible,
          imputation: condition.imputation,
          delay: condition.delay,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(options)
      .values(
        OPTIONS.map((option, index) => ({
          code: option.code,
          sortOrder: index,
          name: option.name,
          principle: option.principle,
          advantages: option.advantages,
          residualRisks: option.residualRisks,
          priority: option.priority,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(costs)
      .values(
        COSTS.map((cost, index) => ({
          code: cost.code,
          sortOrder: index,
          label: cost.label,
          amountMin: cost.amountMin,
          amountMax: cost.amountMax,
          hypothesis: cost.hypothesis,
        })),
      )
      .onConflictDoNothing();

    await tx
      .insert(repoAssets)
      .values(
        REPO_ASSETS.map((asset, index) => ({
          code: asset.code,
          sortOrder: index,
          label: asset.label,
          detail: asset.detail,
          metric: asset.metric,
          verdict: asset.verdict,
        })),
      )
      .onConflictDoNothing();

    await tx.insert(profilePoints).values(PROFILE_POINTS).onConflictDoNothing();
  });

  globalForSeed.__passerelleSeeded = true;
}

/** Réaligne les zones G1–G6 déjà en base sur les données du dossier. */
async function syncCraneZones() {
  if (!db) return;
  for (const zone of CRANE_ZONES) {
    await db
      .update(craneZones)
      .set({
        label: zone.label,
        coords: zone.coords,
        porteeM: zone.porteeM,
        constraints: zone.constraints,
        verdict: zone.verdict,
      })
      .where(eq(craneZones.code, zone.code));
  }
}

/** Une seule exécution par processus, partagée entre les lectures simultanées. */
export function ensureSeeded() {
  if (!db) return Promise.resolve();
  globalForSeed.__passerelleSeedPromise ??= (async () => {
    try {
      await seedIfEmpty();
      await syncCraneZones();
    } catch (error) {
      console.error("[passerelle] seed failed", error);
      globalForSeed.__passerelleSeedPromise = undefined;
    }
  })();
  return globalForSeed.__passerelleSeedPromise;
}

/** Reads through the DB, falling back to the extracted dataset if the DB is unavailable. */
async function readAll<T>(
  run: () => Promise<T[]>,
  fallback: () => T[],
): Promise<T[]> {
  if (!db) return fallback();
  try {
    await ensureSeeded();
    const rows = await run();
    if (rows.length > 0) return rows;
    return fallback();
  } catch (error) {
    console.error("[passerelle] read failed, using fallback", error);
    return fallback();
  }
}

const withId = <T,>(item: T, index: number): T & { id: number } => ({
  ...item,
  id: index + 1,
});

export async function getSupports(): Promise<Support[]> {
  return readAll<Support>(
    () => requireDb().select().from(supports).orderBy(asc(supports.sortOrder)),
    () =>
      SUPPORTS.map((support, index) => ({
        ...withId(support, index),
        sortOrder: index,
      })) as Support[],
  );
}

export async function getNetworkConflicts(): Promise<NetworkConflict[]> {
  return readAll<NetworkConflict>(
    () =>
      requireDb()
        .select()
        .from(networkConflicts)
        .orderBy(asc(networkConflicts.supportCode), asc(networkConflicts.sortOrder)),
    () =>
      SUPPORTS.flatMap((support, supportIndex) =>
        support.conflicts.map((conflict, index) => ({
          ...withId(conflict, supportIndex * 10 + index),
          supportCode: support.code,
          sortOrder: index,
        })),
      ) as NetworkConflict[],
  );
}

export async function getReserves(): Promise<Reserve[]> {
  return readAll<Reserve>(
    () => requireDb().select().from(reserves).orderBy(asc(reserves.sortOrder)),
    () =>
      RESERVES.map((reserve, index) => ({
        ...withId(
          {
            ...reserve,
            updatedAt: new Date(),
          },
          index,
        ),
        sortOrder: index,
      })) as Reserve[],
  );
}

export async function getRisks(): Promise<Risk[]> {
  return readAll<Risk>(
    () => requireDb().select().from(risks).orderBy(asc(risks.id)),
    () =>
      RISKS.map((risk, index) => ({
        ...withId(
          {
            ...risk,
            score:
              risk.probability !== null && risk.gravity !== null
                ? risk.probability * risk.gravity
                : null,
          },
          index,
        ),
      })) as Risk[],
  );
}

export async function getCraneZones(): Promise<CraneZone[]> {
  return readAll<CraneZone>(
    () => requireDb().select().from(craneZones).orderBy(asc(craneZones.sortOrder)),
    () =>
      CRANE_ZONES.map((zone, index) => ({
        ...withId(zone, index),
        sortOrder: index,
      })) as CraneZone[],
  );
}

export async function getConditions(): Promise<Condition[]> {
  return readAll<Condition>(
    () => requireDb().select().from(conditions).orderBy(asc(conditions.sortOrder)),
    () =>
      CONDITIONS.map((condition, index) => ({
        ...withId(condition, index),
        sortOrder: index,
      })) as Condition[],
  );
}

export async function getOptions(): Promise<OptionRow[]> {
  return readAll<OptionRow>(
    () => requireDb().select().from(options).orderBy(asc(options.sortOrder)),
    () =>
      OPTIONS.map((option, index) => ({
        ...withId(option, index),
        sortOrder: index,
      })) as OptionRow[],
  );
}

export async function getCosts(): Promise<CostRow[]> {
  return readAll<CostRow>(
    () => requireDb().select().from(costs).orderBy(asc(costs.sortOrder)),
    () =>
      COSTS.map((cost, index) => ({
        ...withId(cost, index),
        sortOrder: index,
      })) as CostRow[],
  );
}

export async function getRepoAssets(): Promise<RepoAsset[]> {
  return readAll<RepoAsset>(
    () => requireDb().select().from(repoAssets).orderBy(asc(repoAssets.sortOrder)),
    () =>
      REPO_ASSETS.map((asset, index) => ({
        ...withId(asset, index),
        sortOrder: index,
      })) as RepoAsset[],
  );
}

export async function getProfilePoints(): Promise<ProfilePoint[]> {
  return readAll<ProfilePoint>(
    () => requireDb().select().from(profilePoints).orderBy(asc(profilePoints.seq)),
    () => PROFILE_POINTS.map((point, index) => withId(point, index)) as ProfilePoint[],
  );
}

export async function getReserveEvents(): Promise<ReserveEvent[]> {
  if (!db) return [];
  try {
    await ensureSeeded();
    return await db
      .select()
      .from(reserveEvents)
      .orderBy(desc(reserveEvents.createdAt))
      .limit(40);
  } catch (error) {
    console.error("[passerelle] reserve events read failed", error);
    return [];
  }
}

export async function updateReserve(
  code: string,
  status: string,
  note: string,
  author: string,
): Promise<Reserve | null> {
  const database = requireDb();
  await ensureSeeded();
  const [current] = await database
    .select()
    .from(reserves)
    .where(eq(reserves.code, code));
  if (!current) return null;

  const [updated] = await database
    .update(reserves)
    .set({
      status,
      statusNote: note.length > 0 ? note : current.statusNote,
      updatedAt: new Date(),
    })
    .where(eq(reserves.code, code))
    .returning();

  await database.insert(reserveEvents).values({
    reserveCode: code,
    fromStatus: current.status,
    toStatus: status,
    note: note.length > 0 ? note : "Mise à jour du statut sans commentaire.",
    author: author.length > 0 ? author : "Coordination Travaux RIZ",
  });

  return updated ?? null;
}
