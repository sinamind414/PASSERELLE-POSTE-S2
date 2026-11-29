import DepthScenarios, { type SavedDepthScenario } from "@/components/depth-scenarios";
import { Panel } from "@/components/ui";
import { FAMILIES, MODEL_ASSUMPTIONS, type Family } from "@/lib/depth-model";
import { listDepthScenarios } from "@/lib/depth-store";

export const dynamic = "force-dynamic";

const DEEPENING = [
  {
    depth: "−0,8 à −1,3 m",
    families: "BT, HTA 30 kV, fibre optique (non déplaçables)",
    reading:
      "Ces réseaux sont plus hauts que le fond de fouille : c'est la géométrie qui tranche. P5, P6 et P13–P15 restent bloqués sans possibilité de dévoiement.",
  },
  {
    depth: "−1,2 à −2,2 m",
    families: "42\" Brut, gaz RGG3, EAU-DRE, EAU-UDE RIZ (non déplaçables)",
    reading:
      "C'est la tranche de fondation. Le réseau est dans la fouille ou juste dessous : P1 et P7–P12 restent bloqués ; P2 reste soumis à accord écrit de l'exploitant 42\".",
  },
  {
    depth: "−3,5 m et au-delà",
    families: "Hypothèse optimiste (hors norme VRD)",
    reading:
      "La semelle ne coupe plus le réseau, mais lui transmet encore sa charge et scelle son accès maintenance. Les 11 appuis en collision directe (P5–P15) restent bloqués à toute profondeur.",
  },
];

const SOURCES = [
  "Coupes A–A et B–B de la pré-analyse longitudinale (dossier) — distances axe poteau → réseau",
  "Rapport d'implantation — bilan semelle par semelle P1 à P15",
  "Avis technique préventif V5.1 §1.1, §4 et R-01 à R-12",
  "Note de position POS-01 (28/11/2026) — profondeurs −0,80 à −2,20 m et diffusion 2:1",
  "Fiche FON-01 / Revue du 11/12/2026 — semelles 2,8 à 3,6 m, fouille blindée 4,5 m, matrice par profondeur",
  "Contrainte impérative d'exploitation ZIA Arzew — aucun des 12 réseaux enterrés actifs n'est déplaçable",
];

async function loadScenarios(): Promise<SavedDepthScenario[]> {
  try {
    const rows = await listDepthScenarios();
    return rows.map((row) => ({
      id: row.id,
      label: row.label,
      beta: row.beta,
      zFond: row.zFond,
      chargeT: row.chargeT,
      seuilKpa: row.seuilKpa,
      marge: row.marge,
      depths: row.depths,
      okCount: row.okCount,
      blockedCount: row.blockedCount,
      createdAt: row.createdAt.toISOString(),
    }));
  } catch (error) {
    console.error("[scenarios] lecture impossible", error);
    return [];
  }
}

export default async function ScenariosPage() {
  const scenarios = await loadScenarios();
  const families = Object.keys(FAMILIES) as Family[];

  return (
    <div className="space-y-6">
      <section className="panel p-5 sm:p-6">
        <p className="mono text-[11px] uppercase tracking-[0.2em] text-amber-500/90">
          Scénarios de profondeur des réseaux — Contrainte « 0 réseau déplaçable »
        </p>
        <h1 className="mt-2 text-2xl font-semibold text-slate-50 sm:text-3xl">
          Aucune profondeur ne débloque les 11 appuis en collision directe
        </h1>
        <p className="mt-3 max-w-4xl text-[13px] leading-relaxed text-slate-300">
          Le simulateur compare, appui par appui, la distance mesurée sur le plan à
          l&apos;enveloppe continue fouille blindée / bulbe de diffusion 2:1. Aucun des
          12 réseaux enterrés actifs n&apos;étant déplaçable, toute superposition directe
          (P5 à P15) reste définitivement bloquée quelle que soit la profondeur testée.
        </p>
        <p className="mt-2 max-w-4xl text-[13px] leading-relaxed text-slate-400">
          Seul P4 (hors réseau tracé à plus de 8 m) reste potentiellement faisable après
          sondage manuel (PA-1). Le raccord continu entre la largeur de fouille et le
          bulbe 2:1 garantit une réponse monotone sur P1 (42&quot; Brut à 3,20 m).
        </p>
        <div className="mt-4 grid gap-3 md:grid-cols-3">
          {DEEPENING.map((item) => (
            <div key={item.depth} className="rounded border border-slate-800 bg-slate-900/40 p-3">
              <p className="mono text-[12px] text-amber-300">{item.depth}</p>
              <p className="mt-0.5 text-[11px] text-slate-400">{item.families}</p>
              <p className="mt-2 text-[12px] leading-relaxed text-slate-300">{item.reading}</p>
            </div>
          ))}
        </div>
      </section>

      <DepthScenarios initialScenarios={scenarios} />

      <div className="grid gap-4 lg:grid-cols-2">
        <Panel
          title="Nature des ouvrages (0 réseau déplaçable)"
          tag="INTANGIBLES"
          tone="red"
          subtitle="Tous les réseaux enterrés actifs sont non déplaçables et exigent un visa écrit exploitant"
        >
          <ul className="space-y-2">
            {families.map((family) => {
              const info = FAMILIES[family];
              return (
                <li key={family} className="rounded border border-slate-800 bg-slate-900/40 p-3">
                  <div className="flex flex-wrap items-baseline justify-between gap-2">
                    <p className="text-[12px] text-slate-100">{info.label}</p>
                    <span
                      className={`mono rounded border px-2 py-0.5 text-[10px] ${
                        info.nature === "intangible"
                          ? "border-red-500/50 bg-red-500/10 text-red-300"
                          : "border-slate-600/60 bg-slate-700/25 text-slate-300"
                      }`}
                    >
                      {info.nature === "intangible" ? "Non déplaçable" : "Hors profondeur"}
                    </span>
                  </div>
                  <p className="mt-1 text-[11px] leading-relaxed text-slate-400">{info.note}</p>
                </li>
              );
            })}
          </ul>
        </Panel>

        <Panel
          title="Ce que le simulateur suppose"
          tag="MODÈLE 2:1"
          tone="amber"
        >
          <ul className="space-y-2">
            {MODEL_ASSUMPTIONS.map((item) => (
              <li key={item.slice(0, 40)} className="flex gap-2 text-[12px] leading-relaxed text-slate-300">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500/70" />
                {item}
              </li>
            ))}
          </ul>
          <p className="mt-3 rounded border border-amber-800/50 bg-amber-500/5 p-3 text-[11px] leading-relaxed text-amber-200">
            Un modèle d&apos;instruction, pas une étude d&apos;exécution. Les profondeurs
            réelles relèvent de la détection 3D et des sondages (condition S1), les
            portances de la géotechnique (S4). Aucun résultat ici ne vaut visa BPE, et
            l&apos;arbitrage reste au Maître d&apos;Ouvrage.
          </p>
        </Panel>
      </div>

      <Panel title="Pièces utilisées" tag="SOURCES" tone="slate">
        <ul className="space-y-1.5 text-[12px] leading-relaxed text-slate-400">
          {SOURCES.map((source) => (
            <li key={source}>{source}</li>
          ))}
        </ul>
      </Panel>
    </div>
  );
}
