import { getCraneZones, getRisks } from "@/lib/analysis";
import { Field, LevelBadge, Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const GRAVITY_LABELS = ["1 — Mineur", "2 — Significatif", "3 — Sérieux", "4 — Majeur / mortel", "5 — Catastrophique"];
const PROBABILITY_LABELS = ["1 — Improbable", "2 — Possible", "3 — Occasionnel", "4 — Probable", "5 — Fréquent"];

function cellTone(score: number) {
  if (score >= 12) return "border-red-500/40 bg-red-500/20 text-red-200";
  if (score >= 6) return "border-amber-500/40 bg-amber-500/15 text-amber-200";
  if (score >= 3) return "border-sky-500/30 bg-sky-500/10 text-sky-200";
  return "border-slate-700/60 bg-slate-800/40 text-slate-300";
}

export default async function RisquesPage() {
  const [risks, craneZones] = await Promise.all([getRisks(), getCraneZones()]);

  const scored = risks.filter((risk) => risk.probability && risk.gravity);
  const toQualify = risks.filter((risk) => !risk.probability || !risk.gravity);

  const matrix: Record<string, typeof risks> = {};
  for (const risk of scored) {
    const key = `${risk.gravity}-${risk.probability}`;
    const list = matrix[key] ?? [];
    list.push(risk);
    matrix[key] = list;
  }

  const axes = ["A", "B", "C", "Doc"];
  const byAxis = axes.map((axis) => {
    const list = risks.filter((risk) => risk.axis === axis);
    return {
      axis,
      label: list[0]?.axisLabel ?? axis,
      count: list.length,
      critical: list.filter((risk) => risk.level === "Critique").length,
      score: list.reduce((sum, risk) => sum + (risk.score ?? 0), 0),
    };
  });

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Registre préliminaire des risques"
        title="Matrice P × G, axes A / B / C et zones de grutage G1–G6"
        lead="Priorisation préliminaire d'instruction, à recoter formellement avec la HSE sur scénarios détaillés et barrières identifiées. Les scénarios « G4 potentiel » restent à coter en probabilité faute de données (tension réelle de la ligne HT, exigence S0 du gabarit 14 m)."
      />

      <div className="grid gap-4 lg:grid-cols-5">
        <Panel
          className="lg:col-span-3"
          title="Matrice de cotation P × G"
          subtitle="Probabilité (P) en abscisse de la légende verticale, gravité (G) en abscisse horizontale — score = P × G"
        >
          <div className="scroll-thin overflow-x-auto">
            <table className="w-full min-w-[560px] border-collapse">
              <thead>
                <tr>
                  <th className="mono w-32 border border-slate-800/70 bg-slate-900/60 px-2 py-1 text-[9px] uppercase tracking-wider text-slate-500">
                    P \ G
                  </th>
                  {GRAVITY_LABELS.map((label, index) => (
                    <th
                      key={label}
                      className="mono border border-slate-800/70 bg-slate-900/60 px-2 py-1 text-[9px] font-normal text-slate-400"
                    >
                      G{index + 1}
                      <span className="block text-[8px] text-slate-600">
                        {label.split(" — ")[1]}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[5, 4, 3, 2, 1].map((probability) => (
                  <tr key={probability}>
                    <td className="mono border border-slate-800/70 bg-slate-900/60 px-2 py-1 text-[9px] text-slate-400">
                      P{probability}
                      <span className="block text-[8px] text-slate-600">
                        {PROBABILITY_LABELS[probability - 1].split(" — ")[1]}
                      </span>
                    </td>
                    {[1, 2, 3, 4, 5].map((gravity) => {
                      const list = matrix[`${gravity}-${probability}`] ?? [];
                      const score = probability * gravity;
                      return (
                        <td
                          key={`${gravity}-${probability}`}
                          className={`border border-slate-800/70 px-2 py-2 align-top ${cellTone(score)} ${
                            list.length === 0 ? "opacity-40" : ""
                          }`}
                        >
                          <span className="mono block text-[9px] opacity-70">
                            {score}
                          </span>
                          {list.map((risk) => (
                            <span
                              key={risk.code}
                              className="mono mr-1 inline-block rounded bg-black/30 px-1 text-[10px] font-semibold"
                            >
                              {risk.code}
                            </span>
                          ))}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-3 flex flex-wrap gap-3 text-[10px] text-slate-400">
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-sm bg-red-500/60" /> Critique (≥ 12)
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-sm bg-amber-500/60" /> Majeur (6–11)
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-sm bg-sky-500/60" /> Modéré (3–5)
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-sm bg-slate-600" /> Faible (&lt; 3)
            </span>
          </div>
        </Panel>

        <div className="space-y-4 lg:col-span-2">
          <Panel title="Charge de risque par axe" subtitle="Somme des scores cotés">
            <div className="space-y-3">
              {byAxis.map((axis) => (
                <div key={axis.axis}>
                  <div className="flex items-baseline justify-between">
                    <p className="mono text-[11px] text-slate-300">
                      {axis.axis} — {axis.label}
                    </p>
                    <p className="mono text-[11px] text-slate-400">
                      {axis.count} scénarios · {axis.critical} critiques
                    </p>
                  </div>
                  <div className="mt-1 h-2 w-full overflow-hidden rounded-full bg-slate-800">
                    <div
                      className={`h-full rounded-full ${
                        axis.critical > 0 ? "bg-red-500/80" : "bg-amber-500/70"
                      }`}
                      style={{
                        width: `${Math.min((axis.score / 40) * 100, 100)}%`,
                      }}
                    />
                  </div>
                  <p className="mono mt-0.5 text-[10px] text-slate-500">
                    score cumulé {axis.score}
                  </p>
                </div>
              ))}
            </div>
          </Panel>

          <Panel
            title="Scénarios à recoter (G4 potentiel)"
            tag="red"
            subtitle="Probabilité non coter faute de données"
          >
            <ul className="space-y-2">
              {toQualify.map((risk) => (
                <li key={risk.code} className="border-b border-slate-800/60 pb-2 last:border-0 last:pb-0">
                  <div className="flex items-center gap-2">
                    <span className="mono text-[11px] font-semibold text-red-300">
                      {risk.code}
                    </span>
                    <LevelBadge level={risk.level} />
                    {risk.linkedReserve && (
                      <span className="mono text-[10px] text-amber-300">
                        {risk.linkedReserve}
                      </span>
                    )}
                  </div>
                  <p className="mt-0.5 text-[11px] leading-relaxed text-slate-400">
                    {risk.description}
                  </p>
                </li>
              ))}
            </ul>
          </Panel>
        </div>
      </div>

      <Panel
        title="Axe A — grutage G1 à G6 : synthèse des emprises examinées"
        tag="red"
        subtitle="Hypothèse indicative grue mobile 300–400 T (emprise 10 × 10 m, réactions 80–120 T/patin, portée repère R = 26 m)"
      >
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {craneZones.map((zone) => (
            <div key={zone.code} className="rounded border border-slate-800 bg-slate-900/40 p-3">
              <div className="flex items-baseline justify-between gap-2">
                <p className="mono text-[12px] text-slate-100">
                  {zone.code} — {zone.label}
                </p>
                <span
                  className={`mono text-[13px] font-semibold ${
                    zone.porteeM <= 26 ? "text-emerald-400" : "text-red-400"
                  }`}
                >
                  R = {zone.porteeM.toFixed(1).replace(".", ",")} m
                </span>
              </div>
              <p className="mono mt-1 text-[10px] text-slate-500">{zone.coords}</p>
              <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                <div
                  className={`h-full rounded-full ${zone.porteeM <= 26 ? "bg-emerald-500/80" : "bg-red-500/80"}`}
                  style={{ width: `${Math.min((zone.porteeM / 60) * 100, 100)}%` }}
                />
              </div>
              <p className="mt-2 text-[11px] leading-relaxed text-slate-400">
                {zone.constraints}
              </p>
              <p className="mono mt-2 rounded border border-slate-700/70 bg-slate-800/40 px-2 py-1 text-[10px] text-amber-300">
                {zone.verdict}
              </p>
            </div>
          ))}
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <Field
            label="Masse de la travée"
            value="Non remise par l'ENCC — hypothèse 45 à 70 T avec habillages pour 38,77 m"
          />
          <Field
            label="Capacité réelle"
            value="Dépend de l'abaque constructeur (flèche, contrepoids, secteur) : étude de levage complète et signée exigée"
          />
          <Field
            label="Conséquence"
            value="Seule G3 (16,9 m) respecte le rayon de 26 m → tout levage réaliste impose la fermeture de la 2×2 voies"
          />
        </div>
      </Panel>

      <Panel
        title="Registre détaillé des scénarios"
        subtitle={`${risks.length} scénarios documentaires et opérationnels`}
      >
        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[820px] border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">ID</th>
                <th className="py-2 pr-3 font-medium">Axe</th>
                <th className="py-2 pr-3 font-medium">Description</th>
                <th className="py-2 pr-3 font-medium">P</th>
                <th className="py-2 pr-3 font-medium">G</th>
                <th className="py-2 pr-3 font-medium">C</th>
                <th className="py-2 pr-3 font-medium">Niveau</th>
                <th className="py-2 font-medium">Réserve</th>
              </tr>
            </thead>
            <tbody>
              {risks.map((risk) => (
                <tr
                  key={risk.code}
                  className="border-b border-slate-800/50 align-top text-[12px] text-slate-300 hover:bg-slate-800/25"
                >
                  <td className="mono py-2 pr-3 text-[11px] text-slate-100">{risk.code}</td>
                  <td className="mono py-2 pr-3 text-[10px] text-slate-400">{risk.axis}</td>
                  <td className="py-2 pr-3 leading-relaxed">{risk.description}</td>
                  <td className="mono py-2 pr-3 text-[11px]">
                    {risk.probability ?? "—"}
                  </td>
                  <td className="mono py-2 pr-3 text-[11px]">{risk.gravity ?? "—"}</td>
                  <td className="mono py-2 pr-3 text-[11px]">{risk.score ?? "—"}</td>
                  <td className="py-2 pr-3">
                    <LevelBadge level={risk.level} />
                  </td>
                  <td className="mono py-2 text-[10px] text-amber-300">
                    {risk.linkedReserve ?? "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>
    </div>
  );
}
