import { getConditions, getCosts, getOptions } from "@/lib/analysis";
import { COSTS, RAMP_GEOMETRY, STOP_POINTS } from "@/lib/analysis-data";
import { Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const PRIORITY_TONE: Record<string, string> = {
  Prioritaire: "border-emerald-500/50 bg-emerald-500/15 text-emerald-300",
  Recommandée: "border-sky-500/50 bg-sky-500/15 text-sky-300",
  Conditionnelle: "border-amber-500/50 bg-amber-500/15 text-amber-300",
  "À instruire": "border-violet-500/50 bg-violet-500/15 text-violet-300",
  Mémoire: "border-slate-600/60 bg-slate-700/25 text-slate-300",
  Écartée: "border-red-500/50 bg-red-500/15 text-red-300",
};

export default async function ArbitragePage() {
  const [conditions, options, costs] = await Promise.all([
    getConditions(),
    getOptions(),
    getCosts(),
  ]);

  const costRows = costs.length > 0 ? costs : COSTS.map((c, i) => ({ ...c, id: i + 1, sortOrder: i }));


  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Arbitrage proposé au MOA"
        title="Conditions suspensives, points d'arrêt et comparatif des cinq variantes"
        lead="Les conditions S0 à S8 ne forment pas une chaîne purement linéaire : la topographie (S2) et la localisation 3D (S1) doivent être menées conjointement, puis les fondations, l'implantation, le levage et les accès ajustés de manière itérative. Le cadre HSE (S8) s'applique dès les reconnaissances terrain, et non seulement en fin d'études."
      />

      <Panel
        title="Conditions suspensives S0 → S8"
        tag="S0 → S8"
        tone="amber"
        subtitle="Séquencement itératif avec responsables, imputation contractuelle, échéances et portes d'arrêt chantier"
      >
        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[900px] border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Cond.</th>
                <th className="py-2 pr-3 font-medium">Éch.</th>
                <th className="py-2 pr-3 font-medium">Contenu et livrable attendu</th>
                <th className="py-2 pr-3 font-medium">Responsable</th>
                <th className="py-2 pr-3 font-medium">Imputation</th>
                <th className="py-2 font-medium">Délai cible</th>
              </tr>
            </thead>
            <tbody>
              {conditions.map((condition) => (
                <tr
                  key={condition.code}
                  className="border-b border-slate-800/50 align-top text-[12px] text-slate-300 hover:bg-slate-800/25"
                >
                  <td className="mono py-2.5 pr-3 text-[12px] font-semibold text-amber-300">
                    {condition.code}
                  </td>
                  <td className="mono py-2.5 pr-3 text-[11px] text-slate-400">
                    {condition.echelon}
                  </td>
                  <td className="py-2.5 pr-3 leading-relaxed">{condition.content}</td>
                  <td className="py-2.5 pr-3 text-[11px] text-slate-400">
                    {condition.responsible}
                  </td>
                  <td className="mono py-2.5 pr-3 text-[11px] text-slate-400">
                    {condition.imputation}
                  </td>
                  <td className="mono py-2.5 text-[11px] text-amber-200">
                    {condition.delay}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <Panel
        title="Points d'arrêt opérationnels de chantier"
        tag="PA-1 → PA-4"
        tone="red"
        subtitle="Portes conditionnelles de contrôle — maintenues tant que les conditions correspondantes ne sont pas levées"
      >
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          {STOP_POINTS.map((point) => (
            <div
              key={point.code}
              className="rounded border border-red-900/60 bg-red-500/5 p-3"
            >
              <p className="mono text-[12px] font-semibold text-red-300">
                {point.code} — {point.title}
              </p>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                {point.content}
              </p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="Comparatif multicritère neutralisé — cinq options d'arbitrage"
        subtitle="Évaluation sur un même niveau de sécurité et de service, pour éviter un choix artificiellement binaire"
      >
        <div className="grid gap-3 lg:grid-cols-2">
          {options.map((option) => (
            <div
              key={option.code}
              className="rounded border border-slate-800 bg-slate-900/40 p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="mono text-[12px] font-semibold text-slate-100">
                  {option.code} — {option.name}
                </p>
                <span
                  className={`mono rounded border px-2 py-0.5 text-[10px] tracking-wider ${
                    PRIORITY_TONE[option.priority] ?? PRIORITY_TONE["Mémoire"]
                  }`}
                >
                  {option.priority}
                </span>
              </div>
              <dl className="mt-3 space-y-2 text-[11px] leading-relaxed">
                <div>
                  <dt className="mono text-[10px] uppercase tracking-widest text-slate-500">
                    Principe technique
                  </dt>
                  <dd className="text-slate-300">{option.principle}</dd>
                </div>
                <div>
                  <dt className="mono text-[10px] uppercase tracking-widest text-emerald-500/80">
                    Avantages potentiels
                  </dt>
                  <dd className="text-emerald-200/90">{option.advantages}</dd>
                </div>
                <div>
                  <dt className="mono text-[10px] uppercase tracking-widest text-red-500/80">
                    Risques résiduels & justifications
                  </dt>
                  <dd className="text-red-200/90">{option.residualRisks}</dd>
                </div>
              </dl>
            </div>
          ))}
        </div>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-5">
        <Panel
          className="lg:col-span-3"
          title="Postes financiers (scénario indicatif à consolider par DQE)"
          tag="DQE REQUIS"
          tone="amber"
        >
          <table className="w-full border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Poste</th>
                <th className="py-2 pr-3 font-medium">Montant (M DA)</th>
                <th className="py-2 font-medium">Hypothèse et réserve</th>
              </tr>
            </thead>
            <tbody>
              {costRows.map((row) => (
                <tr
                  key={row.code}
                  className={`border-b border-slate-800/50 align-top text-[12px] ${
                    row.code === "TOTAL" ? "bg-amber-500/5 text-amber-100" : "text-slate-300"
                  }`}
                >
                  <td className="py-2.5 pr-3 font-medium">{row.label}</td>
                  <td className="mono py-2.5 pr-3 whitespace-nowrap">
                    {row.amountMin === row.amountMax
                      ? `${row.amountMin?.toFixed(0)}`
                      : `${row.amountMin?.toFixed(1).replace(".", ",")} → ${row.amountMax?.toFixed(1).replace(".", ",")}`}
                  </td>
                  <td className="py-2.5 text-[11px] leading-relaxed text-slate-400">
                    {row.hypothesis}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
            Comparativement, l&apos;Option 3 (sécurisation au sol) est chiffrée de 15 à
            35 M DA enveloppe strictement indicative, soit une économie supérieure à
            225 M DA par rapport à la solution passerelle, sous réserve d&apos;une étude
            HSE démontrant l&apos;acceptabilité du risque résiduel véhicule/piéton (C4).
          </p>
        </Panel>

        <Panel
          className="lg:col-span-2"
          title="Contrôle géométrique de la Rampe en U (65,7 m)"
          tag="RÉSERVE R-08"
          tone="red"
          subtitle="Valeurs calculées en supposant les 65,7 m intégralement inclinés — les paliers réduisent encore le dénivelé franchissable"
        >
          <table className="w-full border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Hypothèse</th>
                <th className="py-2 pr-3 font-medium">Dénivelé</th>
                <th className="py-2 font-medium">Longueur inclinée</th>
              </tr>
            </thead>
            <tbody>
              {RAMP_GEOMETRY.map((row) => (
                <tr
                  key={row.code}
                  className="border-b border-slate-800/50 align-top text-[11px] text-slate-300"
                >
                  <td className="py-2.5 pr-3">
                    <p className="mono text-amber-300">{row.code}</p>
                    <p className="text-slate-400">{row.label}</p>
                  </td>
                  <td className="mono py-2.5 pr-3">{row.denivele}</td>
                  <td className="py-2.5 text-slate-400">{row.longueur}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-400">
            {RAMP_GEOMETRY[2].observation} Protocole S6 : comptage terrain sur trois
            relèves complètes (effectifs, horaires, parcours porte-à-porte, distance des
            arrêts de bus) pour calculer le rapport de détour D_passerelle /
            D_traversée actuelle.
          </p>
        </Panel>
      </div>

      <Panel
        title="Synthèse HSE — exposition du piéton sur les trois phases"
        tag="C1 / C2 / C3"
        tone="red"
        subtitle="C1 / C2 / C3 — le principe ALARP interdit de compenser un risque mortel aigu par une moyenne statistique"
      >
        <div className="grid gap-3 md:grid-cols-3">
          <div className="rounded border border-slate-800 bg-slate-900/40 p-3">
            <p className="mono text-[11px] text-red-300">C1 — Pendant les 24 mois de réalisation</p>
            <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
              Plus de 2 190 pics de relève : agents à pied et bus du personnel cohabitent
              avec des terrassements lourds, des camions et des grues devant le Poste S2
              (angles morts, relèves de nuit, traversées improvisées, blocage des
              évacuations).
            </p>
          </div>
          <div className="rounded border border-slate-800 bg-slate-900/40 p-3">
            <p className="mono text-[11px] text-amber-300">C2 — Pendant l&apos;exploitation normale</p>
            <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
              Rampe en U de 65,7 m à 7,6–8,4 %, exposition au vent côtier et pannes
              d&apos;ascenseur : une partie du personnel pressé contourne l&apos;ouvrage et
              traverse la 2×2 voies hors dispositif sécurisé.
            </p>
          </div>
          <div className="rounded border border-slate-800 bg-slate-900/40 p-3">
            <p className="mono text-[11px] text-red-300">C3 — Pendant chaque démontage / remontage</p>
            <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
              À chaque passage de convoi de 14 m, la passerelle disparaît plusieurs
              jours : les piétons traversent au sol à proximité immédiate de grues
              300–400 T et de charges suspendues.
            </p>
          </div>
        </div>
        <p className="mt-3 text-[11px] leading-relaxed text-slate-400">
          Un scénario de 20 cycles sur 10 ans représenterait 140 à 240 jours cumulés
          d&apos;opérations sur le corridor. Le critère décisif de démontabilité est que le
          délai garanti de libération du corridor (mobilisation, autorisations,
          consignations incluses) reste inférieur ou égal au délai accepté par
          l&apos;Exploitation — la norme EN 1090-2 imposant par ailleurs la mise au rebut
          de tout boulon HR précontraint desserré.
        </p>
      </Panel>
    </div>
  );
}
