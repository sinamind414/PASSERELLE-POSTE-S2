# Tableau de bord — Passerelle piétonne Poste S2 (Arzew)

Application web de suivi du dossier : appuis P1→P15, profil en long, réserves R-01→R-12,
matrice des risques A/B/C, zones de grutage G1→G6, conditions S0→S8, comparatif des
options d'arbitrage et catalogue des livrables du dépôt.

Les données sont extraites du dossier technique et du dépôt GitHub
`sinamind414/PASSERELLE-POSTE-S2` (géoréférencement Google Maps, profil PyVista, registre V5.1).

## Prérequis

- Node.js 20+ / npm 11+
- PostgreSQL 14+

## Installation

```bash
cd web
cp .env.example .env        # puis ajuster DATABASE_URL
npm install
psql "$DATABASE_URL" -f db/bootstrap.sql
npm run dev
```

Ouvrir http://localhost:3000

Au premier accès, l'application **amorce elle-même la base** (`seedIfEmpty`) à partir de
`src/lib/analysis-data.ts` et du profil `src/data/profil_en_long_continu.csv`.

## Scripts

| Commande | Rôle |
|---|---|
| `npm run dev` | Serveur de développement |
| `npm run build` | Build de production |
| `npm start` | Serveur de production |
| `npm run typecheck` | Vérification TypeScript |
| `npm run lint` | ESLint |

## Pages

| Route | Contenu |
|---|---|
| `/appuis` | Explorateur des 15 appuis et interfaces réseaux |
| `/profil` | Profil en long (sol / tablier / garde au sol) |
| `/reserves` | Tableau de bord du registre R-01 à R-12 |
| `/risques` | Matrice P × G des scénarios A/B/C |
| `/arbitrage` | Options 0 à 4 et comparatif neutralisé |
| `/depot` | Catalogue des livrables (DOCX, PDF, scripts, DXF, JSON, .blend) |
| `/analyse` | Thèse A+B+C, prémisses, démonstration, robustesse, limites, questions contractuelles C-01→C-04, verdict final et clauses PV |
| `/levage` | Zones G1→G6 (statut des patins, verrous), pressions 2:1, profondeurs réseaux, leviers et options sans cycles répétés, calculateur de scénarios |

## API

`GET /api/health` · `GET /api/analysis` · `GET /api/reserves` · `GET /api/supports` · `GET /api/levage`

## Structure

```
src/app/        pages + routes API
src/components/ reserves-board.tsx, supports-explorer.tsx, ui.tsx
src/data/       profil_en_long_continu.csv, profile-sample.json
src/db/         schema.ts (Drizzle), index.ts, bootstrap.sql
src/lib/        analysis-data.ts (données sources), analysis.ts (accès BDD)
src/lib/        levage-data.ts (zones G1-G6, pressions, leviers), levage-store.ts
src/components/ lift-calculator.tsx (calculateur de scénarios de levage)
```

## Note

Document d'instruction technique — ne constitue ni visa BPE ni validation HSE.
Les chiffres repris du dossier restent des scénarios à consolider (S0, S1, DQE).
