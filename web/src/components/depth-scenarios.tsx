"use client";

import { useMemo, useState } from "react";
import {
  DEFAULT_SETTINGS,
  DOSSIER_VERDICT,
  DEPTH_PRESETS,
  FAMILIES,
  INTERFACES,
  LIMITS,
  MATRIX_DEPTHS,
  VERDICT_LABEL,
  checkAllSupports,
  checkSupport,
  matrixAtDepth,
  summarize,
  supportWindow,
  type DepthSettings,
  type Family,
  type Verdict,
} from "@/lib/depth-model";

export type SavedDepthScenario = {
  id: number;
  label: string;
  beta: number;
  zFond: number;
  chargeT: number;
  seuilKpa: number;
  marge: number;
  depths: string;
  okCount: number;
  blockedCount: number;
  createdAt: string;
};

const CELL: Record<Verdict, string> = {
  ok: "bg-emerald-500/20 text-emerald-200 border-emerald-500/40",
  conditions: "bg-amber-500/20 text-amber-200 border-amber-500/40",
  "a-confirmer": "bg-sky-500/15 text-sky-200 border-sky-500/40",
  bloque: "bg-red-500/20 text-red-200 border-red-500/40",
};
const CELL_SHORT: Record<Verdict, string> = {
  ok: "F",
  conditions: "C",
  "a-confirmer": "?",
  bloque: "N",
};
const DOT: Record<Verdict, string> = {
  ok: "bg-emerald-500",
  conditions: "bg-amber-500",
  "a-confirmer": "bg-sky-500",
  bloque: "bg-red-500",
};
const PILL: Record<Verdict, string> = {
  ok: "border-emerald-500/50 bg-emerald-500/15 text-emerald-300",
  conditions: "border-amber-500/50 bg-amber-500/15 text-amber-300",
  "a-confirmer": "border-sky-500/50 bg-sky-500/15 text-sky-300",
  bloque: "border-red-500/50 bg-red-500/15 text-red-300",
};

const fr = (value: number, digits = 1) => value.toFixed(digits).replace(".", ",");

function formatDate(iso: string) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  const day = d.toISOString().slice(0, 10);
  return `${day.slice(8, 10)}/${day.slice(5, 7)}/${day.slice(0, 4)}`;
}

const DEPTH_FAMILIES: Family[] = [
  "hydrocarbures",
  "gaz",
  "eau",
  "electrique",
  "fibre",
];

function VerdictPill({ verdict }: { verdict: Verdict }) {
  return (
    <span className={`mono inline-block whitespace-nowrap rounded border px-2 py-0.5 text-[10px] ${PILL[verdict]}`}>
      {VERDICT_LABEL[verdict]}
    </span>
  );
}

function NumberRow({
  id,
  label,
  value,
  display,
  min,
  max,
  step,
  hint,
  onChange,
}: {
  id: string;
  label: string;
  value: number;
  display: string;
  min: number;
  max: number;
  step: number;
  hint: string;
  onChange: (value: number) => void;
}) {
  return (
    <div>
      <div className="flex items-baseline justify-between gap-3">
        <label htmlFor={id} className="text-[13px] text-slate-200">
          {label}
        </label>
        <output htmlFor={id} className="mono text-[13px] text-amber-300">
          {display}
        </output>
      </div>
      <input
        id={id}
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="mt-2 h-6 w-full cursor-pointer accent-amber-500"
      />
      <p className="text-[11px] leading-relaxed text-slate-500">{hint}</p>
    </div>
  );
}

