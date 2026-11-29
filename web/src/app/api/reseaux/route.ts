import { checkWriteAuthorization } from "@/lib/auth";
import {
  FAMILIES,
  LIMITS,
  checkAllSupports,
  summarize,
  type DepthSettings,
  type Family,
} from "@/lib/depth-model";
import {
  createDepthScenario,
  deleteDepthScenario,
  listDepthScenarios,
} from "@/lib/depth-store";

export const dynamic = "force-dynamic";

const DB_ERROR =
  "Base de données indisponible : le scénario n'a pas été enregistré. Le simulateur reste utilisable.";

const num = (value: unknown, fallback: number) =>
  typeof value === "number" && Number.isFinite(value) ? value : fallback;

const within = (value: number, min: number, max: number) =>
  value >= min - 1e-6 && value <= max + 1e-6;

export async function GET() {
  try {
    const scenarios = await listDepthScenarios();
    return Response.json({ scenarios });
  } catch (error) {
    console.error("[api/reseaux] list failed", error);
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
  if (label.length === 0) {
    return Response.json({ error: "Donnez un nom au scénario." }, { status: 400 });
  }

  const raw = (body.settings ?? {}) as Record<string, unknown>;
  const rawDepths = (raw.depths ?? {}) as Record<string, unknown>;
  const beta = num(raw.beta, 3);
  const zFond = num(raw.zFond, 2);
  const chargeT = num(raw.chargeT, 150);
  const seuilKpa = num(raw.seuilKpa, 50);
  const marge = num(raw.marge, 0.5);

  if (
    !within(beta, LIMITS.beta.min, LIMITS.beta.max) ||
    !within(zFond, LIMITS.zFond.min, LIMITS.zFond.max) ||
    !within(chargeT, LIMITS.chargeT.min, LIMITS.chargeT.max) ||
    !within(seuilKpa, LIMITS.seuilKpa.min, LIMITS.seuilKpa.max) ||
    !within(marge, LIMITS.marge.min, LIMITS.marge.max)
  ) {
    return Response.json(
      { error: "Valeurs hors des plages du simulateur." },
      { status: 400 },
    );
  }

  const depths = {} as Record<Family, number>;
  for (const family of Object.keys(FAMILIES) as Family[]) {
    const info = FAMILIES[family];
    if (info.nature === "surface") {
      depths[family] = 0;
      continue;
    }
    const value = num(rawDepths[family], info.defaultDepth);
    if (!within(value, 0.2, 6)) {
      return Response.json(
        { error: "Profondeur de réseau hors plage (0,2 à 6 m)." },
        { status: 400 },
      );
    }
    depths[family] = value;
  }

  const settings: DepthSettings = { beta, zFond, chargeT, seuilKpa, marge, depths };
  // Recalcul systématique côté serveur pour garantir l'intégrité des compteurs
  const computed = summarize(checkAllSupports(settings));

  try {
    const scenario = await createDepthScenario({
      label,
      settings,
      okCount: computed.ok,
      blockedCount: computed.bloque,
    });
    return Response.json({ scenario }, { status: 201 });
  } catch (error) {
    console.error("[api/reseaux] create failed", error);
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
    const removed = await deleteDepthScenario(id);
    if (!removed) {
      return Response.json({ error: "Scénario introuvable." }, { status: 404 });
    }
    return Response.json({ ok: true });
  } catch (error) {
    console.error("[api/reseaux] delete failed", error);
    return Response.json(
      { error: "Base de données indisponible : le scénario n'a pas été supprimé." },
      { status: 503 },
    );
  }
}
