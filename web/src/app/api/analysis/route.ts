import {
  getConditions,
  getCosts,
  getCraneZones,
  getNetworkConflicts,
  getOptions,
  getProfilePoints,
  getRepoAssets,
  getReserves,
  getRisks,
  getSupports,
} from "@/lib/analysis";
import { PROJECT } from "@/lib/analysis-data";

export const dynamic = "force-dynamic";

export async function GET() {
  const [
    supports,
    conflicts,
    reserves,
    risks,
    craneZones,
    conditions,
    options,
    costs,
    repoAssets,
    profilePoints,
  ] = await Promise.all([
    getSupports(),
    getNetworkConflicts(),
    getReserves(),
    getRisks(),
    getCraneZones(),
    getConditions(),
    getOptions(),
    getCosts(),
    getRepoAssets(),
    getProfilePoints(),
  ]);

  const collisions = conflicts.filter((c) => c.distanceM < 1.25).length;
  const openReserves = reserves.filter((r) => r.status !== "levee").length;
  const criticalRisks = risks.filter((r) => r.level === "Critique").length;

  return Response.json({
    project: PROJECT,
    stats: {
      supports: supports.length,
      networkConflicts: conflicts.length,
      collisionsUnder125m: collisions,
      reserves: reserves.length,
      openReserves,
      risks: risks.length,
      criticalRisks,
      craneZones: craneZones.length,
      conditions: conditions.length,
      options: options.length,
      profilePoints: profilePoints.length,
    },
    supports,
    networkConflicts: conflicts,
    reserves,
    risks,
    craneZones,
    conditions,
    options,
    costs,
    repoAssets,
  });
}
