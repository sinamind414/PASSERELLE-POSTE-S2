import Link from "next/link";
import {
  getCraneZones,
  getNetworkConflicts,
  getReserves,
  getRisks,
  getSupports,
} from "@/lib/analysis";
import { PROJECT, RIZ_DXF_AUDIT, STATUS_LABELS } from "@/lib/analysis-data";
import {
  Field,
  Kpi,
  LevelBadge,
  NetworkBadge,
  Panel,
  PageHeader,
  SupportStatusPill,
} from "@/components/ui";

export const dynamic = "force-dynamic";

const AXES = [
  {
    code: "Axe A",
    title: "Implantation des 15 appuis & interfaces réseaux",
    points: [
      "11/15 appuis en collision planimétrique directe (0,04 m à 1,19 m)",
      "Branche Sud de la Rampe en U (P7–P11) superposée au tracé RGG3 sur 50 m",
      "Branche Nord (P13–P15) superposée au câble HTA 30 kV sur 25 m",
      "Talus S2 à 20,2 % + servitude 42\" Brut sur P1–P2",
    ],
  },
  {
    code: "Axe B",
    title: "Réalisation, démontabilité & exploitation post-EPC",
    points: [
      "Masse de la travée de 38,77 m non fournie (hypothèse 45–70 T)",
      "0/6 zone de grue démontrée ; seule G3 (16,9 m) < repère 26 m",
      "Démontabilité non démontrée (EN 1090-2, 3 délais distincts, DQE)",
      "Garantie 1 an / régime décennal non formalisés (R-09)",
    ],
  },
  {
    code: "Axe C",
    title: "Flux piétons, exposition & coactivité",
    points: [
      "C1 : 24 mois de coactivité bus / engins lourds / piétons",
      "C2 : Rampe en U 65,7 m à 7,6–8,4 % (PMR 4 % → 125 à 150 m requis)",
      "C3 : piétons déviés près des charges suspendues à chaque cycle",
      "Issue unique / ligne de contrôle unique (R-11)",
    ],
  },
];

