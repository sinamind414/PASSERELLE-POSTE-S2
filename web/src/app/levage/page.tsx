import LiftCalculator, { type SavedScenario } from "@/components/lift-calculator";
import { Panel } from "@/components/ui";
import {
  DECISION_STEPS,
  LIFT_LEVERS,
  LIFT_SOURCES,
  LIFT_ZONES,
  NO_REPEAT_OPTIONS,
  PAD_STATUS_LABEL,
  REF_RADIUS_M,
} from "@/lib/levage-data";
import { listScenarios } from "@/lib/levage-store";

export const dynamic = "force-dynamic";

const PAD_TONE = {
  intangible: "border-red-500/50 bg-red-500/10 text-red-300",
  negociable: "border-amber-500/50 bg-amber-500/10 text-amber-300",
  aerien: "border-red-500/50 bg-red-500/10 text-red-300",
};

const FACTS = [
  {
    figure: "4 / 6",
    zones: "G1, G2, G4, G5",
    text: "posent un patin sur le 42\" Brut ou sur le gaz RGG3. La Direction Technique écrit que ces ouvrages ne peuvent être ni déplacés ni modifiés.",
    tone: "text-red-400",
  },
  {
    figure: "1 / 6",
    zones: "G6",
    text: "se trouve sous la ligne HT 60/220 kV, à 56,6 m de la travée : plus du double du rayon repère.",
    tone: "text-red-400",
  },
  {
    figure: "1 / 6",
    zones: "G3",
    text: "tient la portée (16,9 m) mais repose sur le 30 kV (0 m) et le BT (0,5 m), tous deux non déplaçables : exige ponts de charge lourds, visas écrits exploitants et fermeture de la 2×2 voies.",
    tone: "text-amber-400",
  },
];

async function loadScenarios(): Promise<SavedScenario[]> {
  try {
    const rows = await listScenarios();
    return rows.map((row) => ({
      id: row.id,
      label: row.label,
      massT: row.massT,
      segments: row.segments,
      padLoadT: row.padLoadT,
      plateM: row.plateM,
      depthM: row.depthM,
      createdAt: row.createdAt.toISOString(),
    }));
  } catch (error) {
    console.error("[levage] scenarios read failed", error);
    return [];
  }
}

