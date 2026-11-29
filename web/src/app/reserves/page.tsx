import ReservesBoard from "@/components/reserves-board";
import { getReserveEvents, getReserves } from "@/lib/analysis";
import { Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

export default async function ReservesPage() {
  const [reserves, events] = await Promise.all([getReserves(), getReserveEvents()]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Registre officiel unique"
        title="Réserves R-01 → R-12"
        lead="Le registre du présent Avis Technique Préventif V5.1 constitue le registre officiel unique du projet : toute référence à une réserve en séance ou dans un courrier s'entend au sens de ce registre. Les réserves demeurent ouvertes jusqu'à remise des pièces justificatives et avis écrits des exploitants concernés."
      />

      <ReservesBoard initialReserves={reserves} initialEvents={events} />

      <Panel
        title="Sauvegarde procédurale — pourquoi notifier sans attendre"
        tag="URGENT C-03"
        tone="amber"
        subtitle="Question urgente C-03 & arbitrage §8"
      >
        <div className="grid gap-3 text-[12px] leading-relaxed text-slate-300 md:grid-cols-3">
          <p>
            Le marché EPC étant déjà signé avec l&apos;ENCC (260 000 000 DA), aucune
            décision de reconception ou de changement de variante ne peut être arrêtée
            sans examen préalable des pièces contractuelles (contrat, CPS/CCAP) par les
            structures Contrats et Juridique.
          </p>
          <p>
            Un silence au-delà du délai contractuel de réponse du Maître d&apos;Ouvrage
            peut valoir approbation tacite : les réserves R-01 à R-12 doivent être
            notifiées formellement sans attendre la fin de l&apos;arbitrage interne.
          </p>
          <p>
            Il est proposé au MOA (1) de ne pas approuver l&apos;esquisse en l&apos;état
            et de maîtriser les commandes ou fabrications irréversibles, (2)
            d&apos;organiser une revue contradictoire réunissant ENCC, Exploitation,
            Logistique, HSE, Contrats/Juridique, Travaux et exploitants réseaux, (3) de
            trancher après retour de S0 et S7a parmi les cinq variantes.
          </p>
        </div>
      </Panel>
    </div>
  );
}