export default function DepthScenarios({
  initialScenarios,
}: {
  initialScenarios: SavedDepthScenario[];
}) {
  const [settings, setSettings] = useState<DepthSettings>(DEFAULT_SETTINGS);
  const [openSupport, setOpenSupport] = useState<string | null>(null);
  const [label, setLabel] = useState("");
  const [adminToken, setAdminToken] = useState("");
  const [saved, setSaved] = useState(initialScenarios);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  const [confirmId, setConfirmId] = useState<number | null>(null);

  const set = (patch: Partial<DepthSettings>) =>
    setSettings((current) => ({ ...current, ...patch }));
  const setDepth = (family: Family, value: number) =>
    setSettings((current) => ({
      ...current,
      depths: { ...current.depths, [family]: value },
    }));
  const applyUniformDepth = (depth: number) =>
    setSettings((current) => ({
      ...current,
      depths: {
        ...current.depths,
        hydrocarbures: depth,
        gaz: depth,
        eau: depth,
        electrique: depth,
        fibre: depth,
      },
    }));

  const checks = useMemo(() => checkAllSupports(settings), [settings]);
  const summary = useMemo(() => summarize(checks), [checks]);
  const windows = useMemo(
    () =>
      INTERFACES.map((support) => ({
        code: support.code,
        samples: supportWindow(support, settings),
      })),
    [settings],
  );
  const matrix = useMemo(
    () => MATRIX_DEPTHS.map((depth) => matrixAtDepth(settings, depth)),
    [settings],
  );
  const detailed = INTERFACES.find((support) => support.code === openSupport);
  const detailedCheck = detailed ? checkSupport(detailed, settings) : null;

  async function save() {
    if (label.trim().length === 0) {
      setError("Donnez un nom au scénario avant de l'enregistrer.");
      return;
    }
    setPending(true);
    setError(null);
    try {
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (adminToken.trim().length > 0) {
        headers["x-admin-token"] = adminToken.trim();
      }
      const response = await fetch("/api/reseaux", {
        method: "POST",
        headers,
        body: JSON.stringify({ label, settings }),
      });
      const payload = (await response.json().catch(() => ({}))) as {
        scenario?: SavedDepthScenario;
        error?: string;
      };
      if (!response.ok || !payload.scenario) {
        throw new Error(payload.error ?? "L'enregistrement a échoué. Réessayez.");
      }
      setSaved((current) => [payload.scenario as SavedDepthScenario, ...current]);
      setLabel("");
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "L'enregistrement a échoué.");
    } finally {
      setPending(false);
    }
  }

  async function remove(id: number) {
    setError(null);
    try {
      const headers: Record<string, string> = {};
      if (adminToken.trim().length > 0) {
        headers["x-admin-token"] = adminToken.trim();
      }
      const response = await fetch(`/api/reseaux?id=${id}`, { method: "DELETE", headers });
      if (!response.ok && response.status !== 404) {
        const payload = (await response.json().catch(() => ({}))) as { error?: string };
        throw new Error(payload.error ?? "La suppression a échoué.");
      }
      setSaved((current) => current.filter((scenario) => scenario.id !== id));
    } catch (removeError) {
      setError(removeError instanceof Error ? removeError.message : "La suppression a échoué.");
    } finally {
      setConfirmId(null);
    }
  }

  function reload(scenario: SavedDepthScenario) {
    let depths: Record<Family, number>;
    try {
      depths = JSON.parse(scenario.depths) as Record<Family, number>;
    } catch {
      depths = DEFAULT_SETTINGS.depths;
    }
    setSettings({
      beta: scenario.beta,
      zFond: scenario.zFond,
      chargeT: scenario.chargeT,
      seuilKpa: scenario.seuilKpa,
      marge: scenario.marge,
      depths: { ...DEFAULT_SETTINGS.depths, ...depths },
    });
    setError(null);
  }

  return (
    <div className="space-y-4">
      <div className="panel p-4 sm:p-5">
        <p className="text-[13px] leading-relaxed text-slate-200">
          À ces hypothèses,{" "}
          <span className="font-semibold text-emerald-300">{summary.ok} appui{summary.ok > 1 ? "s" : ""} sur 15</span>{" "}
          {summary.ok > 1 ? "sortent" : "sort"} dégagé{summary.ok > 1 ? "s" : ""}, {" "}
          <span className="font-semibold text-amber-300">{summary.conditions}</span> sous conditions,{" "}
          <span className="font-semibold text-sky-300">{summary.aConfirmer}</span> à confirmer et{" "}
          <span className="font-semibold text-red-300">{summary.bloque} non faisable{summary.bloque > 1 ? "s" : ""}</span>.
        </p>
        <p className="mt-2 text-[12px] leading-relaxed text-slate-400">
          Un appui compte comme faisable seulement si tous les réseaux qui le bordent sont
          dégagés à la profondeur retenue.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <div className="panel space-y-5 p-4 sm:p-5 lg:col-span-1 lg:self-start">
          <div>
            <h2 className="text-sm font-semibold text-slate-100">Hypothèses de calcul</h2>
            <p className="mt-0.5 text-[11px] text-slate-500">Modifiables, sans rechargement.</p>
          </div>
          <NumberRow
            id="beta"
            label="Côté de semelle"
            value={settings.beta}
            display={`${fr(settings.beta)} m`}
            min={LIMITS.beta.min}
            max={LIMITS.beta.max}
            step={LIMITS.beta.step}
            hint="Le dossier retient 2,80 à 3,60 m, sans note de calcul."
            onChange={(value) => set({ beta: value })}
          />
          <NumberRow
            id="zfond"
            label="Fond de fouille"
            value={settings.zFond}
            display={`−${fr(settings.zFond)} m`}
            min={LIMITS.zFond.min}
            max={LIMITS.zFond.max}
            step={LIMITS.zFond.step}
            hint="Fiche FON-01 : fond de fouille entre −1,90 et −2,20 m."
            onChange={(value) => set({ zFond: value })}
          />
          <NumberRow
            id="charge"
            label="Charge par appui"
            value={settings.chargeT}
            display={`${settings.chargeT} T`}
            min={LIMITS.chargeT.min}
            max={LIMITS.chargeT.max}
            step={LIMITS.chargeT.step}
            hint="Ordre de grandeur permettant de retrouver les 67 à 89 kPa de la fiche FON-01."
            onChange={(value) => set({ chargeT: value })}
          />
          <NumberRow
            id="seuil"
            label="Contrainte admissible du réseau"
            value={settings.seuilKpa}
            display={`${settings.seuilKpa} kPa`}
            min={LIMITS.seuilKpa.min}
            max={LIMITS.seuilKpa.max}
            step={LIMITS.seuilKpa.step}
            hint="Aucune valeur au dossier : elle doit être fixée par l'exploitant. Hypothèse par défaut."
            onChange={(value) => set({ seuilKpa: value })}
          />
          <NumberRow
            id="marge"
            label="Marge de sécurité"
            value={settings.marge}
            display={`${fr(settings.marge)} m`}
            min={LIMITS.marge.min}
            max={LIMITS.marge.max}
            step={LIMITS.marge.step}
            hint="Retrait supplémentaire par rapport au bord de fouille ou du bulbe."
            onChange={(value) => set({ marge: value })}
          />

          <div>
            <p className="text-[13px] text-slate-200">Préréglages rapides (tous réseaux enterrés)</p>
            <div className="mt-2 grid grid-cols-2 gap-1.5">
              {DEPTH_PRESETS.map((preset) => {
                const isActive = DEPTH_FAMILIES.every(
                  (family) => Math.abs(settings.depths[family] - preset.depth) < 0.01,
                );
                return (
                  <button
                    key={preset.label}
                    type="button"
                    aria-pressed={isActive}
                    onClick={() => applyUniformDepth(preset.depth)}
                    className={`mono min-h-9 rounded border px-2 py-1 text-left text-[11px] transition ${
                      isActive
                        ? "border-amber-500/70 bg-amber-500/15 text-amber-200"
                        : "border-slate-700 text-slate-300 hover:border-amber-500/60 hover:text-amber-200"
                    }`}
                  >
                    {preset.label}
                  </button>
                );
              })}
            </div>
          </div>

          <div>
            <p className="text-[13px] text-slate-200">Profondeur retenue par réseau</p>
            <div className="mt-2 space-y-2">
              {DEPTH_FAMILIES.map((family) => {
                const info = FAMILIES[family];
                return (
                  <div key={family}>
                    <div className="flex items-baseline justify-between gap-2">
                      <label htmlFor={`depth-${family}`} className="text-[12px] text-slate-300">
                        {info.short}
                      </label>
                      <span className="mono text-[12px] text-slate-400">
                        −{fr(settings.depths[family])} m
                      </span>
                    </div>
                    <input
                      id={`depth-${family}`}
                      type="range"
                      min={0.2}
                      max={6}
                      step={0.1}
                      value={settings.depths[family]}
                      onChange={(event) => setDepth(family, Number(event.target.value))}
                      className="h-6 w-full cursor-pointer accent-sky-400"
                    />
                    <p className="text-[10px] text-slate-500">
                      Dossier : −{fr(info.minDepth)} à −{fr(info.maxDepth)} m
                      {info.nature === "intangible" ? " · non déplaçable" : ""}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>

          <button
            type="button"
            onClick={() => setSettings(DEFAULT_SETTINGS)}
            className="min-h-10 w-full rounded border border-slate-700 px-3 text-[12px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
          >
            Revenir aux valeurs du dossier
          </button>
        </div>

        <div className="space-y-4 lg:col-span-2">
          <div className="panel p-4 sm:p-5">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-sm font-semibold text-slate-100">
                Matrice « faisable ou non » selon la profondeur
              </h2>
              <p className="mono text-[10px] text-slate-500">
                profondeur imposée à tous les réseaux
              </p>
            </div>
            <p className="mt-1 text-[11px] text-slate-500">
              F faisable · C sous conditions · ? à confirmer · N non faisable
            </p>
            <div className="scroll-thin mt-3 overflow-x-auto">
              <table className="w-full border-collapse text-[11px]">
                <thead>
                  <tr>
                    <th className="sticky left-0 z-10 bg-[#0b1220] py-1.5 pr-3 text-left font-medium text-slate-500">
                      Appui
                    </th>
                    {MATRIX_DEPTHS.map((depth) => (
                      <th
                        key={depth}
                        className="mono px-1 py-1.5 text-center font-normal text-slate-400"
                      >
                        {fr(depth)}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {INTERFACES.map((support, index) => (
                    <tr key={support.code} className="border-t border-slate-800/70">
                      <th
                        scope="row"
                        className="sticky left-0 z-10 whitespace-nowrap bg-[#0b1220] py-1.5 pr-3 text-left"
                      >
                        <button
                          type="button"
                          onClick={() =>
                            setOpenSupport(openSupport === support.code ? null : support.code)
                          }
                          className="mono rounded border border-slate-700 px-1.5 py-0.5 text-[11px] text-slate-200 transition hover:border-amber-500/60 hover:text-amber-200"
                        >
                          {support.code}
                        </button>
                      </th>
                      {matrix.map((column, depthIndex) => {
                        const check = column[index];
                        return (
                          <td key={`${support.code}-${depthIndex}`} className="p-0.5">
                            <span
                              title={`${support.code} à −${fr(MATRIX_DEPTHS[depthIndex])} m : ${VERDICT_LABEL[check.verdict]}`}
                              className={`mono flex h-7 items-center justify-center rounded border text-[11px] font-semibold ${CELL[check.verdict]}`}
                            >
                              {CELL_SHORT[check.verdict]}
                            </span>
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mono mt-2 text-[10px] text-slate-500">
              Profondeur en mètres (valeur absolue). Les cas « à confirmer » ne dépendent pas de la profondeur.
            </p>
          </div>

          <div className="panel p-4 sm:p-5">
            <h2 className="text-sm font-semibold text-slate-100">
              Fenêtre de faisabilité, appui par appui
            </h2>
            <p className="mt-0.5 text-[11px] leading-relaxed text-slate-500">
              De −0,5 à −6,0 m, toutes familles à la même profondeur. Un appui entièrement
              rouge reste non faisable quelle que soit la profondeur.
            </p>
            <ul className="mt-3 space-y-1.5">
              {windows.map((window) => {
                const allBlocked = window.samples.every((sample) => sample.verdict === "bloque");
                const anyOk = window.samples.some(
                  (sample) => sample.verdict === "ok" || sample.verdict === "conditions",
                );
                return (
                  <li key={window.code} className="flex items-center gap-2">
                    <span className="mono w-8 shrink-0 text-[11px] text-slate-300">
                      {window.code}
                    </span>
                    <div className="flex h-3 flex-1 overflow-hidden rounded-sm">
                      {window.samples.map((sample) => (
                        <span
                          key={sample.depth}
                          title={`−${fr(sample.depth)} m : ${VERDICT_LABEL[sample.verdict]}`}
                          className={`h-full flex-1 ${DOT[sample.verdict]}`}
                        />
                      ))}
                    </div>
                    <span
                      className={`mono w-28 shrink-0 text-right text-[10px] ${
                        allBlocked ? "text-red-300" : anyOk ? "text-slate-400" : "text-amber-300"
                      }`}
                    >
                      {allBlocked ? "aucune profondeur" : "voir détail"}
                    </span>
                  </li>
                );
              })}
            </ul>
            <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[10px] text-slate-400">
              {(["ok", "conditions", "a-confirmer", "bloque"] as Verdict[]).map((verdict) => (
                <span key={verdict} className="flex items-center gap-1.5">
                  <span className={`h-2.5 w-2.5 rounded-sm ${DOT[verdict]}`} />
                  {VERDICT_LABEL[verdict]}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="panel p-4 sm:p-5">
        <h2 className="text-sm font-semibold text-slate-100">Détail par appui</h2>
        <p className="mt-0.5 text-[11px] text-slate-500">
          Distance requise = bord de fouille ou demi-bulbe, plus l&apos;encombrement du
          réseau et la marge.
        </p>
        <div className="scroll-thin mt-3 overflow-x-auto">
          <table className="w-full min-w-[860px] border-collapse text-left text-[12px]">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Appui</th>
                <th className="py-2 pr-3 font-medium">Réseau déterminant</th>
                <th className="py-2 pr-3 font-medium">Distance</th>
                <th className="py-2 pr-3 font-medium">Requise</th>
                <th className="py-2 pr-3 font-medium">Marge</th>
                <th className="py-2 pr-3 font-medium">Charge au réseau</th>
                <th className="py-2 pr-3 font-medium">Simulation</th>
                <th className="py-2 pr-3 font-medium">Avis du dossier</th>
                <th className="py-2 font-medium" />
              </tr>
            </thead>
            <tbody>
              {checks.map((check, index) => {
                const support = INTERFACES[index];
                const governing = check.checks.find((item) => item.name === check.governing);
                return (
                  <tr
                    key={check.code}
                    className="border-b border-slate-800/50 align-top hover:bg-slate-800/20"
                  >
                    <td className="mono py-2 pr-3 text-slate-100">{check.code}</td>
                    <td className="py-2 pr-3 text-slate-300">
                      {check.governing}
                      <span className="mono ml-1 text-[10px] text-slate-500">{check.zone}</span>
                    </td>
                    <td className="mono py-2 pr-3 text-slate-300">
                      {governing ? `${fr(governing.distance, 2)} m` : "> 8,00 m"}
                    </td>
                    <td className="mono py-2 pr-3 text-slate-400">
                      {governing ? `${fr(governing.required, 2)} m` : "—"}
                    </td>
                    <td
                      className={`mono py-2 pr-3 ${
                        check.margin === null
                          ? "text-slate-600"
                          : check.margin >= 0
                            ? "text-emerald-400"
                            : "text-red-400"
                      }`}
                    >
                      {check.margin === null
                        ? "—"
                        : `${check.margin >= 0 ? "+" : "−"}${fr(Math.abs(check.margin), 2)} m`}
                    </td>
                    <td className="mono py-2 pr-3 text-slate-300">
                      {governing?.pressureKpa != null ? `${governing.pressureKpa} kPa` : "—"}
                    </td>
                    <td className="py-2 pr-3">
                      <VerdictPill verdict={check.verdict} />
                    </td>
                    <td className="py-2 pr-3 text-[11px] text-slate-400">
                      {DOSSIER_VERDICT[check.code] ?? "—"}
                    </td>
                    <td className="py-2">
                      <button
                        type="button"
                        onClick={() =>
                          setOpenSupport(openSupport === support.code ? null : support.code)
                        }
                        className="mono rounded border border-slate-700 px-2 py-0.5 text-[10px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
                      >
                        {openSupport === support.code ? "fermer" : "détail"}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {detailed && detailedCheck && (
          <div className="mt-4 rounded border border-slate-800 bg-slate-900/50 p-4">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h3 className="text-[13px] font-semibold text-slate-100">
                <span className="mono">{detailed.code}</span> · {detailed.zone} · coupe {detailed.branch}
              </h3>
              <VerdictPill verdict={detailedCheck.verdict} />
            </div>
            {detailedCheck.checks.length === 0 ? (
              <p className="mt-2 text-[12px] leading-relaxed text-emerald-300">
                Aucun réseau tracé à moins de 8 m dans le DXF. Un sondage manuel reste
                obligatoire avant toute fouille (PA-1).
              </p>
            ) : (
              <ul className="mt-3 space-y-2">
                {detailedCheck.checks.map((item) => (
                  <li key={item.name} className="rounded border border-slate-800 p-3">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="mono rounded border border-slate-700 px-1.5 py-0.5 text-[10px] text-slate-300">
                        {FAMILIES[item.family].short}
                      </span>
                      <span className="text-[12px] text-slate-200">{item.name}</span>
                      <span className="mono text-[11px] text-slate-500">
                        d = {fr(item.distance, 2)} m · −{fr(item.depth)} m
                      </span>
                      <VerdictPill verdict={item.verdict} />
                    </div>
                    <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
                      {item.motif}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>

      <div className="panel p-4 sm:p-5">
        <h2 className="text-sm font-semibold text-slate-100">Scénarios enregistrés</h2>
        <p className="mt-0.5 text-[11px] text-slate-500">
          Pour comparer plusieurs hypothèses en revue.
        </p>
        <div className="mt-3 flex flex-col gap-2 sm:flex-row">
          <label htmlFor="scenario-label" className="sr-only">
            Nom du scénario
          </label>
          <input
            id="scenario-label"
            value={label}
            maxLength={80}
            onChange={(event) => setLabel(event.target.value)}
            placeholder="Nom du scénario"
            className="min-h-10 flex-1 rounded border border-slate-700 bg-slate-900/80 px-3 text-[13px] text-slate-200 placeholder:text-slate-600 outline-none focus:border-amber-500/60"
          />
          <label htmlFor="depth-token" className="sr-only">
            Jeton d&apos;édition (prod)
          </label>
          <input
            id="depth-token"
            type="password"
            value={adminToken}
            onChange={(event) => setAdminToken(event.target.value)}
            placeholder="Jeton prod (optionnel)"
            className="min-h-10 sm:w-44 rounded border border-slate-700 bg-slate-900/80 px-3 text-[12px] text-slate-200 placeholder:text-slate-600 outline-none focus:border-amber-500/60"
          />
          <button
            type="button"
            onClick={save}
            disabled={pending}
            className="min-h-10 rounded border border-amber-500/60 bg-amber-500/15 px-4 text-[13px] font-medium text-amber-200 transition hover:bg-amber-500/25 disabled:opacity-50"
          >
            {pending ? "Enregistrement…" : "Enregistrer ce scénario"}
          </button>
        </div>
        {error && (
          <p role="alert" className="mt-2 rounded border border-red-700/60 bg-red-500/10 px-3 py-2 text-[12px] text-red-300">
            {error}
          </p>
        )}
        {saved.length === 0 ? (
          <p className="mt-3 text-[12px] text-slate-500">
            Aucun scénario enregistré pour le moment.
          </p>
        ) : (
          <ul className="mt-3 space-y-2">
            {saved.map((scenario) => (
              <li
                key={scenario.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded border border-slate-800 bg-slate-900/40 p-3"
              >
                <div className="min-w-0">
                  <p className="text-[13px] font-medium text-slate-100">{scenario.label}</p>
                  <p className="mono mt-0.5 text-[11px] leading-relaxed text-slate-400">
                    semelle {fr(scenario.beta)} m · fond −{fr(scenario.zFond)} m ·{" "}
                    {scenario.chargeT} T · seuil {scenario.seuilKpa} kPa ·{" "}
                    {scenario.okCount} faisable(s) / {scenario.blockedCount} bloqué(s)
                  </p>
                  <p className="mono text-[11px] text-slate-600">
                    {formatDate(scenario.createdAt)}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  {confirmId === scenario.id ? (
                    <>
                      <button
                        type="button"
                        onClick={() => remove(scenario.id)}
                        className="min-h-9 rounded border border-red-500/60 bg-red-500/15 px-3 text-[12px] text-red-200"
                      >
                        Confirmer
                      </button>
                      <button
                        type="button"
                        onClick={() => setConfirmId(null)}
                        className="min-h-9 rounded border border-slate-700 px-3 text-[12px] text-slate-300"
                      >
                        Annuler
                      </button>
                    </>
                  ) : (
                    <>
                      <button
                        type="button"
                        onClick={() => reload(scenario)}
                        className="min-h-9 rounded border border-slate-700 px-3 text-[12px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
                      >
                        Recharger
                      </button>
                      <button
                        type="button"
                        onClick={() => setConfirmId(scenario.id)}
                        className="min-h-9 rounded border border-slate-700 px-3 text-[12px] text-slate-300 transition hover:border-red-500/60 hover:text-red-200"
                      >
                        Supprimer
                      </button>
                    </>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <p className="text-[11px] leading-relaxed text-slate-500">
        Règle impérative du site Arzew (RIZ) : aucun des 12 réseaux enterrés actifs n&apos;est
        déplaçable. Seule une détection 3D (S1) suivie d&apos;une reconception hors couloirs
        ou de l&apos;Option 0 (quais bus) permet de lever les conflits.
      </p>
    </div>
  );
}
