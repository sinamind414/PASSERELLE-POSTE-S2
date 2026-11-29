import { getProfilePoints } from "@/lib/analysis";
import { Field, Kpi, Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const WIDTH = 960;
const HEIGHT = 320;
const PAD = { top: 18, right: 56, bottom: 34, left: 56 };

function scale(value: number, min: number, max: number, from: number, to: number) {
  if (max === min) return (from + to) / 2;
  return from + ((value - min) / (max - min)) * (to - from);
}

function buildPath(
  points: { distanceM: number; value: number }[],
  xMin: number,
  xMax: number,
  yMin: number,
  yMax: number,
) {
  return points
    .map((point, index) => {
      const x = scale(point.distanceM, xMin, xMax, PAD.left, WIDTH - PAD.right);
      const y = scale(point.value, yMin, yMax, HEIGHT - PAD.bottom, PAD.top);
      return `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

export default async function ProfilPage() {
  const points = await getProfilePoints();

  const distances = points.map((p) => p.distanceM);
  const xMin = Math.min(...distances, 0);
  const xMax = Math.max(...distances, 1);
  const altitudes = points.flatMap((p) => [p.zSol, p.zTablier]);
  const yMin = Math.floor(Math.min(...altitudes)) - 1;
  const yMax = Math.ceil(Math.max(...altitudes)) + 1;
  const gardeMax = Math.max(...points.map((p) => p.gardeM));
  const gardeMin = Math.min(...points.map((p) => p.gardeM));

  const solPath = buildPath(
    points.map((p) => ({ distanceM: p.distanceM, value: p.zSol })),
    xMin,
    xMax,
    yMin,
    yMax,
  );
  const tablierPath = buildPath(
    points.map((p) => ({ distanceM: p.distanceM, value: p.zTablier })),
    xMin,
    xMax,
    yMin,
    yMax,
  );

  const altitudeTicks = Array.from(
    { length: 6 },
    (_, index) => yMin + ((yMax - yMin) / 5) * index,
  );
  const distanceTicks = Array.from(
    { length: Math.min(9, Math.max(5, Math.round(xMax / 10))) },
    (_, index) => (xMax / (Math.min(9, Math.max(5, Math.round(xMax / 10))) - 1)) * index,
  );

  const closedArea = `${tablierPath} L${scale(xMax, xMin, xMax, PAD.left, WIDTH - PAD.right).toFixed(1)},${(HEIGHT - PAD.bottom).toFixed(1)} L${scale(xMin, xMin, xMax, PAD.left, WIDTH - PAD.right).toFixed(1)},${(HEIGHT - PAD.bottom).toFixed(1)} Z`;

  const gardeBars = points.map((point) => {
    const x = scale(point.distanceM, xMin, xMax, PAD.left, WIDTH - PAD.right);
    const barHeight = scale(point.gardeM, 0, gardeMax, 0, HEIGHT - PAD.top - PAD.bottom);
    return { x, barHeight, value: point.gardeM };
  });

  const minGardePoint = points.reduce(
    (best, point) => (point.gardeM < best.gardeM ? point : best),
    points[0],
  );
  const maxGardePoint = points.reduce(
    (best, point) => (point.gardeM > best.gardeM ? point : best),
    points[0],
  );

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Coupe altimétrique"
        title="Profil en long continu — terrain naturel, tablier et garde au sol"
        lead="Série de 300 points extraite du dossier (profil_en_long_continu.csv), échantillonnée ici à 101 points pour l'affichage. Le fichier porte l'abscisse curviligne, les coordonnées absolues du levé, l'altitude du terrain naturel, celle du tablier et la garde au sol résultante."
      />

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <Kpi label="Développement" value={`${xMax.toFixed(0)} m`} tone="sky" hint="abscisse curviligne max" />
        <Kpi label="Points levés" value={`${points.length}`} hint="échantillon de 300 points" />
        <Kpi label="Terrain naturel" value={`${Math.min(...altitudes).toFixed(2)} → ${Math.max(...points.map((p) => p.zSol)).toFixed(2)} m`} tone="slate" hint="Z sol" />
        <Kpi label="Tablier" value={`${Math.min(...points.map((p) => p.zTablier)).toFixed(2)} → ${Math.max(...points.map((p) => p.zTablier)).toFixed(2)} m`} tone="amber" hint="Z tablier" />
        <Kpi label="Garde au sol min" value={`${gardeMin.toFixed(2)} m`} tone="red" hint={`à ${minGardePoint?.distanceM.toFixed(1)} m`} />
        <Kpi label="Garde au sol max" value={`${gardeMax.toFixed(2)} m`} tone="emerald" hint={`à ${maxGardePoint?.distanceM.toFixed(1)} m`} />
      </div>

      <Panel
        title="Profil terrain naturel / tablier"
        tag="CSV 300 PTS"
        tone="sky"
        subtitle="Z sol (bleu) et Z tablier (ambre) — aire remplie entre le tablier et la base du levé"
      >
        <svg
          viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
          className="h-auto w-full"
          role="img"
          aria-label="Profil en long du terrain naturel et du tablier"
        >
          {altitudeTicks.map((tick) => (
            <g key={`alt-${tick}`}>
              <line
                x1={PAD.left}
                x2={WIDTH - PAD.right}
                y1={scale(tick, yMin, yMax, HEIGHT - PAD.bottom, PAD.top)}
                y2={scale(tick, yMin, yMax, HEIGHT - PAD.bottom, PAD.top)}
                stroke="rgba(148,163,184,0.14)"
                strokeWidth={1}
              />
              <text
                x={PAD.left - 8}
                y={scale(tick, yMin, yMax, HEIGHT - PAD.bottom, PAD.top) + 3}
                textAnchor="end"
                className="mono"
                fontSize={10}
                fill="rgba(148,163,184,0.75)"
              >
                {tick.toFixed(1)}
              </text>
            </g>
          ))}
          {distanceTicks.map((tick) => (
            <g key={`dist-${tick}`}>
              <line
                x1={scale(tick, xMin, xMax, PAD.left, WIDTH - PAD.right)}
                x2={scale(tick, xMin, xMax, PAD.left, WIDTH - PAD.right)}
                y1={PAD.top}
                y2={HEIGHT - PAD.bottom}
                stroke="rgba(148,163,184,0.08)"
                strokeWidth={1}
              />
              <text
                x={scale(tick, xMin, xMax, PAD.left, WIDTH - PAD.right)}
                y={HEIGHT - PAD.bottom + 16}
                textAnchor="middle"
                className="mono"
                fontSize={10}
                fill="rgba(148,163,184,0.7)"
              >
                {tick.toFixed(0)} m
              </text>
            </g>
          ))}

          <path d={closedArea} fill="rgba(245,158,11,0.10)" />
          <path d={solPath} fill="none" stroke="#38bdf8" strokeWidth={2} />
          <path d={tablierPath} fill="none" stroke="#f59e0b" strokeWidth={2} />

          <text x={PAD.left} y={12} className="mono" fontSize={10} fill="rgba(148,163,184,0.8)">
            altitude (m)
          </text>
          <text
            x={WIDTH - PAD.right}
            y={12}
            textAnchor="end"
            className="mono"
            fontSize={10}
            fill="rgba(148,163,184,0.8)"
          >
            abscisse curviligne (m)
          </text>
          <text x={PAD.left + 8} y={PAD.top + 14} className="mono" fontSize={10} fill="#38bdf8">
            Z terrain naturel
          </text>
          <text x={PAD.left + 8} y={PAD.top + 28} className="mono" fontSize={10} fill="#f59e0b">
            Z tablier
          </text>
        </svg>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-3">
        <Panel
          className="lg:col-span-2"
          title="Garde au sol disponible (série CSV)"
          tag="PROFIL INCLINÉ"
          tone="amber"
          subtitle="Hauteur libre sous tablier issue du levé — comparée au gabarit de convoi de 14,00 m annoncé"
        >
          <svg
            viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
            className="h-auto w-full"
            role="img"
            aria-label="Garde au sol le long du profil"
          >
            <line
              x1={PAD.left}
              x2={WIDTH - PAD.right}
              y1={HEIGHT - PAD.bottom}
              y2={HEIGHT - PAD.bottom}
              stroke="rgba(148,163,184,0.3)"
            />
            {[2, 4, 6, 8].map((tick) => (
              <g key={`garde-${tick}`}>
                <line
                  x1={PAD.left}
                  x2={WIDTH - PAD.right}
                  y1={HEIGHT - PAD.bottom - scale(tick, 0, gardeMax, 0, HEIGHT - PAD.top - PAD.bottom)}
                  y2={HEIGHT - PAD.bottom - scale(tick, 0, gardeMax, 0, HEIGHT - PAD.top - PAD.bottom)}
                  stroke="rgba(148,163,184,0.12)"
                />
                <text
                  x={PAD.left - 8}
                  y={
                    HEIGHT -
                    PAD.bottom -
                    scale(tick, 0, gardeMax, 0, HEIGHT - PAD.top - PAD.bottom) +
                    3
                  }
                  textAnchor="end"
                  className="mono"
                  fontSize={10}
                  fill="rgba(148,163,184,0.7)"
                >
                  {tick.toFixed(0)} m
                </text>
              </g>
            ))}
            {gardeBars.map((bar, index) => (
              <rect
                key={`bar-${index}`}
                x={bar.x - 3}
                y={HEIGHT - PAD.bottom - bar.barHeight}
                width={6}
                height={bar.barHeight}
                rx={1}
                fill={
                  bar.value < 4.5
                    ? "rgba(239,68,68,0.85)"
                    : bar.value < 7
                      ? "rgba(245,158,11,0.85)"
                      : "rgba(16,185,129,0.85)"
                }
              />
            ))}
            <text
              x={PAD.left}
              y={HEIGHT - PAD.bottom + 16}
              className="mono"
              fontSize={10}
              fill="rgba(148,163,184,0.7)"
            >
              0 m
            </text>
            <text
              x={WIDTH - PAD.right}
              y={HEIGHT - PAD.bottom + 16}
              textAnchor="end"
              className="mono"
              fontSize={10}
              fill="rgba(148,163,184,0.7)"
            >
              {xMax.toFixed(0)} m
            </text>
          </svg>
        </Panel>

        <Panel title="Précaution de lecture — Profil CSV vs 2×2 voies" tag="VIGILANCE R-07" tone="red">
          <div className="space-y-3">
            <p className="rounded border border-amber-700/50 bg-amber-500/10 p-2.5 text-[11px] leading-relaxed text-amber-200">
              <strong>Distinction indispensable en séance :</strong> ce fichier CSV
              (84,0 m, tablier descendant de +27,20 m à +22,21 m) représente une coupe
              inclinée d&apos;axe/rampe et <strong>ne doit pas être confondu</strong>{" "}
              avec le tirant d&apos;air libre de la travée horizontale au-dessus de la
              chaussée 2×2 voies (<strong>4,40 à 4,80 m</strong> dans l&apos;Avis V5.1,
              soit un déficit de <strong>9,20 à 9,60 m</strong> face au gabarit de
              convoi de 14,00 m).
            </p>
            <p className="text-[12px] leading-relaxed text-slate-300">
              Sur cette série CSV continue, la garde culmine à{" "}
              <span className="mono text-emerald-300">
                {gardeMax.toFixed(2).replace(".", ",")} m
              </span>{" "}
              en tête et descend à{" "}
              <span className="mono text-red-300">
                {gardeMin.toFixed(2).replace(".", ",")} m
              </span>{" "}
              en pied de rampe. La réconciliation altimétrique unique (F1/F2) et le
              levé du tronçon de ~48–60 m sur la 2×2 voies demeurent exigés avant
              études BPE (réserve R-07 / condition S2).
            </p>
            <div className="grid gap-3">
              <Field
                label="Référence de départ"
                value={`X ${points[0]?.xAbs.toFixed(2)} / Y ${points[0]?.yAbs.toFixed(2)} (m)`}
              />
              <Field
                label="Extrémité"
                value={`X ${points[points.length - 1]?.xAbs.toFixed(2)} / Y ${points[points.length - 1]?.yAbs.toFixed(2)} (m)`}
              />
              <Field
                label="Dénivelé terrain"
                value={`${(Math.max(...points.map((p) => p.zSol)) - Math.min(...points.map((p) => p.zSol))).toFixed(2).replace(".", ",")} m`}
              />
            </div>
          </div>
        </Panel>
      </div>

      <Panel
        title="Données brutes (échantillon)"
        subtitle={`${points.length} points — extrait des 300 lignes du fichier CSV source`}
      >
        <div className="scroll-thin max-h-80 overflow-auto">
          <table className="w-full min-w-[640px] border-collapse text-left">
            <thead className="sticky top-0 bg-slate-900/95">
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">s</th>
                <th className="py-2 pr-3 font-medium">distance (m)</th>
                <th className="py-2 pr-3 font-medium">X absolu</th>
                <th className="py-2 pr-3 font-medium">Y absolu</th>
                <th className="py-2 pr-3 font-medium">Z sol (m)</th>
                <th className="py-2 pr-3 font-medium">Z tablier (m)</th>
                <th className="py-2 font-medium">garde (m)</th>
              </tr>
            </thead>
            <tbody>
              {points.map((point) => (
                <tr
                  key={point.seq}
                  className="mono border-b border-slate-800/40 text-[11px] text-slate-300"
                >
                  <td className="py-1.5 pr-3">{point.seq}</td>
                  <td className="py-1.5 pr-3">{point.distanceM.toFixed(2)}</td>
                  <td className="py-1.5 pr-3">{point.xAbs.toFixed(2)}</td>
                  <td className="py-1.5 pr-3">{point.yAbs.toFixed(2)}</td>
                  <td className="py-1.5 pr-3">{point.zSol.toFixed(2)}</td>
                  <td className="py-1.5 pr-3 text-amber-300">{point.zTablier.toFixed(2)}</td>
                  <td
                    className={`py-1.5 ${
                      point.gardeM < 4.5
                        ? "text-red-400"
                        : point.gardeM < 7
                          ? "text-amber-400"
                          : "text-emerald-400"
                    }`}
                  >
                    {point.gardeM.toFixed(2)}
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
