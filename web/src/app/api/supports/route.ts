import { getNetworkConflicts, getSupports } from "@/lib/analysis";

export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  const url = new URL(request.url);
  const branch = url.searchParams.get("branch");
  const status = url.searchParams.get("status");
  const network = url.searchParams.get("network");

  const [supports, conflicts] = await Promise.all([
    getSupports(),
    getNetworkConflicts(),
  ]);

  const conflictsBySupport = new Map<string, typeof conflicts>();
  for (const conflict of conflicts) {
    const list = conflictsBySupport.get(conflict.supportCode) ?? [];
    list.push(conflict);
    conflictsBySupport.set(conflict.supportCode, list);
  }

  const filtered = supports.filter((support) => {
    if (branch && support.branch !== branch) return false;
    if (status && support.status !== status) return false;
    const list = conflictsBySupport.get(support.code) ?? [];
    if (network && !list.some((conflict) => conflict.networkType === network)) {
      return false;
    }
    return true;
  });

  return Response.json({
    count: filtered.length,
    total: supports.length,
    conflicts: conflicts.length,
    supports: filtered.map((support) => ({
      ...support,
      conflicts: conflictsBySupport.get(support.code) ?? [],
    })),
  });
}
