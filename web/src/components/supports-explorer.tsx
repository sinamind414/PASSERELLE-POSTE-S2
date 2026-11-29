"use client";

import { useMemo, useState } from "react";
import type { NetworkConflict, Support } from "@/db/schema";
import {
  Field,
  NetworkBadge,
  Panel,
  SupportStatusPill,
} from "@/components/ui";

type Props = {
  supports: Support[];
  conflicts: NetworkConflict[];
};

const BRANCHES = ["Toutes les coupes", "Coupe A–A — Traversée principale", "Coupe B–B — Rampe en U"];
const STATUSES = [
  { key: "all", label: "Tous les verdicts" },
  { key: "impossible", label: "Impossible" },
  { key: "bloque", label: "Bloqué 42\"" },
  { key: "tres-contraint", label: "Très contraint" },
  { key: "a-justifier", label: "À justifier" },
  { key: "libre", label: "Zone libre*" },
];
const NETWORKS = [
  { key: "all", label: "Tous les réseaux" },
  { key: "hydrocarbures", label: "42\" Brut" },
  { key: "gaz", label: "Gaz RGG3" },
  { key: "electrique", label: "HTA 30 kV / BT" },
  { key: "eau", label: "Eau industrielle" },
  { key: "fibre", label: "Fibre optique" },
  { key: "ferroviaire", label: "Voie ferrée" },
];

