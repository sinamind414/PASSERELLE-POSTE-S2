import {
  ABC_CONCLUSION,
  ABC_DEMONSTRATION,
  ABC_LIMITS,
  ABC_PREMISES,
  ABC_ROBUSTNESS,
  ABC_THESIS,
  ARBITRATION_DECISIONS,
  CONTRACT_QUESTIONS,
  FINAL_VERDICT,
  META_ANALYSIS,
  PIECES_REFERENCE,
  PV_CLAUSES,
} from "@/lib/analysis-data";
import { Panel, PageHeader } from "@/components/ui";

export const dynamic = "force-dynamic";

const DEMO_TONE: Record<string, string> = {
  E0: "border-slate-600/60 bg-slate-700/20",
  EA: "border-amber-500/50 bg-amber-500/10",
  EB: "border-red-500/50 bg-red-500/10",
  EC: "border-sky-500/50 bg-sky-500/10",
};

export default function AnalysePage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Analyse critique — RIZ/DT/S2-2026-DEM-01-V2"
        title="La démonstration ABC : pourquoi la passerelle démontable aggrave le risque piéton"
        lead="Rapport démonstratif établi par le Coordonnateur Travaux (Département Travaux RIZ) le 27/11/2026 — document d'instruction : il démontre un fait de sécurité, il ne tranche rien. L'arbitrage appartient au Maître d'Ouvrage."
      />

      <Panel title="La thèse, en une phrase" tag="THÈSE HSE" tone="red">
        <p className="text-sm leading-relaxed text-slate-200">{ABC_THESIS}</p>
      </Panel>

      <Panel
        title="Les six prémisses documentées"
        subtitle="Aucune n'est une opinion — chacune renvoie à une pièce du dossier"
      >
        <div className="grid gap-3 md:grid-cols-2">
          {ABC_PREMISES.map((premise) => (
            <div
              key={premise.code}
              className="rounded border border-slate-800 bg-slate-900/40 p-3"
            >
              <p className="mono text-[12px] font-semibold text-amber-300">
                {premise.code}
              </p>
              <p className="mt-1 text-[12px] leading-relaxed text-slate-200">
                {premise.text}
              </p>
              <p className="mono mt-2 text-[10px] text-slate-500">
                Pièce : {premise.piece}
              </p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="La démonstration"
        tag="A + B + C"
        tone="red"
        subtitle="Exposition du piéton sur les trois phases du cycle de vie de l'ouvrage"
      >
        <div className="space-y-3">
          {ABC_DEMONSTRATION.map((phase) => (
            <div
              key={phase.code}
              className={`rounded border p-4 ${DEMO_TONE[phase.code] ?? "border-slate-800 bg-slate-900/40"}`}
            >
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <p className="text-[13px] font-semibold text-slate-100">
                  {phase.title}
                </p>
                <span className="mono rounded bg-black/40 px-2 py-0.5 text-[11px] text-amber-200">
                  {phase.formula}
                </span>
              </div>
              <p className="mt-2 text-[12px] leading-relaxed text-slate-300">
                {phase.body}
              </p>
              <p className="mono mt-2 text-[11px] font-semibold text-slate-100">
                {phase.verdict}
              </p>
            </div>
          ))}
        </div>
        <div className="mt-4 rounded border border-amber-800/60 bg-amber-500/5 p-3">
          <p className="mono text-[10px] uppercase tracking-widest text-amber-400">
            Robustesse de la démonstration
          </p>
          <p className="mt-1 text-[12px] leading-relaxed text-amber-100/90">
            {ABC_ROBUSTNESS}
          </p>
        </div>
        <p className="mt-4 border-l-2 border-red-500/60 pl-3 text-[13px] leading-relaxed text-red-200">
          {ABC_CONCLUSION}
        </p>
      </Panel>

      <div className="grid gap-4 lg:grid-cols-2">
        <Panel
          title="Conclusion proposée de l'avis V5.1"
          tag="AVIS DÉFAVORABLE"
          tone="red"
          subtitle={FINAL_VERDICT.title}
        >
          <p className="text-[12px] leading-relaxed text-slate-200">
            {FINAL_VERDICT.body}
          </p>
          <p className="mt-3 text-[11px] italic leading-relaxed text-slate-400">
            {FINAL_VERDICT.posture}
          </p>
        </Panel>

        <Panel
          title="Alerte HSE prioritaire — exposition du personnel piéton"
          tag="ALERTE V5.1"
          tone="amber"
          subtitle="24 mois de chantier + cycles futurs de démontage"
        >
          <p className="text-[12px] leading-relaxed text-slate-200">
            « {FINAL_VERDICT.alerte} »
          </p>
          <div className="mt-3">
            <p className="mono text-[10px] uppercase tracking-widest text-slate-500">
              Limites assumées de la démonstration
            </p>
            <ul className="mt-2 space-y-1.5">
              {ABC_LIMITS.map((limit) => (
                <li
                  key={limit.slice(0, 30)}
                  className="flex gap-2 text-[11px] leading-relaxed text-slate-400"
                >
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-slate-500" />
                  {limit}
                </li>
              ))}
            </ul>
          </div>
        </Panel>
      </div>

      <Panel
        title="Questions contractuelles à instruire (Contrats / Juridique)"
        tag="C-01 → C-04"
        tone="amber"
        subtitle="Quatre questions qui conditionnent toute décision de reconception sur un marché EPC déjà signé"
      >
        <div className="grid gap-3 md:grid-cols-2">
          {CONTRACT_QUESTIONS.map((item) => (
            <div
              key={item.code}
              className="rounded border border-slate-800 bg-slate-900/40 p-3"
            >
              <p className="mono text-[12px] font-semibold text-sky-300">
                {item.code}
              </p>
              <p className="mt-1 text-[12px] leading-relaxed text-slate-200">
                {item.question}
              </p>
              <p className="mt-2 border-l border-amber-500/50 pl-2 text-[11px] leading-relaxed text-amber-200/90">
                {item.enjeu}
              </p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="Décisions opérationnelles proposées au Maître d'Ouvrage (Avis V5.1 / DEM-01-V2)"
        tag="ARBITRAGE MOA"
        tone="emerald"
        subtitle="Quatre décisions immédiates alignées sur le référentiel unifié (Options 0 à 4)"
      >
        <div className="space-y-3">
          {ARBITRATION_DECISIONS.map((decision) => (
            <div
              key={decision.code}
              className="rounded border border-emerald-900/50 bg-emerald-500/5 p-3"
            >
              <p className="text-[12px] font-semibold text-emerald-200">
                {decision.code} — {decision.title}
              </p>
              <p className="mt-1 text-[11px] leading-relaxed text-slate-300">
                {decision.body}
              </p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="Six formulations prêtes à insérer au procès-verbal de séance"
        subtitle="§8.1 de l'avis V5.1 — clauses de sauvegarde pour éviter toute ambiguïté"
      >
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {PV_CLAUSES.map((clause) => (
            <div
              key={clause.code}
              className="rounded border border-slate-800 bg-slate-900/40 p-3"
            >
              <p className="mono text-[11px] text-amber-400">
                Clause {clause.code} — {clause.title}
              </p>
              <p className="mt-1.5 text-[11px] leading-relaxed text-slate-300">
                {clause.body}
              </p>
            </div>
          ))}
        </div>
      </Panel>

      <Panel
        title="Base de l'avis — identité exacte des pièces de référence"
        subtitle="Références P1 à P8 : usage, portée et statut de vérification"
      >
        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[760px] border-collapse text-left">
            <thead>
              <tr className="border-b border-slate-700/70 text-[10px] uppercase tracking-wider text-slate-500">
                <th className="py-2 pr-3 font-medium">Réf.</th>
                <th className="py-2 pr-3 font-medium">
                  Intitulé exact, version, date et auteur
                </th>
                <th className="py-2 font-medium">
                  Usage, portée et statut de vérification
                </th>
              </tr>
            </thead>
            <tbody>
              {PIECES_REFERENCE.map((piece) => (
                <tr
                  key={piece.code}
                  className="border-b border-slate-800/50 align-top text-[11px] text-slate-300"
                >
                  <td className="mono py-2.5 pr-3 text-amber-300">{piece.code}</td>
                  <td className="py-2.5 pr-3 leading-relaxed">{piece.title}</td>
                  <td className="py-2.5 leading-relaxed text-slate-400">
                    {piece.usage}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Panel>

      <Panel
        title="Méta-analyse : forces et limites du dossier lui-même"
        subtitle="Ce que la méthode du dossier démontre — et ses angles morts assumés"
      >
        <div className="grid gap-3 md:grid-cols-2">
          <div className="rounded border border-emerald-900/60 bg-emerald-500/5 p-3">
            <p className="mono text-[11px] uppercase tracking-widest text-emerald-400">
              Forces de la démarche
            </p>
            <ul className="mt-2 space-y-1.5">
              {META_ANALYSIS.strengths.map((item) => (
                <li
                  key={item.slice(0, 40)}
                  className="flex gap-2 text-[11px] leading-relaxed text-slate-300"
                >
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-emerald-500/70" />
                  {item}
                </li>
              ))}
            </ul>
          </div>
          <div className="rounded border border-red-900/60 bg-red-500/5 p-3">
            <p className="mono text-[11px] uppercase tracking-widest text-red-400">
              Limites / angles morts
            </p>
            <ul className="mt-2 space-y-1.5">
              {META_ANALYSIS.weaknesses.map((item) => (
                <li
                  key={item.slice(0, 40)}
                  className="flex gap-2 text-[11px] leading-relaxed text-slate-300"
                >
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-red-500/70" />
                  {item}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </Panel>
    </div>
  );
}
