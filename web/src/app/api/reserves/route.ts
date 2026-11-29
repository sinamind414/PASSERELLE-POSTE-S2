import { getReserveEvents, getReserves, updateReserve } from "@/lib/analysis";
import { checkWriteAuthorization } from "@/lib/auth";

export const dynamic = "force-dynamic";

const VALID_STATUS = ["ouvert", "instruction", "levee", "suspendu"];

export async function GET() {
  const [reserves, events] = await Promise.all([getReserves(), getReserveEvents()]);
  return Response.json({ count: reserves.length, reserves, events });
}

export async function PATCH(request: Request) {
  const auth = checkWriteAuthorization(request);
  if (!auth.ok) {
    return Response.json({ error: auth.message }, { status: auth.status ?? 403 });
  }

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return Response.json({ error: "Corps JSON invalide" }, { status: 400 });
  }

  const payload = body as {
    code?: unknown;
    status?: unknown;
    note?: unknown;
    author?: unknown;
  };

  const code = typeof payload.code === "string" ? payload.code.trim() : "";
  const status = typeof payload.status === "string" ? payload.status.trim() : "";
  const note = typeof payload.note === "string" ? payload.note.trim().slice(0, 500) : "";
  const author =
    typeof payload.author === "string" && payload.author.trim().length > 0
      ? payload.author.trim().slice(0, 120)
      : "Coordination Travaux RIZ";

  if (!/^R-\d{2}$/.test(code)) {
    return Response.json(
      { error: "Code de réserve invalide (format attendu R-01 … R-12)" },
      { status: 400 },
    );
  }
  if (!VALID_STATUS.includes(status)) {
    return Response.json(
      {
        error: `Statut invalide. Valeurs admises : ${VALID_STATUS.join(", ")}`,
      },
      { status: 400 },
    );
  }

  try {
    const updated = await updateReserve(code, status, note, author);
    if (!updated) {
      return Response.json(
        { error: `Réserve ${code} introuvable dans le registre` },
        { status: 404 },
      );
    }
    const events = await getReserveEvents();
    return Response.json({ reserve: updated, event: events[0] ?? null });
  } catch (error) {
    console.error("[api/reserves] update failed", error);
    return Response.json(
      {
        error:
          "Base de données indisponible : la mise à jour n'a pas été enregistrée. Les données extraites restent consultables.",
      },
      { status: 503 },
    );
  }
}