export default async function HomePage() {
  const [supports, conflicts, reserves, risks, craneZones] = await Promise.all([
    getSupports(),
    getNetworkConflicts(),
    getReserves(),
    getRisks(),
    getCraneZones(),
  ]);

  const statusCounts = supports.reduce<Record<string, number>>((acc, support) => {
    acc[support.status] = (acc[support.status] ?? 0) + 1;
    return acc;
  }, {});

  const collisions = conflicts.filter((c) => c.distanceM < 1.25);
  const criticalRisks = risks.filter((risk) => risk.level === "Critique");
  const openReserves = reserves.filter((r) => r.status !== "levee");
  const beyondReach = craneZones.filter((zone) => zone.porteeM > 26);
  const worstConflicts = [...conflicts]
    .sort((a, b) => a.distanceM - b.distanceM)
    .slice(0, 8);

  const maxDistance = Math.max(...conflicts.map((c) => c.distanceM), 1);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Analyse du dossier technique"
        title="Passerelle piétonne Poste S2 — faisabilité, contraintes souterraines et arbitrage"
        lead={`${PROJECT.owner} · ${PROJECT.contractor} · Marché ${PROJECT.marketAmountMDA} M DA · ${PROJECT.stage}. Analyse conduite du ${PROJECT.analysisPeriod} sur la base du dépôt GitHub (DXF, avis techniques, maquettes Blender 3D, extractions vectorielles).`}
      />

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <Kpi
          label="Appuis analysés"
          value={`${supports.length}`}
          hint="P1 → P15, coupes A–A / B–B"
          tone="sky"
        />
        <Kpi
          label="Collisions < 1,25 m"
          value={`${collisions.length}`}
          hint="dont 0,04 m (P9), 0,20 m (P13), 0,22 m (P14)"
          tone="red"
        />
        <Kpi
          label="Réserves ouvertes"
          value={`${openReserves.length}/${reserves.length}`}
          hint="Registre officiel unifié R-01 → R-12"
          tone="amber"
        />
        <Kpi
          label="Risques critiques"
          value={`${criticalRisks.length}`}
          hint={`${risks.length} scénarios cotés A/B/C`}
          tone="red"
        />
        <Kpi
          label="Zones grue validées"
          value={`0/${craneZones.length}`}
          hint="G1–G6 : portées 16,9 → 56,6 m"
          tone="red"
        />
        <Kpi
          label="Enveloppe 10 ans"
          value="384–530"
          hint="M DA : CAPEX 260 + 20 cycles (indicatif)"
          tone="amber"
        />
      </div>

      <Panel
        title="Alerte HSE prioritaire — exposition du personnel piéton (24 mois + cycles futurs)"
        tag="ALERTE HSE V5.1"
        tone="red"
        subtitle="Rapport démonstratif A + B + C (Réf. RIZ/DT/S2-2026-DEM-01-V2)"
        className="border-red-500/40 bg-red-950/20"
      >
        <p className="text-sm font-medium leading-relaxed text-red-100">
          « {PROJECT.hseAlert} »
        </p>
        <p className="mt-2.5 border-l-2 border-amber-500/60 pl-3 text-[12px] leading-relaxed text-slate-300">
          <span className="mono uppercase tracking-widest text-amber-400">
            Enjeu logistique ZIA Arzew —{" "}
          </span>
          {PROJECT.strategicContext}
        </p>
      </Panel>

      <Panel
        title="Constat principal"
        tag="AVIS DÉFAVORABLE EN L'ÉTAT"
        tone="red"
        subtitle={PROJECT.reference}
      >
        <p className="text-sm leading-relaxed text-slate-200">
          {PROJECT.headline}
        </p>
        <p className="mt-3 rounded border border-red-800/60 bg-red-950/30 p-3 text-[12px] leading-relaxed text-red-100">
          <span className="mono uppercase tracking-widest text-amber-300">
            Additif DXF SONATRACH RIZ ({RIZ_DXF_AUDIT.date}) —{" "}
          </span>
          Le nouveau plan géoréférencé RIZ recense{" "}
          <strong>{RIZ_DXF_AUDIT.totalLayers} calques d&apos;ouvrages souterrains</strong>{" "}
          (dont <strong>{RIZ_DXF_AUDIT.corridorLayers} dans le corridor S2</strong>, tous non
          déplaçables) : 2e pipe 42&quot; GZ3→GL1Z (0,79 m de P12), EAU.30P SEOR, 2×20&quot; UDE
          (0,04 m de P14), Ø 800 Chelef, Ø 900 Fergoug, 5 liaisons 30 kV actives, 21 câbles
          télécom/fibres et réseau anti-incendie — toujours sans profondeur Z certifiée
          ({RIZ_DXF_AUDIT.zZeroCount} à Z = 0, {RIZ_DXF_AUDIT.zAberrantCount} cotes aberrantes).
        </p>
        <p className="mt-3 border-l-2 border-amber-500/60 pl-3 text-[12px] leading-relaxed text-slate-400">
          <span className="mono uppercase tracking-widest text-amber-400">
            Synthèse de clôture —{" "}
          </span>
          {PROJECT.closing}
        </p>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-3">
        {AXES.map((axis) => (
          <Panel
            key={axis.code}
            title={`${axis.code} — ${axis.title}`}
            tag={axis.code}
            tone="slate"
          >
            <ul className="space-y-2">
              {axis.points.map((point) => (
                <li key={point} className="flex gap-2 text-[12px] leading-relaxed text-slate-300">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500/70" />
                  {point}
                </li>
              ))}
            </ul>
          </Panel>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-5">
        <Panel
          className="lg:col-span-2"
          title="Répartition des verdicts d'implantation"
          subtitle="Semelles isolées ≥ 2,50 × 2,50 m sous poteaux 0,75 × 0,75 m"
        >
          <div className="space-y-3">
            {Object.entries(statusCounts).map(([status, count]) => (
              <div key={status}>
                <div className="flex items-center justify-between gap-2">
                  <SupportStatusPill status={status} />
                  <span className="mono text-xs text-slate-300">
                    {count} / {supports.length}
                  </span>
                </div>
                <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className={
                      status === "impossible" || status === "bloque"
                        ? "h-full rounded-full bg-red-500/80"
                        : status === "libre"
                          ? "h-full rounded-full bg-emerald-500/80"
                          : "h-full rounded-full bg-amber-500/80"
                    }
                    style={{
                      width: `${(count / supports.length) * 100}%`,
                    }}
                  />
                </div>
                <p className="mt-1 text-[11px] text-slate-500">
                  {STATUS_LABELS[status] ?? status}
                </p>
              </div>
            ))}
          </div>
        </Panel>

        <Panel
          className="lg:col-span-3"
          title="Interfaces les plus critiques (distance axe poteau → réseau)"
          subtitle="Distances mesurées dans passerelle -Plan Masse2.dxf — présomptions planimétriques (Z = 0,000 m)"
        >
          <div className="space-y-2.5">
            {worstConflicts.map((conflict) => (
              <div key={`${conflict.supportCode}-${conflict.id}`}>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="mono rounded border border-slate-700 bg-slate-800/60 px-1.5 py-0.5 text-[11px] font-semibold text-slate-100">
                    {conflict.supportCode}
                  </span>
                  <NetworkBadge type={conflict.networkType} />
                  <span className="mono text-[11px] text-slate-400">
                    {conflict.distanceM.toFixed(2).replace(".", ",")} m
                  </span>
                  <span className="truncate text-[11px] text-slate-400">
                    {conflict.network}
                  </span>
                </div>
                <div className="mt-1 h-1 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className={
                      conflict.distanceM < 0.3
                        ? "h-full bg-red-500"
                        : conflict.distanceM < 1.25
                          ? "h-full bg-red-500/70"
                          : "h-full bg-amber-500/70"
                    }
                    style={{
                      width: `${Math.max((conflict.distanceM / maxDistance) * 100, 4)}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Panel>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Panel title="Maître d'ouvrage & cadre" tag="MARCHÉ EPC" tone="sky">
          <div className="grid gap-3 sm:grid-cols-2">
            <Field label="Maître d'ouvrage" value={PROJECT.owner} />
            <Field label="Constructeur" value={PROJECT.contractor} />
            <Field label="Site" value={PROJECT.location} />
            <Field label="Stade" value={PROJECT.stage} />
            <Field label="Référence" value={PROJECT.reference} />
            <Field label="Marché" value={`${PROJECT.marketAmountMDA} 000 000 DA`} />
          </div>
        </Panel>

        <Panel
          title="Grutage G1–G6"
          tag="0/6 SÛRE"
          tone="red"
          subtitle="Hypothèse indicative grue mobile 300–400 T, portée repère R = 26 m"
        >
          <ul className="space-y-2">
            {craneZones.map((zone) => (
              <li
                key={zone.code}
                className="flex items-center justify-between gap-2 border-b border-slate-800/60 pb-2 last:border-0 last:pb-0"
              >
                <div className="min-w-0">
                  <p className="mono text-[11px] text-slate-200">
                    {zone.code} — {zone.label}
                  </p>
                  <p className="truncate text-[11px] text-slate-500">{zone.verdict}</p>
                </div>
                <span
                  className={`mono shrink-0 text-xs ${
                    zone.porteeM <= 26 ? "text-emerald-400" : "text-red-400"
                  }`}
                >
                  {zone.porteeM.toFixed(1).replace(".", ",")} m
                </span>
              </li>
            ))}
          </ul>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
            {beyondReach.length}/{craneZones.length} zones au-delà du repère de 26 m. G3
            tient la portée mais impose de fermer la 2×2 voies.
          </p>
          <Link
            href="/levage"
            className="mono mt-2 inline-block text-[11px] text-amber-300 underline decoration-dotted hover:text-amber-200"
          >
            → La passerelle est-elle réalisable ? Analyse du levage
          </Link>
        </Panel>

        <Panel
          title="Réserves les plus structurantes"
          tag="R-01 → R-12"
          tone="amber"
          subtitle="Registre officiel unique — mise à jour possible depuis la page Réserves"
        >
          <ul className="space-y-2">
            {reserves.slice(0, 6).map((reserve) => (
              <li key={reserve.code} className="border-b border-slate-800/60 pb-2 last:border-0 last:pb-0">
                <div className="flex items-center gap-2">
                  <span className="mono text-[11px] font-semibold text-amber-300">
                    {reserve.code}
                  </span>
                  <LevelBadge
                    level={
                      ["R-01", "R-03", "R-04", "R-05"].includes(reserve.code)
                        ? "Critique"
                        : "Majeur"
                    }
                  />
                </div>
                <p className="mt-0.5 text-[12px] leading-snug text-slate-300">
                  {reserve.title}
                </p>
              </li>
            ))}
          </ul>
          <Link
            href="/reserves"
            className="mono mt-3 inline-block text-[11px] text-amber-300 underline decoration-dotted hover:text-amber-200"
          >
            → Ouvrir le registre complet ({reserves.length} réserves)
          </Link>
        </Panel>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { href: "/appuis", title: "Appuis P1–P15", text: "Coupe A–A / B–B, interfaces réseau par appui, filtres et distances." },
          { href: "/risques", title: "Risques & grutage", text: `Matrice 4×4 P×G (${risks.length} scénarios), axes A/B/C et zones G1–G6.` },
          { href: "/scenarios", title: "Scénarios profondeur", text: "Simulateur géotechnique P1–P15 (règle 0 réseau déplaçable, diffusion 2:1)." },
          { href: "/arbitrage", title: "Arbitrage MOA", text: "Conditions S0–S8, points d'arrêt, 5 options comparées, coûts." },
        ].map((card) => (
          <Link key={card.href} href={card.href} className="panel group p-4 transition hover:border-amber-500/50">
            <p className="text-sm font-semibold text-slate-100 group-hover:text-amber-200">
              {card.title}
            </p>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-400">{card.text}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
