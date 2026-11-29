"use client";

import { useState } from "react";
import { Panel } from "@/components/ui";
import {
  DOSSIER_PRESSURES,
  LIFT_ZONES,
  LOCK_LABEL,
  NETWORK_DEPTHS,
  REF_MASS_T,
  REF_MOMENT_TM,
  REF_RADIUS_M,
  SCENARIO_LIMITS,
  SCENARIO_PRESETS,
  diffusedPressureKpa,
  loadMoment,
  pressureBand,
  reachRatio,
} from "@/lib/levage-data";

export type SavedScenario = {
  id: number;
  label: string;
  massT: number;
  segments: number;
  padLoadT: number;
  plateM: number;
  depthM: number;
  createdAt: string;
};

type Settings = Omit<SavedScenario, "id" | "label" | "createdAt">;

const DEFAULTS: Settings = { massT: 70, segments: 1, padLoadT: 120, plateM: 2, depthM: 1 };

const fr = (value: number, digits = 1) => value.toFixed(digits).replace(".", ",");
const frInt = (value: number) =>
  Math.round(value)
    .toString()
    .replace(/\B(?=(\d{3})+(?!\d))/g, "\u202f");

function formatDate(iso: string) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  const day = d.toISOString().slice(0, 10);
  return `${day.slice(8, 10)}/${day.slice(5, 7)}/${day.slice(0, 4)}`;
}

const BAND_TONE = {
  critique: "border-red-500/50 bg-red-500/15 text-red-300",
  eleve: "border-amber-500/50 bg-amber-500/15 text-amber-300",
  attenue: "border-emerald-500/50 bg-emerald-500/15 text-emerald-300",
};
const BAND_TEXT = {
  critique: "text-red-400",
  eleve: "text-amber-400",
  attenue: "text-emerald-400",
};