export default function SupportsExplorer({ supports, conflicts }: Props) {
  const [branch, setBranch] = useState(BRANCHES[0]);
  const [status, setStatus] = useState("all");
  const [network, setNetwork] = useState("all");
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState<string | null>(null);

  const conflictsBySupport = useMemo(() => {
    const map = new Map<string, NetworkConflict[]>();
    for (const conflict of conflicts) {
      const list = map.get(conflict.supportCode) ?? [];
      list.push(conflict);
      map.set(conflict.supportCode, list);
    }
    return map;
  }, [conflicts]);

  const filtered = useMemo(() => {
    return supports.filter((support) => {
      if (branch !== BRANCHES[0] && support.branch !== branch) return false;
      if (status !== "all" && support.status !== status) return false;
      const supportConflicts = conflictsBySupport.get(support.code) ?? [];
      if (
        network !== "all" &&
        !supportConflicts.some((c) => c.networkType === network)
      )
        return false;
      if (query.trim().length > 0) {
        const haystack = [
          support.code,
          support.zone,
          support.verdict,
          support.note,
          support.abscisse,
          ...supportConflicts.map((c) => c.network),
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(query.trim().toLowerCase())) return false;
      }
      return true;
    });
  }, [supports, branch, status, network, query, conflictsBySupport]);

  const selectedSupport = supports.find((s) => s.code === selected) ?? null;

  return (
    <div className="space-y-4">
      <Panel
        title="Filtres"
        subtitle={`${filtered.length} / ${supports.length} appuis affichés`}
      >
        <div className="grid gap-3 md:grid-cols-4">
          <label className="block">
            <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
              Coupe
            </span>
            <select
              value={branch}
              onChange={(event) => setBranch(event.target.value)}
              className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 outline-none focus:border-amber-500/60"
            >
              {BRANCHES.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
              Verdict
            </span>
            <select
              value={status}
              onChange={(event) => setStatus(event.target.value)}
              className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 outline-none focus:border-amber-500/60"
            >
              {STATUSES.map((item) => (
                <option key={item.key} value={item.key}>
                  {item.label}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
              Réseau en conflit
            </span>
            <select
              value={network}
              onChange={(event) => setNetwork(event.target.value)}
              className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 outline-none focus:border-amber-500/60"
            >
              {NETWORKS.map((item) => (
                <option key={item.key} value={item.key}>
                  {item.label}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="mono text-[10px] uppercase tracking-widest text-slate-500">
              Recherche
            </span>
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="P9, RGG3, talus…"
              className="mt-1 w-full rounded border border-slate-700 bg-slate-900/80 px-2 py-1.5 text-xs text-slate-200 placeholder:text-slate-600 outline-none focus:border-amber-500/60"
            />
          </label>
        </div>
      </Panel>

      <Panel
        title="Bilan d'implantation semelle par semelle"
        subtitle="Poteaux béton carrés 0,75 × 0,75 m → semelles isolées de 2,50 à 3,60 m de côté (demi-largeur 1,25 à 1,80 m hors talutage et cône de diffusion à 45°)"
      >
        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[900px] border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Appui</th>
                <th className="py-2 pr-3 font-medium">Zone / abscisse</th>
                <th className="py-2 pr-3 font-medium">Terrain</th>
                <th className="py-2 pr-3 font-medium">Réseaux mesurés</th>
                <th className="py-2 pr-3 font-medium">Dmin</th>
                <th className="py-2 pr-3 font-medium">Verdict</th>
                <th className="py-2 font-medium" />
              </tr>
            </thead>
            <tbody>
              {filtered.map((support) => {
                const supportConflicts = conflictsBySupport.get(support.code) ?? [];
                const minDistance = supportConflicts.reduce(
                  (min, c) => Math.min(min, c.distanceM),
                  Number.POSITIVE_INFINITY,
                );
                return (
                  <tr
                    key={support.code}
                    className="border-b border-slate-800/50 align-top text-[12px] text-slate-300 hover:bg-slate-800/25"
                  >
                    <td className="py-2.5 pr-3">
                      <span className="mono rounded border border-slate-700 bg-slate-800/70 px-1.5 py-0.5 text-[11px] font-semibold text-slate-100">
                        {support.code}
                      </span>
                    </td>
                    <td className="py-2.5 pr-3">
                      <p className="text-slate-200">{support.zone}</p>
                      <p className="mono text-[10px] text-slate-500">{support.abscisse}</p>
                    </td>
                    <td className="py-2.5 pr-3">
                      <p className="mono text-[11px] text-slate-300">{support.terrain}</p>
                      {support.slope && support.slope !== "—" && (
                        <p className="mono text-[10px] text-amber-400">pente {support.slope}</p>
                      )}
                    </td>
                    <td className="py-2.5 pr-3">
                      {supportConflicts.length === 0 ? (
                        <span className="text-[11px] text-emerald-400">
                          Aucun réseau tracé à moins de 8,00 m
                        </span>
                      ) : (
                        <div className="space-y-1">
                          {supportConflicts.map((conflict) => (
                            <div
                              key={`${support.code}-${conflict.id}`}
                              className="flex flex-wrap items-center gap-1.5"
                            >
                              <NetworkBadge type={conflict.networkType} />
                              <span className="mono text-[11px] text-slate-400">
                                {conflict.distanceM.toFixed(2).replace(".", ",")} m
                              </span>
                            </div>
                          ))}
                        </div>
                      )}
                    </td>
                    <td className="mono py-2.5 pr-3 text-[11px]">
                      {Number.isFinite(minDistance) ? (
                        <span
                          className={
                            minDistance < 0.3
                              ? "text-red-400"
                              : minDistance < 1.25
                                ? "text-amber-400"
                                : "text-sky-400"
                          }
                        >
                          {(minDistance * 100).toFixed(0)} cm
                        </span>
                      ) : (
                        <span className="text-slate-600">≥ 800 cm</span>
                      )}
                    </td>
                    <td className="py-2.5 pr-3">
                      <SupportStatusPill status={support.status} />
                    </td>
                    <td className="py-2.5">
                      <button
                        type="button"
                        onClick={() =>
                          setSelected(selected === support.code ? null : support.code)
                        }
                        className="mono rounded border border-slate-700 px-2 py-0.5 text-[10px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
                      >
                        {selected === support.code ? "fermer" : "détail"}
                      </button>
                    </td>
                  </tr>
                );
              })}
              {filtered.length === 0 && (
                <tr>
                  <td colSpan={7} className="py-6 text-center text-[12px] text-slate-500">
                    Aucun appui ne correspond aux filtres sélectionnés.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </Panel>

      {selectedSupport && (
        <Panel
          title={`${selectedSupport.code} — ${selectedSupport.zone}`}
          tag={selectedSupport.status === "libre" ? "ZONE LIBRE*" : "CONFLIT RÉSEAU"}
          tone={selectedSupport.status === "libre" ? "emerald" : "red"}
          subtitle={`${selectedSupport.branch} · ${selectedSupport.abscisse} · ${selectedSupport.verdict}`}
        >
          <p className="text-[13px] leading-relaxed text-slate-200">
            {selectedSupport.note}
          </p>
          <div className="mt-4 grid gap-3 sm:grid-cols-3">
            <Field label="Terrain / niveau" value={selectedSupport.terrain} />
            <Field
              label="Pente"
              value={selectedSupport.slope ?? "non significative"}
            />
            <Field
              label="Distance mini mesurée"
              value={
                selectedSupport.minDistanceCm
                  ? `${selectedSupport.minDistanceCm} cm (depuis l'axe du poteau)`
                  : "≥ 8,00 m dans le DXF"
              }
            />
          </div>
          <div className="mt-4 space-y-2">
            {(conflictsBySupport.get(selectedSupport.code) ?? []).map((conflict) => (
              <div
                key={`detail-${selectedSupport.code}-${conflict.id}`}
                className="rounded border border-slate-800 bg-slate-900/40 p-3"
              >
                <div className="flex flex-wrap items-center gap-2">
                  <NetworkBadge type={conflict.networkType} />
                  <span className="mono text-[11px] text-slate-300">
                    {conflict.distanceM.toFixed(2).replace(".", ",")} m
                  </span>
                  <span className="text-[12px] text-slate-200">{conflict.network}</span>
                </div>
                <p className="mt-1 text-[11px] leading-relaxed text-slate-500">
                  {conflict.detail}
                </p>
              </div>
            ))}
            {(conflictsBySupport.get(selectedSupport.code) ?? []).length === 0 && (
              <p className="rounded border border-emerald-800/50 bg-emerald-500/5 p-3 text-[12px] leading-relaxed text-emerald-300">
                Aucun réseau tracé à moins de 8,00 m dans le DXF. Statut préliminaire
                « zone libre » à confirmer impérativement par détection
                électromagnétique et sondages manuels (point d&apos;arrêt PA-1).
              </p>
            )}
          </div>
        </Panel>
      )}
    </div>
  );
}
