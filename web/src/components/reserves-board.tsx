"use client";

import { useState } from "react";
import type { Reserve, ReserveEvent } from "@/db/schema";
import { Panel } from "@/components/ui";

const STATUS_OPTIONS = [
  { key: "ouvert", label: "Ouverte", cls: "border-red-500/50 bg-red-500/15 text-red-300" },
  { key: "instruction", label: "En instruction", cls: "border-amber-500/50 bg-amber-500/15 text-amber-300" },
  { key: "levee", label: "Levée", cls: "border-emerald-500/50 bg-emerald-500/15 text-emerald-300" },
  { key: "suspendu", label: "Suspendue", cls: "border-slate-600/60 bg-slate-700/30 text-slate-300" },
];

export default function ReservesBoard({
  initialReserves,
  initialEvents,
}: {
  initialReserves: Reserve[];
  initialEvents: ReserveEvent[];
}) {
  const [reserves, setReserves] = useState(initialReserves);
  const [events, setEvents] = useState(initialEvents);
  const [openCode, setOpenCode] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const [author, setAuthor] = useState("Coordination Travaux RIZ");
  const [adminToken, setAdminToken] = useState("");
  const [pending, setPending] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [flash, setFlash] = useState<string | null>(null);

  const statusFor = (key: string) =>
    STATUS_OPTIONS.find((option) => option.key === key) ?? STATUS_OPTIONS[0];

  async function applyStatus(code: string, status: string) {
    setPending(code);
    setError(null);
    setFlash(null);
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (adminToken.trim().length > 0) {
        headers["x-admin-token"] = adminToken.trim();
      }
      const response = await fetch("/api/reserves", {
        method: "PATCH",
        headers,
        body: JSON.stringify({ code, status, note, author }),
      });
      if (!response.ok) {
        const payload = (await response.json().catch(() => ({}))) as {
          error?: string;
        };
        throw new Error(payload.error ?? "Mise à jour refusée");
      }
      const payload = (await response.json()) as {
        reserve: Reserve;
        event: ReserveEvent;
      };
      setReserves((current) =>
        current.map((item) =>
          item.code === payload.reserve.code ? payload.reserve : item,
        ),
      );
      setEvents((current) => [payload.event, ...current].slice(0, 40));
      setNote("");
      setFlash(`${code} → ${statusFor(status).label} enregistré.`);
    } catch (updateError) {
      setError(
        updateError instanceof Error
          ? updateError.message
          : "Erreur inconnue lors de la mise à jour",
      );
    } finally {
      setPending(null);
    }
  }

  const openCount = reserves.filter((r) => r.status === "ouvert").length;
  const instructionCount = reserves.filter((r) => r.status === "instruction").length;
  const liftedCount = reserves.filter((r) => r.status === "levee").length;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: "Ouvertes", value: openCount, cls: "text-red-400" },
          { label: "En instruction", value: instructionCount, cls: "text-amber-400" },
          { label: "Levées", value: liftedCount, cls: "text-emerald-400" },
          { label: "Total registre", value: reserves.length, cls: "text-slate-100" },
        ].map((item) => (
          <div key={item.label} className="panel px-4 py-3">
            <p className="mono text-[10px] uppercase tracking-[0.18em] text-slate-500">
              {item.label}
            </p>
            <p className={`mt-1 text-2xl font-semibold ${item.cls}`}>{item.value}</p>
          </div>
        ))}
      </div>

      {flash && (
        <p className="rounded border border-emerald-700/60 bg-emerald-500/10 px-3 py-2 text-[12px] text-emerald-300">
          {flash}
        </p>
      )}
      {error && (
        <p className="rounded border border-red-700/60 bg-red-500/10 px-3 py-2 text-[12px] text-red-300">
          {error}
        </p>
      )}

      <Panel
        title="Registre officiel unifié des réserves (R-01 → R-12)"
        subtitle="Toute modification de statut est enregistrée en base et tracée dans le journal (source : Avis technique V5.1 §7.3)"
      >
        <div className="space-y-2">
          {reserves.map((reserve) => {
            const active = statusFor(reserve.status);
            const isOpen = openCode === reserve.code;
            return (
              <div
                key={reserve.code}
                className="rounded border border-slate-800 bg-slate-900/40 p-3"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="mono text-[12px] font-semibold text-amber-300">
                        {reserve.code}
                      </span>
                      <span
                        className={`mono rounded border px-2 py-0.5 text-[10px] tracking-wider ${active.cls}`}
                      >
                        {active.label}
                      </span>
                      <span className="mono rounded border border-slate-700 px-2 py-0.5 text-[10px] text-slate-400">
                        {reserve.conditionCode}
                      </span>
                    </div>
                    <p className="mt-1 text-[13px] leading-snug text-slate-100">
                      {reserve.title}
                    </p>
                    <p className="mt-1 text-[11px] text-slate-400">
                      {reserve.axis} · responsable {reserve.responsible}
                    </p>
                    {reserve.statusNote && (
                      <p className="mt-1 text-[11px] italic text-slate-500">
                        {reserve.statusNote}
                      </p>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setOpenCode(isOpen ? null : reserve.code);
                      setNote("");
                    }}
                    className="mono shrink-0 rounded border border-slate-700 px-2 py-0.5 text-[10px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
                  >
                    {isOpen ? "fermer" : "instruire"}
                  </button>
                </div>

                {isOpen && (
                  <div className="mt-3 space-y-3 border-t border-slate-800 pt-3">
                    <div className="grid gap-2 sm:grid-cols-2">
                      <div className="border-l border-slate-700/60 pl-3">
                        <p className="mono text-[10px] uppercase tracking-[0.16em] text-slate-500">
                          Preuve attendue
                        </p>
                        <p className="mt-0.5 text-[11px] text-slate-300">
                          {reserve.proof}
                        </p>
                      </div>
                      <div className="border-l border-slate-700/60 pl-3">
                        <p className="mono text-[10px] uppercase tracking-[0.16em] text-slate-500">
                          Autorité de levée
                        </p>
                        <p className="mt-0.5 text-[11px] text-slate-300">
                          {reserve.authority}
                        </p>
                      </div>
                    </div>
                    <div className="grid gap-2 sm:grid-cols-3">
                      <label className="block">
                        <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
                          Commentaire de suivi
                        </span>
                        <textarea
                          value={note}
                          onChange={(event) => setNote(event.target.value)}
                          rows={2}
                          placeholder="Observation, pièce reçue, visa…"
                          className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 placeholder:text-slate-600 outline-none focus:border-amber-500/60"
                        />
                      </label>
                      <label className="block">
                        <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
                          Émetteur
                        </span>
                        <input
                          value={author}
                          onChange={(event) => setAuthor(event.target.value)}
                          className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 outline-none focus:border-amber-500/60"
                        />
                      </label>
                      <label className="block">
                        <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
                          Jeton d&apos;édition (prod)
                        </span>
                        <input
                          type="password"
                          value={adminToken}
                          onChange={(event) => setAdminToken(event.target.value)}
                          placeholder="Optionnel en dev"
                          className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 placeholder:text-slate-600 outline-none focus:border-amber-500/60"
                        />
                      </label>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {STATUS_OPTIONS.map((option) => (
                        <button
                          key={option.key}
                          type="button"
                          disabled={pending === reserve.code}
                          onClick={() => applyStatus(reserve.code, option.key)}
                          className={`mono rounded border px-2.5 py-1 text-[11px] transition disabled:opacity-40 ${
                            option.key === reserve.status
                              ? option.cls
                              : "border-slate-700 text-slate-300 hover:border-amber-500/60 hover:text-amber-200"
                          }`}
                        >
                          {option.label}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </Panel>

      <Panel
        title="Journal des mises à jour"
        tag="AUDIT BDD"
        tone="slate"
        subtitle="Traçabilité des changements de statut enregistrés en base PostgreSQL"
      >
        {events.length === 0 ? (
          <p className="text-[12px] text-slate-500">
            Aucun mouvement enregistré : le registre est au stade initial de l&apos;avis
            technique V5.1 (12 réserves ouvertes / en instruction).
          </p>
        ) : (
          <ul className="space-y-2">
            {events.map((event) => (
              <li
                key={event.id}
                className="flex flex-wrap items-baseline gap-2 border-b border-slate-800/60 pb-2 text-[11px] last:border-0 last:pb-0"
              >
                <span className="mono text-amber-300">{event.reserveCode}</span>
                <span className="mono text-slate-500" suppressHydrationWarning>
                  {new Date(event.createdAt).toLocaleString("fr-FR")}
                </span>
                <span className="mono text-slate-400">
                  {event.fromStatus} → {event.toStatus}
                </span>
                <span className="text-slate-300">{event.note}</span>
                <span className="mono text-slate-600">({event.author})</span>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