function Slider({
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
        <output htmlFor={id} className="mono text-[13px] font-semibold text-amber-300">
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

function Choice({
  legend,
  options,
  value,
  onChange,
}: {
  legend: string;
  options: { value: number; label: string }[];
  value: number;
  onChange: (value: number) => void;
}) {
  return (
    <fieldset>
      <legend className="text-[13px] text-slate-200">{legend}</legend>
      <div className="mt-2 flex flex-wrap gap-2">
        {options.map((option) => (
          <button
            key={option.value}
            type="button"
            aria-pressed={option.value === value}
            onClick={() => onChange(option.value)}
            className={`mono min-h-10 rounded border px-3 text-[12px] transition ${
              option.value === value
                ? "border-amber-500/70 bg-amber-500/15 text-amber-200"
                : "border-slate-700 text-slate-300 hover:border-slate-500"
            }`}
          >
            {option.label}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

export default function LiftCalculator({
  initialScenarios,
}: {
  initialScenarios: SavedScenario[];
}) {
  const [settings, setSettings] = useState<Settings>(DEFAULTS);
  const [scenarios, setScenarios] = useState(initialScenarios);
  const [label, setLabel] = useState("");
  const [adminToken, setAdminToken] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [confirmId, setConfirmId] = useState<number | null>(null);

  const set = (patch: Partial<Settings>) => setSettings((current) => ({ ...current, ...patch }));
  const { massT, segments, padLoadT, plateM, depthM } = settings;

  const parcelT = massT / segments;
  const zones = LIFT_ZONES.map((zone) => {
    const ratio = reachRatio(zone.porteeM, massT, segments);
    return { ...zone, ratio, reachOk: ratio <= 1, moment: loadMoment(parcelT, zone.porteeM) };
  });
  const reachCount = zones.filter((zone) => zone.reachOk).length;
  const candidates = zones.filter((zone) => zone.reachOk && zone.lock === "negociable");

  const kpa = diffusedPressureKpa(padLoadT, plateM, depthM);
  const band = pressureBand(kpa);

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
      const response = await fetch("/api/levage", {
        method: "POST",
        headers,
        body: JSON.stringify({ label, ...settings }),
      });
      const payload = (await response.json().catch(() => ({}))) as {
        scenario?: SavedScenario;
        error?: string;
      };
      if (!response.ok || !payload.scenario) {
        throw new Error(payload.error ?? "L'enregistrement a échoué. Réessayez.");
      }
      setScenarios((current) => [payload.scenario as SavedScenario, ...current]);
      setLabel("");
    } catch (saveError) {
      setError(
        saveError instanceof Error ? saveError.message : "L'enregistrement a échoué. Réessayez.",
      );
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
      const response = await fetch(`/api/levage?id=${id}`, { method: "DELETE", headers });
      if (!response.ok && response.status !== 404) {
        const payload = (await response.json().catch(() => ({}))) as { error?: string };
        throw new Error(payload.error ?? "La suppression a échoué. Réessayez.");
      }
      setScenarios((current) => current.filter((scenario) => scenario.id !== id));
    } catch (removeError) {
      setError(
        removeError instanceof Error ? removeError.message : "La suppression a échoué. Réessayez.",
      );
    } finally {
      setConfirmId(null);
    }
  }

  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <Panel
        className="lg:col-span-1 lg:self-start"
        title="Réglages"
        subtitle="Valeurs de départ : hypothèse haute du dossier"
      >
        <div className="space-y-5">
          <Slider
            id="mass"
            label="Masse de la travée"
            value={massT}
            display={`${massT} T`}
            min={SCENARIO_LIMITS.massT.min}
            max={SCENARIO_LIMITS.massT.max}
            step={SCENARIO_LIMITS.massT.step}
            hint="Non fournie par l'ENCC. Le dossier retient 45 à 70 T pour 38,77 m."
            onChange={(value) => set({ massT: value })}
          />
          <Choice
            legend="Pose de la travée"
            value={segments}
            onChange={(value) => set({ segments: value })}
            options={[
              { value: 1, label: "D'un bloc" },
              { value: 2, label: "2 tronçons" },
              { value: 3, label: "3 tronçons" },
              { value: 4, label: "4 tronçons" },
            ]}
          />
          <Slider
            id="pad"
            label="Charge par patin"
            value={padLoadT}
            display={`${padLoadT} T`}
            min={SCENARIO_LIMITS.padLoadT.min}
            max={SCENARIO_LIMITS.padLoadT.max}
            step={SCENARIO_LIMITS.padLoadT.step}
            hint="80 à 120 T pour une grue de 300 à 400 T. Une grue plus petite charge moins."
            onChange={(value) => set({ padLoadT: value })}
          />
          <Choice
            legend="Plaque de répartition"
            value={plateM}
            onChange={(value) => set({ plateM: value })}
            options={SCENARIO_LIMITS.plateM.map((side) => ({
              value: side,
              label: `${side} × ${side} m`,
            }))}
          />
          <Slider
            id="depth"
            label="Profondeur du réseau"
            value={depthM}
            display={`−${fr(depthM)} m`}
            min={SCENARIO_LIMITS.depthM.min}
            max={SCENARIO_LIMITS.depthM.max}
            step={SCENARIO_LIMITS.depthM.step}
            hint="Entre −0,80 et −2,20 m selon les notes du 28/11/2026."
            onChange={(value) => set({ depthM: value })}
          />
          <div>
            <p className="text-[13px] text-slate-200">Cas de la fiche FON-01</p>
            <div className="mt-2 flex flex-col gap-2">
              {SCENARIO_PRESETS.map((preset) => (
                <button
                  key={preset.label}
                  type="button"
                  onClick={() =>
                    setSettings({
                      massT: preset.massT,
                      segments: preset.segments,
                      padLoadT: preset.padLoadT,
                      plateM: preset.plateM,
                      depthM: preset.depthM,
                    })
                  }
                  className="min-h-10 rounded border border-slate-700 px-3 text-left text-[12px] text-slate-300 transition hover:border-amber-500/60 hover:text-amber-200"
                >
                  {preset.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </Panel>

      <div className="space-y-4 lg:col-span-2">
        <Panel
          title="1. La portée, zone par zone"
          subtitle={`Colis de ${fr(parcelT)} T. Repère dossier : ${REF_MASS_T} T à ${REF_RADIUS_M} m (${frInt(REF_MOMENT_TM)} t·m).`}
        >
          <p className="rounded border border-slate-700/70 bg-slate-900/50 p-3 text-[13px] leading-relaxed text-slate-200">
            La portée tient pour {reachCount} zone{reachCount > 1 ? "s" : ""} sur 6. Une fois
            écartés les ouvrages non déplaçables et la ligne HT, il reste{" "}
            <span className="font-semibold text-amber-200">
              {candidates.length > 0
                ? candidates.map((zone) => zone.code).join(", ")
                : "aucune zone"}
            </span>
            .
          </p>
          <ul className="mt-3 space-y-3">
            {zones.map((zone) => (
              <li key={zone.code} className="rounded border border-slate-800 bg-slate-900/40 p-3">
                <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1">
                  <p className="text-[13px] text-slate-100">
                    <span className="mono font-semibold">{zone.code}</span> · {zone.label}
                  </p>
                  <p className="mono text-[12px] text-slate-400">
                    R = {fr(zone.porteeM)} m · {frInt(zone.moment)} t·m
                  </p>
                </div>
                <div className="relative mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className={`h-full rounded-full ${zone.reachOk ? "bg-emerald-500/80" : "bg-red-500/80"}`}
                    style={{ width: `${(Math.min(zone.ratio, 1.5) / 1.5) * 100}%` }}
                  />
                  <div className="absolute inset-y-0 left-2/3 w-px bg-slate-300/70" />
                </div>
                <div className="mt-2 flex flex-wrap items-center gap-2">
                  <span
                    className={`mono rounded border px-2 py-0.5 text-[11px] ${
                      zone.reachOk
                        ? "border-emerald-500/50 bg-emerald-500/10 text-emerald-300"
                        : "border-red-500/50 bg-red-500/10 text-red-300"
                    }`}
                  >
                    {zone.reachOk ? "Portée tenue" : "Hors portée"} · {frInt(zone.ratio * 100)} %
                  </span>
                  <span
                    className={`mono rounded border px-2 py-0.5 text-[11px] ${
                      zone.lock === "negociable"
                        ? "border-amber-500/50 bg-amber-500/10 text-amber-300"
                        : "border-red-500/50 bg-red-500/10 text-red-300"
                    }`}
                  >
                    {LOCK_LABEL[zone.lock]}
                  </span>
                </div>
                <p className="mt-2 text-[12px] leading-relaxed text-slate-400">
                  {!zone.reachOk
                    ? "Il faudrait une grue plus forte ou un colis plus léger."
                    : zone.lock === "hydrocarbure"
                      ? "La portée tient, mais le patin reste sur un ouvrage non déplaçable."
                      : zone.lock === "ligne-ht"
                        ? "La portée tient, mais la flèche reste sous la ligne HT."
                        : "Seule dans la portée, mais 30 kV (0 m) & BT (0,5 m) non déplaçables : exige ponts de charge, visas exploitants et fermeture 2×2."}
                </p>
              </li>
            ))}
          </ul>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
            Le trait vertical marque 100 % du repère. Modèle à moment constant : c&apos;est
            un majorant optimiste. Seul l&apos;abaque du constructeur, pour la grue et la
            configuration retenues, fait foi (réserve R-04).
          </p>
        </Panel>

        <Panel
          title="2. La charge transmise au réseau sous un patin"
          subtitle="Diffusion 2:1, formule de la fiche FON-01"
        >
          <div className="flex flex-wrap items-end gap-x-4 gap-y-2">
            <p className={`text-5xl font-semibold ${BAND_TEXT[band.key]}`}>
              {frInt(kpa)}
              <span className="ml-2 text-xl text-slate-400">kPa</span>
            </p>
            <span className={`mono mb-2 rounded border px-2 py-0.5 text-[12px] ${BAND_TONE[band.key]}`}>
              {band.label}
            </span>
            <p className="mono mb-2 text-[12px] text-slate-400">soit {fr(kpa / 100, 2)} bar</p>
          </div>
          <p className="mt-3 text-[13px] leading-relaxed text-slate-300">
            Sous un patin de {padLoadT} T, une plaque de {plateM} × {plateM} m transmet cette
            contrainte à un réseau situé à −{fr(depthM)} m.
          </p>
          <p className="mono mt-2 text-[12px] text-slate-500">
            q = P·g / (B + z)² = {padLoadT} × 9,81 / ({plateM} + {fr(depthM)})²
          </p>

          <div className="mt-4 grid gap-4 md:grid-cols-2">
            <div>
              <p className="text-[12px] font-medium text-slate-200">
                Valeurs de la fiche FON-01 (100 à 120 T par patin)
              </p>
              <table className="mt-2 w-full border-collapse text-left text-[12px]">
                <thead>
                  <tr className="border-b border-slate-700/70 text-[11px] text-slate-500">
                    <th className="py-1.5 pr-2 font-medium">Réseau à</th>
                    <th className="py-1.5 pr-2 font-medium">2 × 2 m</th>
                    <th className="py-1.5 pr-2 font-medium">3 × 3 m</th>
                    <th className="py-1.5 font-medium">Lecture</th>
                  </tr>
                </thead>
                <tbody className="mono text-slate-300">
                  {DOSSIER_PRESSURES.map((row) => (
                    <tr key={row.depth} className="border-b border-slate-800/60">
                      <td className="py-1.5 pr-2">{row.depth}</td>
                      <td className="py-1.5 pr-2">{row.plate2}</td>
                      <td className="py-1.5 pr-2">{row.plate3}</td>
                      <td className="py-1.5 text-slate-400">{row.qualif}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="mt-1 text-[11px] text-slate-500">Contraintes en kPa.</p>
            </div>
            <div>
              <p className="text-[12px] font-medium text-slate-200">
                Profondeurs retenues par les notes du 28/11/2026
              </p>
              <ul className="mt-2 space-y-2">
                {NETWORK_DEPTHS.map((row) => (
                  <li key={row.family} className="border-l border-slate-700 pl-3">
                    <p className="mono text-[12px] text-amber-300">{row.depth}</p>
                    <p className="text-[12px] text-slate-400">{row.family}</p>
                  </li>
                ))}
              </ul>
            </div>
          </div>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
            Le dossier ne fixe aucun seuil admissible : chaque exploitant doit le donner par
            écrit. Les qualificatifs ci-dessus reprennent ceux de la fiche.
          </p>
        </Panel>

        <Panel
          title="Scénarios enregistrés"
          subtitle="Pour comparer plusieurs réglages en revue"
        >
          <div className="flex flex-col gap-2 sm:flex-row">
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
            <label htmlFor="levage-token" className="sr-only">
              Jeton d&apos;édition (prod)
            </label>
            <input
              id="levage-token"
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
              {pending ? "Enregistrement…" : "Enregistrer le scénario"}
            </button>
          </div>
          {error && (
            <p role="alert" className="mt-2 rounded border border-red-700/60 bg-red-500/10 px-3 py-2 text-[12px] text-red-300">
              {error}
            </p>
          )}

          {scenarios.length === 0 ? (
            <p className="mt-3 text-[12px] leading-relaxed text-slate-500">
              Aucun scénario enregistré. Réglez le calculateur, nommez le scénario et
              enregistrez-le pour le retrouver ici.
            </p>
          ) : (
            <ul className="mt-3 space-y-2">
              {scenarios.map((scenario) => {
                const pressure = diffusedPressureKpa(
                  scenario.padLoadT,
                  scenario.plateM,
                  scenario.depthM,
                );
                return (
                  <li
                    key={scenario.id}
                    className="flex flex-wrap items-center justify-between gap-3 rounded border border-slate-800 bg-slate-900/40 p-3"
                  >
                    <div className="min-w-0">
                      <p className="text-[13px] font-medium text-slate-100">{scenario.label}</p>
                      <p className="mono mt-0.5 text-[11px] leading-relaxed text-slate-400">
                        {scenario.massT} T ·{" "}
                        {scenario.segments === 1 ? "d'un bloc" : `${scenario.segments} tronçons`} ·{" "}
                        {scenario.padLoadT} T/patin · plaque {scenario.plateM} m · −
                        {fr(scenario.depthM)} m → {frInt(pressure)} kPa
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
                            Confirmer la suppression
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
                            onClick={() =>
                              setSettings({
                                massT: scenario.massT,
                                segments: scenario.segments,
                                padLoadT: scenario.padLoadT,
                                plateM: scenario.plateM,
                                depthM: scenario.depthM,
                              })
                            }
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
                );
              })}
            </ul>
          )}
        </Panel>
      </div>
    </div>
  );
}
