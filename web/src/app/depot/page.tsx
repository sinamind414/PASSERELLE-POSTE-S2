import { getRepoAssets } from "@/lib/analysis";
import {
  GEOREF,
  RECALAGE,
  REPO_ASSETS,
  RIZ_DXF_AUDIT,
  TOPO_COMPARISON,
} from "@/lib/analysis-data";
import { Field, Kpi, Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const METHOD = [
  {
    step: "1",
    title: "Extraction CAO (DXF)",
    body: "parse_dxf.py / parse_dxf_ascii.py / inspect_dxf.py / extract_passerelle.py relèvent les entités du plan de masse : 15 axes d'appuis, poteaux béton carrés (POTEAU_BÉTON_-_CARRÉ_-_75A → 750), 12 calques réseaux, 1 288 positions de garde-corps, 62 arbres. Les distances « axe poteau → réseau » alimentent l'analyse planimétrique.",
  },
  {
    step: "2",
    title: "Coupe longitudinale & calcul des conflits",
    body: "La coupe développée A–A / B–B croise les emprises de semelles (demi-largeur 1,25 à 1,80 m, cône de diffusion 45°) avec les tracés réseaux : 11 collisions directes de 0,04 m à 1,19 m sont quantifiées.",
  },
  {
    step: "3",
    title: "Maquettes 3D paramétriques (Blender 5.0 / bpy)",
    body: "maquette_passerelle_s2.py, relief_reel_S2.py, maquette_complete_S2.py, Rendu_Reseaux_Souterrains_Codes_Couleur_Blender.py et simulation_chantier.py construisent site, tablier, rampe en U, réseaux colorés et zones de grutage G1/G2/G3.",
  },
  {
    step: "4",
    title: "Génération des livrables",
    body: "generer_fiche.py, generer_note_position.py et generer_synthese.py produisent les documents Word (fiche faisabilité, note de position, synthèse de relecture critique) ; extract_passerelle / extraire_rapports consolident le corpus.",
  },
  {
    step: "5",
    title: "Contrôle qualité des données",
    body: "compare_topo.py, corriger_topo_blender.py et inspect_topo.py confrontent les levés complémentaires au topo de référence et mesurent l'écart de recalage (53 à 208 m) avant de conclure au refus de fusion.",
  },
];

export default async function DepotPage() {
  const assets = await getRepoAssets();
  const rows = assets.length > 0 ? assets : REPO_ASSETS.map((a, i) => ({ ...a, id: i + 1, sortOrder: i }));

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Analyse du dépôt source"
        title="github.com/sinamind414/PASSERELLE-POSTE-S2"
        lead="Le dépôt n'est pas une application : c'est un dossier d'ingénierie complet (~86 Mo, 140 fichiers hors .git) mêlant avis techniques Word/PDF, données CAO DXF, extractions JSON, une trentaine de scripts Python/Blender, des maquettes 3D et des rendus. Le présent portail en est la lecture structurée : toutes les données affichées proviennent de ce dossier."
      />

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <Kpi label="Fichiers" value="140" hint="hors historique Git" tone="sky" />
        <Kpi label="Volume" value="86 Mo" hint="43,4 Mo de .docx, 16,4 Mo de .json" />
        <Kpi label="Scripts Python" value="38" hint="bpy, DXF, générateurs de rapports" tone="amber" />
        <Kpi label="Maquettes 3D" value="19" hint=".blend / .blend1 / .glb" tone="violet" />
        <Kpi label="Avis techniques" value="22" hint=".docx + .pdf" tone="red" />
        <Kpi label="Points de profil" value="300" hint="profil_en_long_continu.csv" tone="emerald" />
      </div>

      <Panel
        title="Cartographie du contenu"
        tag="INVENTAIRE"
        tone="slate"
        subtitle="Ce que contient réellement le dépôt, catégorie par catégorie"
      >
        <div className="grid gap-3 md:grid-cols-2">
          {rows.map((asset) => (
            <div key={asset.code} className="rounded border border-slate-800 bg-slate-900/40 p-3">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <p className="text-[12px] font-semibold text-slate-100">{asset.label}</p>
                <span className="mono rounded border border-slate-700 px-2 py-0.5 text-[10px] text-slate-400">
                  {asset.metric}
                </span>
              </div>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">
                {asset.detail}
              </p>
              <p className="mono mt-2 text-[10px] text-amber-300">{asset.verdict}</p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="Chaîne de traitement scriptée"
        subtitle="Les 5 étapes qui transforment le dossier CAO en avis technique opposable"
      >
        <ol className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {METHOD.map((item) => (
            <li key={item.step} className="rounded border border-slate-800 bg-slate-900/40 p-3">
              <p className="mono text-[11px] text-amber-400">Étape {item.step}</p>
              <p className="mt-1 text-[12px] font-semibold text-slate-100">{item.title}</p>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-400">{item.body}</p>
            </li>
          ))}
        </ol>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-5">
        <Panel
          className="lg:col-span-3"
          title="Analyse des levés topographiques complémentaires (28/11/2026)"
          tag="NON FUSIONNABLE"
          tone="red"
          subtitle="Décision : les DXF supplémentaires ne remplacent pas le topo actuel"
        >
          <div className="scroll-thin overflow-x-auto">
            <table className="w-full min-w-[620px] border-collapse text-left">
              <thead>
                <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                  <th className="py-2 pr-3 font-medium">Fichier</th>
                  <th className="py-2 pr-3 font-medium">Emprise</th>
                  <th className="py-2 pr-3 font-medium">Niveaux</th>
                  <th className="py-2 font-medium">Verdict</th>
                </tr>
              </thead>
              <tbody>
                {TOPO_COMPARISON.map((row) => (
                  <tr
                    key={row.file}
                    className="border-b border-slate-800/50 align-top text-[11px] text-slate-300"
                  >
                    <td className="mono py-2.5 pr-3 text-slate-100">{row.file}</td>
                    <td className="mono py-2.5 pr-3 text-slate-400">{row.emprise}</td>
                    <td className="mono py-2.5 pr-3 text-slate-400">{row.niveaux}</td>
                    <td
                      className={`py-2.5 ${
                        row.verdict.startsWith("CONSERVÉ") ? "text-emerald-300" : "text-amber-300"
                      }`}
                    >
                      {row.verdict}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-3 rounded border border-amber-800/50 bg-amber-500/5 p-3 text-[11px] leading-relaxed text-amber-200">
            {RECALAGE}
          </p>
        </Panel>

        <Panel
          className="lg:col-span-2"
          title="Géoréférencement du stade"
          tag="WGS84 / DXF"
          tone="sky"
          subtitle="Deux points de contrôle Google Maps / Earth Pro"
        >
          <p className="text-[11px] leading-relaxed text-slate-400">{GEOREF.note}</p>
          <div className="mt-3 space-y-2">
            {GEOREF.points.map((point) => (
              <div key={point.site} className="rounded border border-slate-800 bg-slate-900/40 p-3">
                <p className="text-[12px] text-slate-100">{point.site}</p>
                <p className="mono mt-1 text-[10px] text-slate-400">
                  {point.lat.toFixed(7)}, {point.lon.toFixed(7)}
                </p>
                <p className="mono text-[10px] text-sky-300">DXF : {point.dxf}</p>
              </div>
            ))}
          </div>
          <div className="mt-3 grid gap-3">
            <Field label="Écart constaté" value={GEOREF.ecart} />
            <Field label="Transformation" value={<span className="mono">{GEOREF.transform}</span>} />
          </div>
        </Panel>
      </div>

      <Panel
        title="Repères non concordants : la limite documentaire majeure"
        tag="R-02 / R-07"
        tone="amber"
        subtitle="topoexport_3D_modeling.dxf vs passerelle -Plan Masse2.dxf"
      >
        <div className="grid gap-3 md:grid-cols-2">
          <div className="rounded border border-slate-800 bg-slate-900/40 p-3">
            <p className="mono text-[11px] text-sky-300">topoexport_3D_modeling.dxf</p>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-relaxed text-slate-400">
              <li>• Emprise 0 → 435 m / 0 → 239 m</li>
              <li>• 9 courbes de niveau réelles à Z = 20 / 25 / 30 / 35 / 40 m</li>
              <li>• 24 axes et 24 contours de routes avec altitudes réelles</li>
              <li>• 1 axe de voie ferrée (39 sommets, Z = 21,08 → 26,75 m)</li>
            </ul>
          </div>
          <div className="rounded border border-slate-800 bg-slate-900/40 p-3">
            <p className="mono text-[11px] text-amber-300">passerelle -Plan Masse2.dxf</p>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-relaxed text-slate-400">
              <li>• Emprise −50 → 250 m / −175 → 50 m</li>
              <li>• 15 axes d&apos;appuis P1 → P15 et 12 calques réseaux</li>
              <li>• Profondeurs non renseignées : Z = 0,000 m partout</li>
              <li>• 1 288 positions de garde-corps, 62 arbres, bloc ascenseur</li>
            </ul>
          </div>
        </div>
        <p className="mt-3 text-[11px] leading-relaxed text-slate-400">
          Le rapport d&apos;implantation affirmait « Z = 0,000 m » (profondeurs non
          renseignées) : le DXF topographique apporte les altitudes réelles manquantes.
          Les deux fichiers ne sont toutefois pas dans le même repère — la superposition
          précise des réseaux du plan de masse nécessite une translation/rotation
          d&apos;origine non fournie au dossier. Aucune profondeur (Z) des réseaux
          n&apos;étant fournie, les maquettes les posent au niveau du sol pour la lisibilité :
          c&apos;est précisément l&apos;un des verrous documentés (R-02 / R-03 / R-07).
        </p>
      </Panel>


      <Panel
        title={`Additif — Nouveau plan DXF SONATRACH RIZ (${RIZ_DXF_AUDIT.date})`}
        tag="55 CALQUES / 48 ZONE S2"
        tone="red"
        subtitle={`${RIZ_DXF_AUDIT.filename} · ${RIZ_DXF_AUDIT.surveyPoints} points ALT · ${RIZ_DXF_AUDIT.zZeroCount} calques à Z=0 · ${RIZ_DXF_AUDIT.zAberrantCount} cotes aberrantes`}
      >
        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[680px] border-collapse text-left text-[11px]">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Famille d&apos;ouvrages</th>
                <th className="py-2 pr-3 font-medium">Total</th>
                <th className="py-2 pr-3 font-medium">Zone S2</th>
                <th className="py-2 font-medium">Ouvrages critiques révélés (0 réseau déplaçable)</th>
              </tr>
            </thead>
            <tbody>
              {RIZ_DXF_AUDIT.categories.map((cat) => (
                <tr key={cat.label} className="border-b border-slate-800/50 align-top text-slate-300">
                  <td className="py-2 pr-3 font-medium text-slate-100">{cat.label}</td>
                  <td className="mono py-2 pr-3 text-slate-400">{cat.total}</td>
                  <td className="mono py-2 pr-3 text-red-300">{cat.corridor}</td>
                  <td className="py-2 leading-relaxed text-slate-400">{cat.detail}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 rounded border border-amber-800/50 bg-amber-500/5 p-3 text-[11px] leading-relaxed text-amber-200">
          Qualité altimétrique Z : {RIZ_DXF_AUDIT.zZeroCount} calques plats à Z = 0,000 m,{" "}
          {RIZ_DXF_AUDIT.zTerrainCount} en cotes sol/mixtes et {RIZ_DXF_AUDIT.zAberrantCount}{" "}
          cotes aberrantes ({RIZ_DXF_AUDIT.zAberrantDetail}). Aucune profondeur réelle n&apos;est
          certifiée : la condition suspensive S1 et le point d&apos;arrêt PA-1 demeurent intégralement actifs.
        </p>
      </Panel>

      <Panel
        title="Ce que le dépôt démontre — et ce qu'il ne démontre pas"
        subtitle="Position consolidée issue de la relecture critique du dossier"
      >
        <div className="grid gap-3 md:grid-cols-2">
          <div className="rounded border border-emerald-900/60 bg-emerald-500/5 p-3">
            <p className="mono text-[11px] uppercase tracking-widest text-emerald-400">
              Démontré
            </p>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-relaxed text-slate-300">
              <li>• 11/15 appuis en conflit planimétrique avec des réseaux actifs</li>
              <li>• Aucune des 6 zones de grue n&apos;est justifiée comme sûre</li>
              <li>• Rampe en U : incompatibilité géométrique avec l&apos;accessibilité PMR</li>
              <li>• Déficit vertical face à un gabarit de convoi de 14,00 m</li>
              <li>• Absence des profondeurs réseaux et des récolements 3D certifiés</li>
            </ul>
          </div>
          <div className="rounded border border-red-900/60 bg-red-500/5 p-3">
            <p className="mono text-[11px] uppercase tracking-widest text-red-400">
              Non démontré
            </p>
            <ul className="mt-2 space-y-1.5 text-[11px] leading-relaxed text-slate-300">
              <li>• Faisabilité 3D des fondations (aucune donnée de profondeur)</li>
              <li>• Démontabilité transférable post-EPC (EN 1090-2, 3 délais, DQE)</li>
              <li>• Masse réelle de la travée de 38,77 m (note de calcul ENCC)</li>
              <li>• Tension et statut de la ligne HT (60 ou 220 kV, existante ou projetée)</li>
              <li>• Acceptabilité du risque résiduel de la variante au sol</li>
            </ul>
          </div>
        </div>
      </Panel>
    </div>
  );
}
