import { checkWriteAuthorization } from "@/lib/auth";
import { SCENARIO_LIMITS } from "@/lib/levage-data";
import { createScenario, deleteScenario, listScenarios } from "@/lib/levage-store";

export const dynamic = "force-dynamic";

const DB_ERROR =
  "Base de données indisponible : le scénario n'a pas été enregistré. Le calculateur reste utilisable.";

function inRange(value: unknown, min: number, max: number): value is number {
  return typeof value === "number" && Number.isFinite(value) && value >= min && value <= max;
}

export async function GET() {
  try {
    const scenarios = await listScenarios();
    return Response.json({ scenarios });
  } catch (error) {
    console.error("[api/levage] list failed", error);
    return Response.json({ scenarios: [], error: DB_ERROR }, { status: 503 });
  }
}

export async function POST(request: Request) {
  const auth = checkWriteAuthorization(request);
  if (!auth.ok) {
    return Response.json({ error: auth.message }, { status: auth.status ?? 403 });
  }

  let body: Record<string, unknown>;
  try {
    body = (await request.json()) as Record<string, unknown>;
  } catch {
    return Response.json({ error: "Corps JSON invalide." }, { status: 400 });
  }

  const label = typeof body.label === "string" ? body.label.trim().slice(0, 80) : "";
  const { massT, segments, padLoadT, plateM, depthM } = body;
  const limits = SCENARIO_LIMITS;

  if (label.length === 0) {
    return Response.json({ error: "Donnez un nom au scénario." }, { status: 400 });
  }
  if (
    !inRange(massT, limits.massT.min, limits.massT.max) ||
    !inRange(segments, limits.segments.min, limits.segments.max) ||
    !Number.isInteger(segments) ||
    !inRange(padLoadT, limits.padLoadT.min, limits.padLoadT.max) ||
    !inRange(plateM, 0.5, 10) ||
    !inRange(depthM, limits.depthM.min, limits.depthM.max)
  ) {
    return Response.json(
      { error: "Valeurs hors des plages du calculateur." },
      { status: 400 },
    );
  }

  try {
    const scenario = await createScenario({
      label,
      massT,
      segments,
      padLoadT,
      plateM,
      depthM,
    });
    return Response.json({ scenario }, { status: 201 });
  } catch (error) {
    console.error("[api/levage] create failed", error);
    return Response.json({ error: DB_ERROR }, { status: 503 });
  }
}

export async function DELETE(request: Request) {
  const auth = checkWriteAuthorization(request);
  if (!auth.ok) {
    return Response.json({ error: auth.message }, { status: auth.status ?? 403 });
  }

  const id = Number(new URL(request.url).searchParams.get("id"));
  if (!Number.isInteger(id) || id <= 0) {
    return Response.json({ error: "Identifiant invalide." }, { status: 400 });
  }
  try {
    const removed = await deleteScenario(id);
    if (!removed) {
      return Response.json({ error: "Scénario introuvable." }, { status: 404 });
    }
    return Response.json({ ok: true });
  } catch (error) {
    console.error("[api/levage] delete failed", error);
    return Response.json(
      { error: "Base de données indisponible : le scénario n'a pas été supprimé." },
      { status: 503 },
    );
  }
}