export default async function LevagePage() {
  const scenarios = await loadScenarios();

  return (
    <div className="space-y-6">
      <section className="panel overflow-hidden">
        <div className="grid lg:grid-cols-5">
          <div className="border-b border-slate-800 p-5 sm:p-6 lg:col-span-2 lg:border-b-0 lg:border-r">
            <p className="mono text-[11px] uppercase tracking-[0.2em] text-amber-500/90">
              Faisabilité du levage
            </p>
            <h1 className="mt-2 text-[15px] leading-snug text-slate-300">
              La passerelle est-elle réalisable avec 0 zone de grue validée sur 6 ?
            </h1>
            <p className="mt-4 text-4xl font-semibold leading-tight text-red-400">
              Non, pas en l&apos;état.
            </p>
            <p className="mt-3 text-[14px] leading-relaxed text-slate-200">
              Aucun levage ne peut être autorisé aujourd&apos;hui. Mais « 0/6 » signifie
              qu&apos;aucune zone n&apos;est démontrée sûre, pas que le levage est impossible :
              c&apos;est la formulation que le dossier retient lui-même après relecture.
            </p>
            <p className="mt-3 text-[13px] leading-relaxed text-slate-400">
              Un levage unique peut se rendre faisable, par une seule zone. Ce qui ne
              tient pas, c&apos;est de le répéter à chaque convoi.
            </p>
          </div>
          <ul className="divide-y divide-slate-800 lg:col-span-3">
            {FACTS.map((fact) => (
              <li key={fact.zones} className="flex gap-4 p-5 sm:px-6">
                <p className={`mono w-16 shrink-0 text-2xl font-semibold ${fact.tone}`}>
                  {fact.figure}
                </p>
                <p className="text-[13px] leading-relaxed text-slate-300">
                  <span className="mono font-semibold text-slate-100">{fact.zones}</span>{" "}
                  {fact.text}
                </p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <Panel
        title="Ce qui bloque chaque zone"
        subtitle={`Emprises de 10 × 10 m testées sur le plan de masse. Rayon repère : ${REF_RADIUS_M} m, valeur indicative.`}
      >
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {LIFT_ZONES.map((zone) => (
            <article
              key={zone.code}
              className={`rounded border p-4 ${
                zone.lock === "negociable"
                  ? "border-amber-500/50 bg-amber-500/5"
                  : "border-slate-800 bg-slate-900/40"
              }`}
            >
              <div className="flex items-baseline justify-between gap-2">
                <h3 className="text-[14px] text-slate-100">
                  <span className="mono font-semibold">{zone.code}</span> · {zone.label}
                </h3>
                <p
                  className={`mono shrink-0 text-[14px] font-semibold ${
                    zone.porteeM <= REF_RADIUS_M ? "text-emerald-400" : "text-red-400"
                  }`}
                >
                  {zone.porteeM.toFixed(1).replace(".", ",")} m
                </p>
              </div>
              <p className="mono mt-0.5 text-[11px] text-slate-500">{zone.coords}</p>

              <ul className="mt-3 space-y-1.5">
                {zone.pads.map((pad) => (
                  <li key={pad.network} className="flex flex-wrap items-center gap-x-2 gap-y-1">
                    <span className={`mono rounded border px-1.5 py-0.5 text-[10px] ${PAD_TONE[pad.status]}`}>
                      {PAD_STATUS_LABEL[pad.status]}
                    </span>
                    <span className="text-[12px] text-slate-200">{pad.network}</span>
                    <span className="mono text-[11px] text-slate-500">{pad.distance}</span>
                  </li>
                ))}
              </ul>
              <p className="mt-2 text-[12px] leading-relaxed text-slate-400">{zone.extra}</p>

              <div className="mt-3 border-t border-slate-800 pt-3">
                <p className="text-[12px] leading-relaxed text-slate-200">{zone.reading}</p>
                <p className="mono mt-2 text-[11px] text-slate-500">
                  Rapport d&apos;expertise : {zone.expertVerdict}
                </p>
              </div>
            </article>
          ))}
        </div>
        <p className="mt-3 text-[12px] leading-relaxed text-slate-400">
          Les distances sont mesurées au bord des patins sur le fichier DXF. Le rapport
          d&apos;expertise conclut « impossible » pour les six zones ; la synthèse de
          relecture du 28/11/2026 corrige en « non démontrée ».
        </p>
      </Panel>

      <div>
        <h2 className="text-lg font-semibold text-slate-50">
          Vérifier par le calcul
        </h2>
        <p className="mt-1 max-w-3xl text-[13px] leading-relaxed text-slate-400">
          Deux questions distinctes : la grue atteint-elle la travée, et que reçoit le
          réseau sous le patin. Alléger le colis règle la première, pas la seconde.
        </p>
        <div className="mt-4">
          <LiftCalculator initialScenarios={scenarios} />
        </div>
      </div>

      <Panel
        title="Solution A : rendre un levage faisable"
        subtitle="Cinq leviers, à combiner. Ils valent pour un levage ; aucun ne règle la répétition."
      >
        <div className="grid gap-3 lg:grid-cols-2">
          {LIFT_LEVERS.map((lever) => (
            <article key={lever.code} className="rounded border border-slate-800 bg-slate-900/40 p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <h3 className="text-[14px] font-medium leading-snug text-slate-100">
                  <span className="mono text-amber-300">{lever.code}</span> · {lever.title}
                </h3>
                <span
                  className={`mono shrink-0 rounded border px-2 py-0.5 text-[10px] ${
                    lever.origin === "Dossier"
                      ? "border-sky-500/50 bg-sky-500/10 text-sky-300"
                      : "border-violet-500/50 bg-violet-500/10 text-violet-300"
                  }`}
                >
                  {lever.origin}
                </span>
              </div>
              <p className="mt-2 text-[12px] leading-relaxed text-slate-300">{lever.principle}</p>
              <dl className="mt-3 space-y-2 text-[12px] leading-relaxed">
                <div>
                  <dt className="font-medium text-emerald-300">Ce que cela règle</dt>
                  <dd className="text-slate-300">{lever.solves}</dd>
                </div>
                <div>
                  <dt className="font-medium text-red-300">Ce qui reste</dt>
                  <dd className="text-slate-300">{lever.remains}</dd>
                </div>
                <div>
                  <dt className="font-medium text-slate-400">Préalables</dt>
                  <dd className="text-slate-400">{lever.needs}</dd>
                </div>
              </dl>
            </article>
          ))}
        </div>
        <p className="mt-3 text-[12px] leading-relaxed text-slate-400">
          « Piste à instruire » : proposition d&apos;ingénierie qui ne figure pas au
          dossier, à faire étudier par l&apos;ENCC.
        </p>
      </Panel>

      <Panel
        title="Solution B : ne plus avoir à relever la travée"
        subtitle="Le vrai blocage est la répétition : 7 à 12 jours par cycle, soit 140 à 240 jours cumulés d'opérations sur le corridor pour 20 cycles en dix ans (à décomposer en 3 durées distinctes — Avis V5.1 §6.1)."
      >
        <div className="grid gap-3 lg:grid-cols-3">
          {NO_REPEAT_OPTIONS.map((option) => (
            <article key={option.code} className="rounded border border-slate-800 bg-slate-900/40 p-4">
              <h3 className="text-[14px] font-medium leading-snug text-slate-100">
                <span className="mono text-amber-300">{option.code}</span> · {option.title}
              </h3>
              <p className="mt-2 text-[12px] leading-relaxed text-slate-300">{option.principle}</p>
              <dl className="mt-3 space-y-2 text-[12px] leading-relaxed">
                <div>
                  <dt className="font-medium text-emerald-300">Gain</dt>
                  <dd className="text-slate-300">{option.gain}</dd>
                </div>
                <div>
                  <dt className="font-medium text-red-300">Ce qui reste</dt>
                  <dd className="text-slate-300">{option.remains}</dd>
                </div>
              </dl>
            </article>
          ))}
        </div>
      </Panel>

      <Panel title="Dans quel ordre décider">
        <ol className="space-y-3">
          {DECISION_STEPS.map((step) => (
            <li key={step.code} className="flex gap-4">
              <span className="mono flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-amber-500/60 text-[13px] font-semibold text-amber-300">
                {step.code}
              </span>
              <div className="min-w-0">
                <p className="text-[14px] font-medium text-slate-100">
                  {step.title}
                  <span className="mono ml-2 text-[11px] font-normal text-slate-500">
                    {step.delay}
                  </span>
                </p>
                <p className="mt-1 text-[13px] leading-relaxed text-slate-300">{step.body}</p>
              </div>
            </li>
          ))}
        </ol>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-2">
        <Panel title="Limites de cette analyse">
          <ul className="space-y-2 text-[12px] leading-relaxed text-slate-300">
            <li>
              Les grues ne sont pas le seul verrou. Même avec un levage réglé, 11 appuis
              sur 15 croisent des réseaux actifs : l&apos;implantation doit être reprise.
            </li>
            <li>
              Les profondeurs de réseaux viennent des notes du 28/11/2026. Le dépôt ne
              contient pas de rapport de détection 3D : la condition S1 reste la preuve
              attendue.
            </li>
            <li>
              La masse de la travée, la classe de grue et le rayon de {REF_RADIUS_M} m sont
              des hypothèses du dossier. Les calculs de cette page sont des ordres de
              grandeur et ne remplacent pas l&apos;étude de levage signée.
            </li>
            <li>
              L&apos;arbitrage appartient au Maître d&apos;Ouvrage ; cette page instruit la
              question, elle ne la tranche pas.
            </li>
          </ul>
        </Panel>
        <Panel title="Pièces utilisées">
          <ul className="space-y-1.5 text-[12px] leading-relaxed text-slate-400">
            {LIFT_SOURCES.map((source) => (
              <li key={source}>{source}</li>
            ))}
          </ul>
        </Panel>
      </div>
    </div>
  );
}
