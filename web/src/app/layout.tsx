import type { Metadata } from "next";
import type { ReactNode } from "react";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Analyse — Passerelle piétonne Poste S2 (Arzew)",
  description:
    "Portail d'analyse technique du projet PASSERELLE-POSTE-S2 : appuis P1–P15, interfaces réseaux, réserves R-01 → R-12, risques, grutage et arbitrage.",
};

const NAV = [
  { href: "/", label: "Synthèse" },
  { href: "/analyse", label: "Analyse critique" },
  { href: "/appuis", label: "Appuis P1–P15" },
  { href: "/reserves", label: "Réserves" },
  { href: "/risques", label: "Risques & grutage" },
  { href: "/levage", label: "Faisabilité levage" },
  { href: "/scenarios", label: "Scénarios profondeur" },
  { href: "/profil", label: "Profil en long" },
  { href: "/arbitrage", label: "Arbitrage" },
  { href: "/depot", label: "Dépôt GitHub" },
];

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr">
      <body className="min-h-screen bg-[#070b11] text-slate-200 antialiased">
        <header className="sticky top-0 z-40 border-b border-slate-800/80 bg-[#070b11]/90 backdrop-blur">
          <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-3 lg:px-8">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <Link href="/" className="group">
                <p className="mono text-[11px] uppercase tracking-[0.22em] text-amber-500/90">
                  SONATRACH · RIZ · Département Travaux
                </p>
                <h1 className="text-lg font-semibold text-slate-50 group-hover:text-amber-200">
                  Passerelle piétonne Poste S2 — Arzew
                </h1>
              </Link>
              <p className="mono text-[11px] text-slate-500">
                Avis technique préventif V5.1 · RIZ/DT/S2-2026 · 27/11/2026
              </p>
            </div>
            <nav className="flex flex-wrap gap-1.5">
              {NAV.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className="rounded-md border border-slate-800/70 px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-amber-500/60 hover:bg-amber-500/10 hover:text-amber-200"
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-7xl px-4 py-8 lg:px-8">{children}</main>
        <footer className="border-t border-slate-800/80 px-4 py-6 lg:px-8">
          <div className="mx-auto max-w-7xl text-[11px] leading-relaxed text-slate-500">
            Analyse du dépôt GitHub{" "}
            <a
              href="https://github.com/sinamind414/PASSERELLE-POSTE-S2"
              target="_blank"
              rel="noreferrer"
              className="text-slate-400 underline decoration-dotted hover:text-amber-300"
            >
              sinamind414/PASSERELLE-POSTE-S2
            </a>{" "}
            — les cotes proviennent du dossier (DXF, avis techniques, maquettes
            Blender) et ne remplacent pas les plans d&apos;exécution. Les
            recouvrements identifiés sont des présomptions planimétriques
            (Z&nbsp;=&nbsp;0,000&nbsp;m).
          </div>
        </footer>
      </body>
    </html>
  );
}
