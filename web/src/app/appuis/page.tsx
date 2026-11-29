import SupportsExplorer from "@/components/supports-explorer";
import { getNetworkConflicts, getSupports } from "@/lib/analysis";
import { Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const BLOCKS = [
  {
    code: "Verrou 1",
    title: "Superposition longitudinale de la Rampe en U (9/9 appuis en conflit)",
    body: "La branche Sud (P7–P11) suit exactement le tracé de PROJET REHABILITATION RGG3 sur 50 m, le demi-tour (P12) mord sur la double conduite EAU — UDE RIZ, et la branche Nord (P13–P15) suit exactement le câble HTA 30 kV sur 25 m. Aucune semelle superficielle ne peut être coulée sans dévoiement préalable massif de ces réseaux — travaux lourds non inclus dans les 260 M DA.",
  },
  {
    code: "Verrou 2",
    title: "Bande de protection 42\" Brut et cônes de diffusion à 45° (P1–P2)",
    body: "Même lorsque l'axe d'un poteau reste à 3,20 ou 4,26 m de la conduite, le bord de la semelle, la fouille talutée et le cône de diffusion des charges intersectent la bande de sécurité hydrocarbures. Le talus mesuré à 20,2 % (21,7 % en tête) rend le terrassement et le soutènement de P2 risqués, avec 2 fosses à −2,45 m à moins de 5 m du départ S2.",
  },
  {
    code: "Verrou 3",
    title: "Fondations non dimensionnées et profondeurs absentes (Z = 0,000 m)",
    body: "Les 12 calques réseaux du fichier CAO apparaissent plats à Z = 0,000 m sans objet GEODATA : les recouvrements constatés sont planimétriques et non des preuves de collision 3D. Aucune note de calcul de fondation n'est fournie ; la masse de la travée de 38,77 m (45 à 70 T indicatifs) et la protection cathodique de la 42\" restent à instruire.",
  },
];

export default async function AppuisPage() {
  const [supports, conflicts] = await Promise.all([
    getSupports(),
    getNetworkConflicts(),
  ]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Axe A — Implantation"
        title="Appuis P1 → P15 : interfaces planimétriques avec les réseaux enterrés"
        lead="Coupe longitudinale développée tracée à partir des coordonnées exactes du fichier passerelle -Plan Masse2.dxf. Les distances sont mesurées depuis l'axe des poteaux ; l'emprise réelle des semelles, des fouilles et des cônes de diffusion à 45° aggrave systématiquement ces valeurs."
      />

      <SupportsExplorer supports={supports} conflicts={conflicts} />

      <div className="grid gap-4 lg:grid-cols-3">
        {BLOCKS.map((block) => (
          <Panel key={block.code} title={block.title} tag={block.code} tone="red">
            <p className="mono text-[10px] uppercase tracking-widest text-amber-400">
              {block.code}
            </p>
            <p className="mt-2 text-[12px] leading-relaxed text-slate-300">
              {block.body}
            </p>
          </Panel>
        ))}
      </div>

      <Panel
        title="Limite méthodologique affichée"
        tag="AVIS V5.1 §1.1"
        tone="slate"
        subtitle="Avis technique préventif V5.1 — §1.1"
      >
        <ul className="space-y-2 text-[12px] leading-relaxed text-slate-300">
          <li className="flex gap-2">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-slate-500" />
            Présomption planimétrique : 12 calques réseaux à Z = 0,000 m, sans objet
            GEODATA — 12 calques dessinés ne garantissent pas l&apos;exhaustivité des
            réseaux réellement enterrés.
          </li>
          <li className="flex gap-2">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-slate-500" />
            Zone topographique non couverte : tronçon de ~48 à 60 m sur la chaussée
            2×2 voies sans points levés (R.*) et deux stations sans coordonnées
            (X, Y, Z).
          </li>
          <li className="flex gap-2">
            <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-slate-500" />
            Hypothèses indicatives : dimensions provisoires de semelles, masse de
            travée 45–70 T, emprises de grue 10 × 10 m (80–120 T/patin), durées
            7–12 j et estimations financières — ordres de grandeur à confirmer.
          </li>
        </ul>
      </Panel>
    </div>
  );
}
