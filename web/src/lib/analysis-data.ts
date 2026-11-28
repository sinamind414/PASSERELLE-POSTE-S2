import profileSample from "@/data/profile-sample.json";

export const PROJECT = {
  repo: "sinamind414/PASSERELLE-POSTE-S2",
  repoUrl: "https://github.com/sinamind414/PASSERELLE-POSTE-S2",
  title: "Passerelle piétonne & abords du Poste de Contrôle S2",
  location: "Zone Industrielle d'Arzew (RIZ) — Algérie",
  owner: "SONATRACH — Direction Régionale Industrielle d'Arzew (RIZ)",
  department: "Département Travaux — Coordination & Suivi Construction",
  contractor: "ENCC (marché EPC signé)",
  marketAmountMDA: 260,
  stage: "Esquisse — avant études BPE / travaux",
  reference: "RIZ/DT/S2-2026-V5.1",
  analysisPeriod: "22 → 27 novembre 2026",
  analysisDate: "27/11/2026",
  closing:
    "Le dossier disponible ne permet pas encore de démontrer la compatibilité de la solution actuelle avec l'exploitation du corridor S2, sa constructibilité et sa démontabilité future. Il convient de lever en priorité les exigences fonctionnelles (S0), puis de comparer des solutions techniquement documentées sur un même niveau de sécurité et de service. Cette position ne constitue ni une déclaration d'infaisabilité générale d'une passerelle ni une validation anticipée de la variante au sol.",
  headline:
    "L'implantation des semelles est impossible en l'état : 11 des 15 appuis entrent en collision directe (0,04 m à 1,19 m) avec des réseaux enterrés actifs, 2 encadrent la conduite 42\" Brut sur un talus à 20,2 %, 1 jouxte la voie ferrée, et une seule (P4) est dégagée — alors qu'aucune profondeur (Z) n'est renseignée dans le plan (Z = 0,000 m).",
};

export const STATUS_LABELS: Record<string, string> = {
  impossible: "IMPOSSIBLE — collision directe",
  bloque: "BLOQUÉ — servitude 42\"",
  "tres-contraint": "TRÈS CONTRAINT",
  "a-justifier": "À JUSTIFIER",
  libre: "ZONE LIBRE (à confirmer)",
};

export const RESERVE_STATUSES = [
  { key: "ouvert", label: "Ouverte", tone: "red" },
  { key: "instruction", label: "En instruction", tone: "amber" },
  { key: "levee", label: "Levée", tone: "emerald" },
  { key: "suspendu", label: "Suspendue / arbitrage", tone: "slate" },
] as const;

type SeedSupport = {
  code: string;
  branch: string;
  zone: string;
  abscisse: string;
  terrain: string;
  slope: string | null;
  status: string;
  verdict: string;
  note: string;
  minDistanceCm: number | null;
  conflicts: {
    network: string;
    networkType: string;
    distanceM: number;
    severity: string;
    detail: string;
  }[];
};

export const SUPPORTS: SeedSupport[] = [
  {
    code: "P1",
    branch: "Coupe A–A — Traversée principale",
    zone: "Galerie S2",
    abscisse: "Y = 27,14 m",
    terrain: "+27,3 m (fosses proches −2,45 m)",
    slope: "—",
    status: "bloque",
    verdict: "BLOQUÉ (servitude 42\")",
    note:
      "Bord de semelle à ~1,8 m du 42\" ; cône de charge 45° et fouille dans la bande de sécurité hydrocarbures.",
    minDistanceCm: 320,
    conflicts: [
      {
        network: "Conduite hydrocarbures 42\" Brut (HY-42P-BRUT_SPM)",
        networkType: "hydrocarbures",
        distanceM: 3.2,
        severity: "critique",
        detail: "Servitude hydrocarbures — servitude de maintenance à confirmer.",
      },
      {
        network: "Fibre optique & câbles BT",
        networkType: "fibre",
        distanceM: 3.39,
        severity: "majeur",
        detail: "Nappe multi-réseaux dans la galerie S2.",
      },
    ],
  },
  {
    code: "P2",
    branch: "Coupe A–A — Traversée principale",
    zone: "Mi-talus S2",
    abscisse: "Y = 36,24 m",
    terrain: "+25,1 m",
    slope: "20,2 %",
    status: "tres-contraint",
    verdict: "TRÈS CONTRAINT",
    note:
      "Appui coincé dans un couloir de 9,8 m entre la 42\" et EAU-DRE sur talus raide (terrassement / soutènement risqué).",
    minDistanceCm: 426,
    conflicts: [
      {
        network: "Conduite 42\" Brut (amont)",
        networkType: "hydrocarbures",
        distanceM: 4.26,
        severity: "critique",
        detail: "Couloir de 9,8 m avec EAU-DRE en aval.",
      },
      {
        network: "EAU-DRE (aval)",
        networkType: "eau",
        distanceM: 5.42,
        severity: "majeur",
        detail: "Bord opposé du couloir.",
      },
      {
        network: "Fibre optique",
        networkType: "fibre",
        distanceM: 4.38,
        severity: "majeur",
        detail: "Proximité planimétrique.",
      },
    ],
  },
  {
    code: "P3",
    branch: "Coupe A–A — Traversée principale",
    zone: "Début travée 38,77 m",
    abscisse: "Y = 48,30 m",
    terrain: "+23,0 m",
    slope: "—",
    status: "a-justifier",
    verdict: "À JUSTIFIER",
    note:
      "Proximité immédiate du gabarit et de la plateforme ferroviaire (risque de décompression du ballast).",
    minDistanceCm: 320,
    conflicts: [
      {
        network: "Voie ferrée industrielle (CHF.1–8)",
        networkType: "ferroviaire",
        distanceM: 3.2,
        severity: "critique",
        detail: "Chemin de fer — gabarit et ballast à préserver.",
      },
      {
        network: "EAU-DRE",
        networkType: "eau",
        distanceM: 6.47,
        severity: "modere",
        detail: "Réseau enterré à 6,47 m de l'axe.",
      },
    ],
  },
  {
    code: "P4",
    branch: "Coupe A–A — Traversée principale",
    zone: "Bord chaussée Sud-Ouest",
    abscisse: "Y = 60,77 m",
    terrain: "+22,4 m",
    slope: "—",
    status: "libre",
    verdict: "SEULE ZONE LIBRE*",
    note:
      "Aucun réseau tracé à moins de 8,0 m dans le DXF — sous réserve de détection électromagnétique et sondages manuels.",
    minDistanceCm: 800,
    conflicts: [],
  },
  {
    code: "P5",
    branch: "Coupe A–A — Traversée principale",
    zone: "Double palée TPC (entre chaussées)",
    abscisse: "Y = 74,73 m",
    terrain: "+22,65 m",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE (collision directe)",
    note:
      "Une semelle de 3,60 m sous double palée (1,90 m) écrase les câbles BT et déborde sous la 2×2 voies. Risque de heurt de poids lourds.",
    minDistanceCm: 35,
    conflicts: [
      {
        network: "Câbles électriques BT (CABLES_ELECTRIQUES_BASE_TE)",
        networkType: "electrique",
        distanceM: 0.35,
        severity: "critique",
        detail: "Collision directe sous le terre-plein central.",
      },
    ],
  },
  {
    code: "P6",
    branch: "Coupe A–A — Traversée principale",
    zone: "Double appui Rive Nord-Est",
    abscisse: "Y = 84,94 m",
    terrain: "+22,75 m",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE (collision directe)",
    note:
      "Le bord de la semelle (demi-largeur 1,80 m) chevauche physiquement le câble 30 kV et la fibre.",
    minDistanceCm: 119,
    conflicts: [
      {
        network: "Câble HTA 30 kV",
        networkType: "electrique",
        distanceM: 1.19,
        severity: "critique",
        detail: "Chevauchement physique avec l'emprise de semelle.",
      },
      {
        network: "Nappe fibre optique",
        networkType: "fibre",
        distanceM: 1.96,
        severity: "critique",
        detail: "28 tronçons actifs recensés dans le dossier.",
      },
    ],
  },
  {
    code: "P7",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Sud",
    abscisse: "X 86,63 ; Y 89,90",
    terrain: "Plateau NE (+28,00 m)",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE — collision directe",
    note: "Semelle 2,90 m en collision directe avec RGG3 + HTA 30 kV.",
    minDistanceCm: 116,
    conflicts: [
      {
        network: "Gaz RGG3",
        networkType: "gaz",
        distanceM: 1.16,
        severity: "critique",
        detail: "Tracé suivi exactement par la branche Sud sur 50 m.",
      },
      {
        network: "HTA 30 kV",
        networkType: "electrique",
        distanceM: 1.8,
        severity: "critique",
        detail: "Superposition avec le couloir RGG3.",
      },
    ],
  },
  {
    code: "P8",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Sud",
    abscisse: "X 100,61 ; Y 89,52",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Conduite gaz en plein dans la fouille.",
    minDistanceCm: 50,
    conflicts: [
      {
        network: "Gaz RGG3",
        networkType: "gaz",
        distanceM: 0.5,
        severity: "critique",
        detail: "Conduite gaz dans l'emprise de fouille.",
      },
    ],
  },
  {
    code: "P9",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Sud",
    abscisse: "X 112,61 ; Y 89,22",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Poteau planté pile sur la conduite gaz — 4 cm.",
    minDistanceCm: 4,
    conflicts: [
      {
        network: "Gaz RGG3",
        networkType: "gaz",
        distanceM: 0.04,
        severity: "critique",
        detail: "Collision quasi exacte avec l'axe du poteau.",
      },
    ],
  },
  {
    code: "P10",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Sud",
    abscisse: "X 124,60 ; Y 88,93",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Conduite gaz en plein dans la fouille.",
    minDistanceCm: 59,
    conflicts: [
      {
        network: "Gaz RGG3",
        networkType: "gaz",
        distanceM: 0.59,
        severity: "critique",
        detail: "Conduite gaz dans l'emprise de fouille.",
      },
    ],
  },
  {
    code: "P11",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Sud",
    abscisse: "X 136,59 ; Y 88,50",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Semelle en collision directe avec RGG3.",
    minDistanceCm: 100,
    conflicts: [
      {
        network: "Gaz RGG3",
        networkType: "gaz",
        distanceM: 1.0,
        severity: "critique",
        detail: "Collision directe.",
      },
    ],
  },
  {
    code: "P12",
    branch: "Coupe B–B — Rampe en U",
    zone: "Demi-tour Est 180°",
    abscisse: "X 143,39 ; Y 93,10",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Collision directe avec l'eau industrielle sur le demi-tour.",
    minDistanceCm: 83,
    conflicts: [
      {
        network: "Double conduite EAU — UDE RIZ",
        networkType: "eau",
        distanceM: 0.83,
        severity: "critique",
        detail: "Double conduite d'eau industrielle.",
      },
    ],
  },
  {
    code: "P13",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Nord",
    abscisse: "X 138,70 ; Y 98,60",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Risque mortel d'électrocution au terrassement — 20 cm.",
    minDistanceCm: 20,
    conflicts: [
      {
        network: "Câble électrique HTA 30 kV",
        networkType: "electrique",
        distanceM: 0.2,
        severity: "critique",
        detail: "Câble HTA sous la semelle.",
      },
    ],
  },
  {
    code: "P14",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Nord",
    abscisse: "X 129,02 ; Y 99,28",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Collision directe HTA 30 kV + bloc ASCENSEUR à 0,65 m du 30 kV.",
    minDistanceCm: 22,
    conflicts: [
      {
        network: "Câble HTA 30 kV",
        networkType: "electrique",
        distanceM: 0.22,
        severity: "critique",
        detail: "Câble HTA sous la semelle.",
      },
      {
        network: "Bloc ASCENSEUR 1200×3000 (calque A-EQPM)",
        networkType: "equipement",
        distanceM: 0.65,
        severity: "majeur",
        detail: "Périmètre contractuel, alimentation et accès PMR à clarifier.",
      },
    ],
  },
  {
    code: "P15",
    branch: "Coupe B–B — Rampe en U",
    zone: "Branche Nord",
    abscisse: "X 117,32 ; Y 100,28",
    terrain: "Plateau NE",
    slope: "—",
    status: "impossible",
    verdict: "IMPOSSIBLE",
    note: "Câble 30 kV en plein sous la semelle.",
    minDistanceCm: 67,
    conflicts: [
      {
        network: "Câble HTA 30 kV",
        networkType: "electrique",
        distanceM: 0.67,
        severity: "critique",
        detail: "Câble HTA sous la semelle.",
      },
      {
        network: "EAU — UDE RIZ",
        networkType: "eau",
        distanceM: 3.37,
        severity: "majeur",
        detail: "Conduite eau industrielle proche.",
      },
    ],
  },
];

export const RESERVES = [
  {
    code: "R-01",
    title:
      "Exigence gabarit convois (14 m), largeur/TPC & itinéraire complet",
    axis: "A — Implantation",
    responsible: "Exploitation / ENCC",
    proof: "Note S0 signée + profil contradictoire (MOA / Exploitation)",
    authority: "MOA / Exploitation",
    conditionCode: "S0",
    status: "ouvert",
    statusNote: "Écart vertical ~9,20 à 9,60 m face au gabarit de 14,00 m.",
  },
  {
    code: "R-02",
    title: "12 réseaux à Z = 0, détection 3D, récolements & avis exploitants",
    axis: "A — Implantation",
    responsible: "ENCC / Exploitants",
    proof: "Plan 3D certifié + avis écrits exploitants (Exploitation / HSE)",
    authority: "Exploitation / HSE",
    conditionCode: "S1",
    status: "ouvert",
    statusNote: "Présomptions planimétriques uniquement (Z = 0,000 m).",
  },
  {
    code: "R-03",
    title:
      "Fondations P1–P15, talus 20,2 %, voie ferrée, choc P5 & protection cathodique 42\"",
    axis: "A — Implantation",
    responsible: "ENCC",
    proof: "Revue semelles A-01 (11/12) + notes visées (CTC / Travaux)",
    authority: "CTC / Travaux",
    conditionCode: "S3",
    status: "instruction",
    statusNote: "Engagement A-01 attendu pour le 11/12/2026.",
  },
  {
    code: "R-04",
    title: "Grutage G1–G6, abaques réels, portance & ligne HT (60 ou 220 kV)",
    axis: "A — Implantation",
    responsible: "ENCC / GRTE",
    proof: "Étude de levage signée + visa distances (GRTE / HSE)",
    authority: "GRTE / HSE",
    conditionCode: "S5",
    status: "ouvert",
    statusNote: "0/6 zone de grue démontrée ; portées 16,9 à 56,6 m.",
  },
  {
    code: "R-05",
    title:
      "Phasage, fermeture 2×2, accès secours, coactivité C1 & cheminement C3",
    axis: "A — Implantation",
    responsible: "ENCC / Exploitation",
    proof: "Plan circulation / coactivité validé (Exploitation / HSE)",
    authority: "Exploitation / HSE",
    conditionCode: "S5",
    status: "ouvert",
    statusNote: "Seule G3 (16,9 m) respecte le rayon de 26 m.",
  },
  {
    code: "R-06",
    title:
      "Démontabilité transférable (EN 1090-2), 3 délais, DQE 1 cycle & variantes",
    axis: "B — Exploitation",
    responsible: "ENCC / MOA",
    proof: "Dossier S7a/S7b + comparatif 5 options (MOA / Exploitation)",
    authority: "MOA / Exploitation",
    conditionCode: "S7a",
    status: "ouvert",
    statusNote: "Boulons HR desserrés à mettre au rebut (EN 1090-2).",
  },
  {
    code: "R-07",
    title:
      "Réconciliation altimétrique F1/F2 & levé du tronçon ~48–60 m sur 2×2",
    axis: "A — Implantation",
    responsible: "ENCC / Géomètre",
    proof: "Profil contradictoire signé (Travaux RIZ)",
    authority: "Travaux RIZ",
    conditionCode: "S2",
    status: "ouvert",
    statusNote: "Tronçon sans points de chaussée levés (R.*).",
  },
  {
    code: "R-08",
    title:
      "Géométrie Rampe U (pente 7,6–9 %), flux/détour C2 & bloc Ascenseur",
    axis: "C — Piétons",
    responsible: "ENCC / Travaux",
    proof: "Note géométrique + comptage 3 relèves (Travaux / HSE)",
    authority: "Travaux / HSE",
    conditionCode: "S6",
    status: "ouvert",
    statusNote: "65,7 m de développement : 2,63 m max à 4 % (PMR).",
  },
  {
    code: "R-09",
    title:
      "Garantie 1 an / régime décennal, rôle CTC, assurances & coûts post-EPC",
    axis: "B — Exploitation",
    responsible: "Juridique / ENCC",
    proof: "Positions écrites Contrats / Juridique / ENCC",
    authority: "MOA / Juridique",
    conditionCode: "S7b",
    status: "ouvert",
    statusNote: "Exposition contractuelle et décennale de niveau Majeur.",
  },
  {
    code: "R-10",
    title: "Vent côtier, confort vibratoire piéton, écrans & corrosion marine",
    axis: "B — Exploitation",
    responsible: "ENCC",
    proof: "Notes de calcul vent / séisme / anticorrosion (CTC)",
    authority: "CTC",
    conditionCode: "S4",
    status: "ouvert",
    statusNote: "Atmosphère marine et industrielle d'Arzew.",
  },
  {
    code: "R-11",
    title: "Évacuation d'urgence, issue/ligne de contrôle unique, ATEX & SSI",
    axis: "C — Piétons",
    responsible: "ENCC / HSE",
    proof: "Notice sécurité évacuation & ATEX validée (HSE RIZ)",
    authority: "HSE RIZ",
    conditionCode: "S6",
    status: "ouvert",
    statusNote: "Risque d'issue unique / ligne de contrôle unique.",
  },
  {
    code: "R-12",
    title:
      "Maintenance lourde hors convois, aire de stockage pérenne & accès 2×2",
    axis: "B — Exploitation",
    responsible: "ENCC / Exploitation",
    proof: "Plan O&M sans coupure prolongée (Exploitation / Travaux)",
    authority: "Exploitation / Travaux",
    conditionCode: "S7b",
    status: "ouvert",
    statusNote: "Aire de stockage dédiée à identifier et protéger.",
  },
];

type SeedRisk = {
  code: string;
  axis: string;
  axisLabel: string;
  description: string;
  probability: number | null;
  gravity: number | null;
  level: string;
  linkedReserve: string | null;
};

export const RISKS: SeedRisk[] = [
  {
    code: "D1",
    axis: "Doc",
    axisLabel: "Documentation",
    description:
      "12 réseaux CAO à Z = 0,000 m + tronçon ~48–60 m sans points chaussée + 2 stations sans (X,Y,Z)",
    probability: null,
    gravity: null,
    level: "Réserve doc.",
    linkedReserve: "R-02",
  },
  {
    code: "D2",
    axis: "Doc",
    axisLabel: "Documentation",
    description:
      "Plans de récolement 3D certifiés et avis écrits des exploitants réseaux manquants",
    probability: null,
    gravity: null,
    level: "Réserve doc.",
    linkedReserve: "R-02",
  },
  {
    code: "A3",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "11/15 appuis avec intersections planimétriques potentielles + bloc Ascenseur à 0,65 m du 30 kV",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-03",
  },
  {
    code: "A4",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Conduite 42\" Brut : P1/P2 à 3,20/4,26 m ; projection patins G1/G2 à 0,0 m",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-03",
  },
  {
    code: "A5",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Gaz RGG3 (P9 à 0,04 m), double EAU-UDE RIZ (0,83 m), HTA 30 kV (0,20 m) & fibre optique : P7–P15 / G4–G5",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-03",
  },
  {
    code: "A6",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Références altimétriques F1/F2 non réconciliées — profondeurs relatives incertaines",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-07",
  },
  {
    code: "A7",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Aucune implantation sûre de grue G1–G6 démontrée (portées 16,9–56,6 m)",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-04",
  },
  {
    code: "A8",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "HT 60/220 kV GRTE (G6 : tension & statut à confirmer) & HTA 30 kV : amorçage / arc mortel",
    probability: null,
    gravity: 4,
    level: "G4 potentiel",
    linkedReserve: "R-04",
  },
  {
    code: "A9",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Fermeture de la 2×2 voies (G3) : impact convois, exploitation et accès des secours",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-05",
  },
  {
    code: "A10",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Talus S2 mesuré à 20,2 % ; portance et stabilité de calage G1/G2 non démontrées",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-03",
  },
  {
    code: "A11",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Mouvements de terrain, tassements et vibrations lors des fondations proches du 42\" Brut",
    probability: 2,
    gravity: 4,
    level: "Majeur",
    linkedReserve: "R-03",
  },
  {
    code: "A12",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Fibre optique active (28 tronçons) : proximité planimétrique jusqu'à 0,1 m (G4)",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-02",
  },
  {
    code: "A13",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Indisponibilités possibles HTA / fibre optique / eau industrielle pendant fouilles et reconnaissances",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-02",
  },
  {
    code: "A14",
    axis: "A",
    axisLabel: "A — Implantation",
    description:
      "Fosses FOSS.1–3 (−2,45 m près S2), buses assainissement : exhaure et tranchées ouvertes",
    probability: 2,
    gravity: 2,
    level: "Modéré",
    linkedReserve: "R-03",
  },
  {
    code: "B0",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Exigence gabarit convois (14,00 m communiqué vs 4,40–4,80 m) & obstacle TPC P5",
    probability: null,
    gravity: 4,
    level: "G4 potentiel",
    linkedReserve: "R-01",
  },
  {
    code: "B1",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Maintenance courante en hauteur près lignes HT et au-dessus des corridors hydrocarbures/gaz",
    probability: 2,
    gravity: 3,
    level: "Modéré",
    linkedReserve: "R-12",
  },
  {
    code: "B2",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Procédure post-EPC de démontage/remontage et transfert à SONATRACH non définie",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-06",
  },
  {
    code: "B3",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Futurs re-levages après départ ENCC : mêmes contraintes G1–G6 & préservation des accès",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-06",
  },
  {
    code: "B4",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Boulons HR (EN 1090-2), contrôle tiers/CTC & garanties (sécurité : Modéré ; juridique R-09 : Majeur)",
    probability: 2,
    gravity: 3,
    level: "Modéré",
    linkedReserve: "R-09",
  },
  {
    code: "B5",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Coûts récurrents et responsabilités transférés à l'exploitant sans DQE consolidé",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-09",
  },
  {
    code: "B6",
    axis: "B",
    axisLabel: "B — Exploitation",
    description:
      "Fermetures de voie induites par la maintenance lourde hors convois (inspections, peinture, appuis)",
    probability: 2,
    gravity: 3,
    level: "Modéré",
    linkedReserve: "R-12",
  },
  {
    code: "C1",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Coactivité engins lourds, bus du personnel et piétons pendant les travaux et relèves (24 mois)",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-05",
  },
  {
    code: "C2",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Rampe U (65,7 m : pente indicative 7,6–9 %), rapport de détour, contournement au sol & PMR",
    probability: 3,
    gravity: 3,
    level: "Majeur",
    linkedReserve: "R-08",
  },
  {
    code: "C3",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Pendant démontage : passerelle indisponible, piétons déviés près des zones de levage",
    probability: 3,
    gravity: 4,
    level: "Critique",
    linkedReserve: "R-05",
  },
  {
    code: "C4",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Variante au sol : risque mortel résiduel véhicule/piéton, gestion poids lourds, pannes et secours",
    probability: 2,
    gravity: 4,
    level: "Majeur",
    linkedReserve: "R-01",
  },
  {
    code: "C5",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Vent, confort piéton sur tablier exposé et prise au vent des écrans / garde-corps",
    probability: 2,
    gravity: 3,
    level: "Modéré",
    linkedReserve: "R-10",
  },
  {
    code: "C6",
    axis: "C",
    axisLabel: "C — Piétons",
    description:
      "Évacuation d'urgence, issue unique / ligne de contrôle unique et intégration SSI",
    probability: 2,
    gravity: 4,
    level: "Majeur",
    linkedReserve: "R-11",
  },
];

export const CONDITIONS = [
  {
    code: "S0",
    echelon: "0",
    content:
      "Confirmation écrite gabarit 14 m, historique convois 5–10 ans, maillon faible itinéraire, délai de libération & déviation.",
    responsible: "Exploitation / Logistique RIZ",
    imputation: "Interne RIZ",
    delay: "J + 3",
  },
  {
    code: "S7a",
    echelon: "0",
    content:
      "Démonstration de principe préliminaire de démontabilité (assemblages EN 1090-2, abaque grue, délais, DQE 1 cycle, R-09).",
    responsible: "ENCC (+ avis Contrats/Juridique)",
    imputation: "Marché EPC",
    delay: "J + 10",
  },
  {
    code: "S1",
    echelon: "1",
    content:
      "Détection géoréférencée 3D des 12 réseaux + sondages manuels + récolements + avis écrits exploitants (1,5–5 M DA indicatifs).",
    responsible: "ENCC / Prestataire agréé + Exploitants",
    imputation: "Selon CPS",
    delay: "J + 20",
  },
  {
    code: "S2",
    echelon: "1",
    content:
      "Réconciliation unique F1/F2, levé ±1 cm, levé du tronçon ~48–60 m sur chaussée 2×2 et profil en long/travers signé.",
    responsible: "ENCC / Géomètre contradictoire",
    imputation: "Selon CPS",
    delay: "J + 15",
  },
  {
    code: "S3",
    echelon: "1",
    content:
      "Tableau d'interfaces par appui (P1–P15), repositionnement hors servitudes exploitants (engagement A-01 au 11/12) + Ascenseur.",
    responsible: "ENCC (visa Exploitants / RIZ)",
    imputation: "Marché EPC",
    delay: "J + 25",
  },
  {
    code: "S4",
    echelon: "1",
    content:
      "Géotechnique, méthodes à faibles vibrations, protection choc P5, protection cathodique 42\", séisme/vent/corrosion et suivi.",
    responsible: "ENCC (contrôle CTC)",
    imputation: "Marché EPC",
    delay: "J + 35",
  },
  {
    code: "S5",
    echelon: "1",
    content:
      "Étude de levage signée (abaques, masses, portance, diffusion sur réseaux), tension/distances HT (GRTE) & coactivité C1.",
    responsible: "ENCC + GRTE + HSE RIZ",
    imputation: "Marché EPC",
    delay: "J + 35",
  },
  {
    code: "S6",
    echelon: "1",
    content:
      "Contrôle/reconception Rampe U (pente/PMR), comptage flux (3 relèves), rapport de détour, cheminements C3 & comparatif 5 options.",
    responsible: "ENCC (Rampe) + Travaux/HSE RIZ (Flux)",
    imputation: "Partagé",
    delay: "J + 30",
  },
  {
    code: "S7b",
    echelon: "1",
    content:
      "Dossier O&M définitif transférable à SONATRACH, critères de réception démontabilité, mission CTC, aire de stockage & R-09.",
    responsible: "ENCC + Juridique + CTC",
    imputation: "Marché EPC",
    delay: "J + 45",
  },
  {
    code: "S8",
    echelon: "Tous",
    content:
      "Cadre HSE complet SONATRACH (dès les sondages S1) : permis, consignations HT/HTA, ATEX, plan d'urgence 42\"/RGG3, secours.",
    responsible: "HSE RIZ + ENCC + Exploitants",
    imputation: "Marché EPC",
    delay: "Continu",
  },
];

export const OPTIONS = [
  {
    code: "Option 0",
    name: "Suppression de la traversée (Prioritaire)",
    principle:
      "Réorganisation des quais de dépose/reprise des bus S2 côté usine/poste pour supprimer le besoin de traverser la 2×2.",
    advantages:
      "Traite le danger à la source (élimination de l'exposition), préserve le gabarit aérien libre.",
    residualRisks:
      "Faisabilité foncière, capacité de retournement des bus, sûreté du Poste S2 et accord Exploitation.",
    priority: "Prioritaire",
  },
  {
    code: "Option 1",
    name: "Passerelle actuelle (esquisse ENCC)",
    principle:
      "Maintien de l'esquisse ENCC sous réserve de levée intégrale de S0 et de S1 à S8.",
    advantages:
      "Séparation physique piétons/véhicules en régime normal (hors démontages).",
    residualRisks:
      "11/15 interfaces réseaux, 0/6 zone de grue, pente Rampe U, délai/coût de démontage et garantie R-09.",
    priority: "Conditionnelle",
  },
  {
    code: "Option 2",
    name: "Implantation décalée / travée mobile",
    principle:
      "Décalage d'axe hors corridors, gabarit relevé (ex. ≥ 7 m si majorité des convois < 7 m) ou travée mobile conçue pour ripage/SPMT.",
    advantages:
      "Réduit fortement la fréquence ou la lourdeur des démontages et évite les nœuds réseaux.",
    residualRisks:
      "Étude de variantes, incidence contractuelle (avenant EPC), détection 3D et coûts à chiffrer.",
    priority: "À instruire",
  },
  {
    code: "Option 3",
    name: "Sécurisation au sol",
    principle:
      "Traversée aménagée : feux asservis aux relèves, barrières levantes automatiques, ralentisseurs, éclairage LED, CCTV, contrôle sûreté.",
    advantages:
      "Gabarit aérien libre 24h/24, peu d'interférences réseaux. Enveloppe 15 à 35 M DA strictement indicative (économie > 225 M DA).",
    residualRisks:
      "RISQUE MORTEL RÉSIDUEL véhicule/piéton (C4) : gestion poids lourds, pannes feux/barrières, accès secours, étude HSE et DQE obligatoires.",
    priority: "Recommandée",
  },
  {
    code: "Option 4",
    name: "Passage inférieur (Mémoire)",
    principle:
      "Franchissement souterrain piéton (dalot béton de faible dénivelé ~3,5 m).",
    advantages: "Gabarit aérien illimité et séparation physique permanente.",
    residualRisks:
      "Faisabilité fortement conditionnée aux 12 réseaux enterrés (dévoiements lourds) et à la nappe/drainage.",
    priority: "Mémoire",
  },
];

export const COSTS = [
  {
    code: "CAPEX",
    label: "Investissement initial marché ENCC (CAPEX)",
    amountMin: 260,
    amountMax: 260,
    hypothesis:
      "Montant marché annoncé, hors avenants éventuels de dévoiement réseaux ou fondations spéciales.",
  },
  {
    code: "OPEX",
    label: "Coût unitaire estimé d'un cycle démontage/remontage",
    amountMin: 6.2,
    amountMax: 13.5,
    hypothesis:
      "Estimation de scénario non consolidée : DQE détaillé exigé de l'ENCC (grutage, fixations, stockage, contrôles, voirie).",
  },
  {
    code: "CYCLES",
    label: "Cumul des seuls cycles sur 10 ans (hypothèse 20 cycles)",
    amountMin: 124,
    amountMax: 270,
    hypothesis:
      "Hypothèse illustrative de 2 cycles/an — fréquence réelle à justifier par l'historique convois S0 sur 5–10 ans.",
  },
  {
    code: "TOTAL",
    label: "TOTAL CUMULÉ SUR 10 ANS (investissement + 20 cycles)",
    amountMin: 384,
    amountMax: 530,
    hypothesis:
      "Somme non actualisée, sous réserve d'une même base fiscale et hors maintenance courante.",
  },
];

export const STOP_POINTS = [
  {
    code: "PA-1",
    title: "Terrassements / Sondages",
    content:
      "Aucune fouille mécanique ni excavation sur site avant levée de S1 (détection 3D et avis exploitants) et visa HSE (S8).",
  },
  {
    code: "PA-2",
    title: "Fondations",
    content:
      "Aucun ferraillage ni coulage de semelle ou exécution de pieu avant levée de S2, S3 (implantation validée par exploitants) et S4 (notes de calcul visées CTC).",
  },
  {
    code: "PA-3",
    title: "Levage et montage",
    content:
      "Aucune amenée de grue gros tonnage ni opération de levage avant levée de S5 (étude de levage signée, distances HT validées GRTE/HSE, plan de circulation et accès secours approuvés).",
  },
  {
    code: "PA-4",
    title: "Mise en service",
    content:
      "Aucune ouverture aux piétons ni réception provisoire avant levée des réserves applicables, essais de réception (y compris critères de démontabilité S7b) et visas HSE / CTC.",
  },
];

export const RAMP_GEOMETRY = [
  {
    code: "4%",
    label: "Pente réglementaire PMR à 4 %",
    denivele: "2,63 m maximum",
    longueur: "125 à 150 m (pour 5 à 6 m de dénivelé)",
    observation: "Emprise incompatible en l'état avec la zone saturée de réseaux.",
  },
  {
    code: "5%",
    label: "Pente maximale admissible à 5 %",
    denivele: "3,29 m maximum",
    longueur: "100 à 120 m (pour 5 à 6 m de dénivelé)",
    observation: "Exige un redécoupage complet de l'accès Nord-Est.",
  },
  {
    code: "7,6–8,4%",
    label: "Dénivelé indicatif actuel (~5,0 à 5,5 m)",
    denivele: "Pente moyenne 7,6 % à 8,4 %",
    longueur: "65,7 m de développement (hors paliers)",
    observation:
      "Supérieure aux standards d'accessibilité ; cotes finies, paliers, largeur utile et rôle PMR de l'ascenseur à certifier.",
  },
];

export const REPO_ASSETS = [
  {
    code: "DOCX",
    label: "Rapports & avis techniques (.docx — 13 fichiers, 43,4 Mo)",
    detail:
      "Avis technique préventif V5.1, dossier d'arbitrage 25-11, rapport département Travaux, rapport d'expertise technique HSE, synthèse de relecture critique, note de position, fiche faisabilité fondations.",
    metric: "43,4 Mo",
    verdict: "Livrables structurés — registre R-01 → R-12 unifié",
  },
  {
    code: "PDF",
    label: "Avis techniques PDF (.pdf — 9 fichiers, 7,8 Mo)",
    detail:
      "Avis technique faisabilité & contraintes souterraines (3 versions), expertise HSE, rapport de synthèse A+B+C, courriel observations sur le levé topographique.",
    metric: "7,8 Mo",
    verdict: "Sources contradictoires de l'analyse",
  },
  {
    code: "PY",
    label: "Scripts Python / Blender (.py — 38 fichiers, 0,7 Mo)",
    detail:
      "Générateurs bpy paramétriques (maquette passerelle, relief réel MNT, rendu réseaux codes couleur, simulation fouilles/grutage, HUD), parseurs DXF (parse_dxf, inspect_dxf, extract_passerelle), générateurs de rapports (generer_fiche, generer_note_position, generer_synthese), compare_topo / corriger_topo_blender.",
    metric: "38 scripts",
    verdict: "Chaîne d'ingénierie scriptée et reproductible",
  },
  {
    code: "DXF",
    label: "Données CAO (.dxf — plan de masse 12,5 Mo)",
    detail:
      "passerelle -Plan Masse2.dxf : 15 axes d'appuis, 12 calques réseaux, poteaux béton carrés, 1 288 positions de garde-corps, 62 arbres, stade géoréférencé. Plus topoexport_3D_modeling.dxf (9 courbes de niveau réelles, 24 axes de routes, voie ferrée).",
    metric: "12,5 Mo",
    verdict: "Repères non concordants entre les deux DXF",
  },
  {
    code: "JSON",
    label: "Extractions vectorielles (.json — 11 fichiers, 16,4 Mo)",
    detail:
      "doc_2D.json, doc_3D.json, mnt_1m.json, passerelle_entities.json (8 Mo), passerelle_reelle.json (169 Ko).",
    metric: "16,4 Mo",
    verdict: "Base de l'analyse quantitative planimétrique",
  },
  {
    code: "BLEND",
    label: "Maquettes BIM (.blend / .blend1 — 19 fichiers)",
    detail:
      "maquette_passerelle_s2, maquette_projet_reel, relief_reel_S2, maquette_chantier_reseaux, maquette_finale_HUD, scene_passerelle_MNT_S2.glb.",
    metric: "19 fichiers",
    verdict: "Maquettes conceptuelles — visuels de démonstration",
  },
  {
    code: "RENDERS",
    label: "Rendus & médias (.png 28, .jpg 5, .mp4 3, .kmz 2, .glb 1)",
    detail:
      "renders/, renders_reel/, rendu_reseaux/, rendu_HUD/, rendu_final/ : vues perspectives, plans orthographiques, gros plan rampe en U, profil en long P1→P15.",
    metric: "39 médias",
    verdict: "Support de communication & contradiction",
  },
  {
    code: "CSV",
    label: "Profil en long continu (.csv — 300 points)",
    detail:
      "profil_en_long_continu.csv : distance horizontale, X/Y relatifs et absolus, Z sol (18,40 → 20,73 m), Z tablier et garde au sol (1,48 → 8,80 m) sur 84,0 m.",
    metric: "300 points",
    verdict: "Donnée quantitative exploitée par cette application",
  },
];

export const TOPO_COMPARISON = [
  {
    file: "Original (Desktop)",
    emprise: "435 × 239 m",
    niveaux: "20 → 40 m / courbes 20 m",
    verdict: "CONSERVÉ : seul repère cohérent avec P1 → P15",
  },
  {
    file: "CCDFE5",
    emprise: "633 × 1 667 m",
    niveaux: "0 → 50 m / 5 m, 854 arbres, hydrographie",
    verdict:
      "Repère différent (courbes 45 m au poste au lieu de 35–40 m)",
  },
  {
    file: "F85FE7",
    emprise: "622 × 431 m",
    niveaux: "15 → 50 m / 5 m, 259 arbres",
    verdict: "Repère différent (aucune courbe près du poste)",
  },
  {
    file: "MNT_S2_courbes_1m",
    emprise: "−143 → 155 / −274 → 141",
    niveaux: "1 m (3 955 sommets)",
    verdict:
      "2D (Z = 0, aucun code 38 ni cote) et ne couvre pas le stade",
  },
];

export const GEOREF = {
  note: "Le stade n'était dans aucun DXF. Sa position a été géoréférencée via Google Maps (confirmée dans Google Earth Pro) avec deux points de contrôle.",
  points: [
    {
      site: "Poste de contrôle S2",
      lat: 35.8060458,
      lon: -0.2617112,
      dxf: "X 81,83 / Y 27,14",
    },
    {
      site: "Stade SONATRACH",
      lat: 35.8077301,
      lon: -0.2619534,
      dxf: "X 59,96 / Y 214,64",
    },
  ],
  ecart: "Écart réel : 187,5 m au Nord et 21,9 m à l'Ouest du poste (l'estimation initiale depuis la photo sous-estimait de ~42 m).",
  transform:
    "lat = 35,8060458 + (Y − 27,14)/111320 ; lon = −0,2617112 + (X − 81,83)/90236",
};

export const RECALAGE =
  "Test de recalage MNT → topo site : distance minimale de 53 à 208 m entre les sommets des deux jeux de courbes. Aucun point de contrôle commun exploitable → pas de fusion possible sans transformation fournie.";

export const PROFILE_POINTS = (profileSample as Record<string, number>[]).map(
  (row, index) => ({
    seq: index,
    distanceM: row.distance_horiz_m,
    xAbs: row.x_abs,
    yAbs: row.y_abs,
    zSol: row.z_sol_m,
    zTablier: row.z_tablier_m,
    gardeM: row.garde_au_sol_m,
  }),
);

/* ----------------------------------------------------------------------- */
/* Analyse critique — démonstration ABC (RIZ/DT/S2-2026-DEM-01)             */
/* ----------------------------------------------------------------------- */

export const ABC_THESIS =
  "Parce que la passerelle est conçue démontable pour laisser passer des convois de 14,00 m, elle sera absente pendant chaque démontage ; or, pendant son absence, le piéton retraverse au sol — exactement là et comme aujourd'hui — mais cette fois au milieu des grues, des charges suspendues et du chantier. L'ouvrage ne supprime donc pas le risque piéton : il l'interrompt, et à chaque interruption il l'aggrave.";

export const ABC_PREMISES = [
  {
    code: "P1",
    text: "La passerelle du marché est démontable : c'est la fonction annoncée par l'esquisse et le contrat.",
    piece: "Esquisse ENCC 24/11 ; R-06 / S7a",
  },
  {
    code: "P2",
    text: "Des convois de 14,00 m doivent passer sur l'axe S2, sous un tirant d'air de 4,40 à 4,80 m : le passage exige donc de libérer le corridor.",
    piece: "B0* ; S0 (à confirmer par écrit sous 48 h)",
  },
  {
    code: "P3",
    text: "Passages de convois + ouvrage démontable ⇒ cycles répétés de démontage/remontage, dont la fréquence découle de l'historique convois.",
    piece: "S0 ; R-06",
  },
  {
    code: "P4",
    text: "À chaque cycle, la passerelle est indisponible : trois durées distinctes (demande → libération du corridor ; fermeture réelle de la 2×2 ; indisponibilité piéton), scénario 7 à 12 jours, soit 140 à 240 jours cumulés pour 20 cycles.",
    piece: "Avis V5.1 §6.1",
  },
  {
    code: "P5",
    text: "Pendant cette indisponibilité, le piéton retraverse au sol — à proximité de grues 300–400 T, de charges suspendues, du stockage et des transports, alors qu'aucune des 6 zones de grutage n'est démontrée sûre et que la seule zone utilisable (G3) est sur la 2×2 voies.",
    piece: "A7 / R-04 ; C3 / R-05",
  },
  {
    code: "P6",
    text: "La réalisation dure 24 mois (hypothèse à confirmer par le planning ENCC), avec coactivité engins lourds, bus du personnel et piétons aux relèves (plus de 2 190 pics, hypothèse).",
    piece: "C1 / R-05",
  },
];

export const ABC_DEMONSTRATION = [
  {
    code: "E0",
    title: "Situation de référence (aujourd'hui, sans passerelle)",
    formula: "E0",
    body: "Le piéton traverse la 2×2 voies au sol, sous le trafic industriel (bus, camions), sans zone de levage, sans charge suspendue, sans chantier. C'est le risque que le projet veut supprimer.",
    verdict: "Référence",
  },
  {
    code: "EA",
    title: "Axe A — Pendant la réalisation (24 mois, hyp.)",
    formula: "EA = E0 + E chantier",
    body: "Les flux piétons sont maintenus ou déplacés en périphérie, au contact des terrassements, des camions et des grues, aux relèves de jour et de nuit (angles morts, traversées improvisées, évacuations bloquées).",
    verdict: "EA > E0 — exposition supérieure pendant deux ans",
  },
  {
    code: "EB",
    title: "Axe B — Pendant chaque cycle de démontage/remontage",
    formula: "EB = E0 + E levage",
    body: "La passerelle disparaît plusieurs jours : le piéton retrouve intact le risque E0, augmenté de celui du levage (grues 300–400 T, charges suspendues). 20 cycles sur 10 ans = 20 fois ce surplus, soit 140 à 240 jours cumulés de traversée au sol en zone de levage.",
    verdict: "EB > E0 — répété à chaque cycle",
  },
  {
    code: "EC",
    title: "Axe C — Pendant l'exploitation normale",
    formula: "EC = E0 × (1 − taux d'usage) + E propre",
    body: "La passerelle ne réduit E0 que si elle est réellement utilisée : parcours de 84 m, dénivelé 5,0–5,5 m, pente 7,6–8,4 % non conforme PMR, vent à +33,6 m, issue unique. Le bénéfice est partiel et suspendu pendant chaque cycle.",
    verdict: "Réduction partielle et interrompue",
  },
];

export const ABC_CONCLUSION =
  "Telle que conçue — démontable — la passerelle ne supprime pas le risque piéton : elle l'interrompt. Et à chaque interruption, le piéton retrouve exactement le risque qu'on voulait lui retirer, augmenté de celui des grues. Une infrastructure de sécurisation ne doit pas créer, pendant sa construction, son exploitation ou sa maintenance, de nouveaux risques mécaniques et opérationnels supérieurs aux risques qu'elle est destinée à prévenir. Sur les axes A et B, c'est pourtant, en l'état, l'effet démontré de la conception proposée.";

export const ABC_ROBUSTNESS =
  "L'inégalité EB > E0 ne dépend d'aucun chiffre : elle tient au seul fait que, pendant un cycle, le piéton traverse au sol et que des levages lourds ont lieu au même endroit. Les valeurs (24 mois, 7–12 jours, nombre de cycles) ne changent pas le sens de l'inégalité, seulement son ampleur. La démonstration est donc robuste même avant consolidation des hypothèses.";

export const ABC_LIMITS = [
  "E0 n'est pas encore mesuré : le comptage sur trois relèves (S6) donnera le taux d'usage réel et le rapport de détour ; cela change l'ampleur du bénéfice de l'axe C, pas le sens des inégalités A et B.",
  "« 24 mois » et « 2 190 pics de relève » sont des hypothèses : planning ENCC et régime de relève à produire.",
  "La fréquence des cycles découle de l'historique convois (S0) : c'est elle qui fixe le nombre de répétitions de EB.",
  "Le rapport ne déclare aucune infaisabilité : il constate que, telle que conçue, la fonction démontable produit l'effet décrit, et que d'autres conceptions (surélevée, mobile, non démontable avec déviation, suppression de traversée) ne le produisent pas.",
];

export const CONTRACT_QUESTIONS = [
  {
    code: "C-01",
    question:
      "Le programme et le CPS/CCAP imposaient-ils explicitement le gabarit de 14,00 m et la fonction démontable ?",
    enjeu:
      "Détermine si la mise en conformité relève du périmètre forfaitaire ENCC ou d'un avenant.",
  },
  {
    code: "C-02",
    question:
      "Comment le marché répartit-il le risque des données de site, des reconnaissances topographiques et des réseaux enterrés ?",
    enjeu:
      "En marché EPC, la vérification des données de site et l'adaptation des fondations incombent en principe à l'entrepreneur, sauf clause dérogatoire.",
  },
  {
    code: "C-03",
    question:
      "Quel est le délai contractuel de réponse du Maître d'Ouvrage aux documents soumis par l'ENCC ?",
    enjeu:
      "POINT URGENT : un silence au-delà du délai contractuel peut valoir approbation tacite. Les réserves R-01 à R-12 doivent être notifiées formellement sans attendre la fin de l'arbitrage interne.",
  },
  {
    code: "C-04",
    question:
      "Quelles sont les conséquences contractuelles, délais et coûts (avenant, ordre de modification, résiliation ou réclamation ENCC) des options 2 et 3 ?",
    enjeu:
      "Indispensable pour éclairer l'arbitrage MOA et maîtriser les commandes ou fabrications irréversibles. Une réserve technique ne vaut pas ordre de modification.",
  },
];

export const PIECES_REFERENCE = [
  {
    code: "P1",
    title: "Fichier CAO passerelle -Plan Masse2.dxf (export 2D du fond ENCC du 24/11/2026 — repère local Revit +21,25°)",
    usage:
      "Source unique des extractions vectorielles (12 calques réseaux à Z = 0,000 m, 15 appuis P1–P15, bloc Ascenseur A-EQPM). Authenticité et géoréférencement à viser contradictoirement.",
  },
  {
    code: "P2",
    title: "Plan de masse ENCC (passerelle -Plan Masse2.dwg / PASSERELLE_PLAN_MASSE_REEL.dwg — Ind. A, 24/11/2026, AC1027)",
    usage:
      "Même fond CAO natif que P1 (ne constitue pas une seconde confirmation indépendante) : géométrie 25,00 + 38,77 m + Rampe U, 251 points ALT, fosses FOSS.1–3, voie ferrée CHF.1–8.",
  },
  {
    code: "P3",
    title: "Dossier de réunion technique du 26/11/2026 (Département Travaux RIZ — suivi des réserves R-01 à R-06)",
    usage:
      "Consigne que les tracés et profondeurs des réseaux restent à confirmer par récolements certifiés et investigations terrain (réserve R-02).",
  },
  {
    code: "P4",
    title: "Référentiel topographique interne : levé contradictoire ±1 cm (22/11/2026), MNT, familles altimétriques F1/F2",
    usage:
      "Réconciliation contractuelle d'une unique référence altimétrique exigée avant études d'exécution (réserve R-07).",
  },
  {
    code: "P5",
    title: "Note d'analyse interne — Cycle de démontage/remontage et transférabilité post-EPC (26/11/2026)",
    usage:
      "Instruction des contraintes opérationnelles après départ de l'ENCC ; à confronter aux dispositions du marché EPC et du CPS/CCAP.",
  },
  {
    code: "P6",
    title: "Pré-analyse géométrique interne des 15 appuis (P1–P15) et 6 emprises de grutage (G1–G6) sur base P1",
    usage:
      "Contrôle de suivi MOA (ne se substitue pas aux études de l'entrepreneur) ; à confirmer par détection 3D et étude de levage signée.",
  },
  {
    code: "P7",
    title: "Compte rendu de séance technique avec l'ENCC du 26/11/2026 — Engagement daté A-01",
    usage:
      "Engagement pris par l'ENCC de remettre une revue d'implantation des semelles pour le 11/12/2026 (statut suivi : attendu / à vérifier dès réception).",
  },
  {
    code: "P8",
    title: "Rapport d'expertise technique & HSE du 26/11/2026 (12 pages, document interne non signé)",
    usage:
      "Analyse de convergence sur les conflits réseaux, le gabarit convois et les contraintes de levage.",
  },
];

export const ARBITRATION_DECISIONS = [
  {
    code: "Décision n° 1",
    title: "Suspension immédiate de la passerelle aérienne ENCC",
    body: "Refuser le visa « Bon Pour Exécution » de l'ouvrage aérien en l'état et écarter définitivement l'approche « passerelle démontable », incompatible avec la sécurité des réseaux actifs et la disponibilité de l'axe logistique d'Arzew.",
  },
  {
    code: "Décision n° 2",
    title: "Lancement de l'Option 1 (Sécurisation globale au sol — Recommandée)",
    body: "Réorganiser les points de dépose/reprise des bus du personnel au Poste S2 pour supprimer au maximum la traversée à pied de la 2×2 voies, et équiper le passage résiduel d'un dispositif industriel complet (feux tricolores synchronisés aux créneaux de relève, barrières levantes automatiques, ralentisseurs normalisés, éclairage LED renforcé, vidéosurveillance et contrôle sûreté permanent). Coût estimé : 15 à 35 M DA (économie > 225 M DA), gabarit aérien illimité 24h/24 et zéro conflit réseaux.",
  },
  {
    code: "Décision n° 3",
    title: "Alternative dénivelée éventuelle (Option 2 — Passage inférieur sous réserve)",
    body: "Si un franchissement dénivelé est maintenu à terme, privilégier exclusivement l'étude comparative d'un passage souterrain piéton (dalot/trémie béton de faible dénivelé ~3,5 m), seul ouvrage préservant un ciel aérien infini, sous condition stricte d'un levé 3D géoréférencé et d'une étude de faisabilité de dévoiement des réseaux enterrés.",
  },
];

export const FINAL_VERDICT = {
  title: "CONCLUSION PROPOSÉE — AVIS DÉFAVORABLE À LA VALIDATION DE L'ESQUISSE EN L'ÉTAT",
  body: "La conception proposée par l'ENCC ne peut pas être considérée comme techniquement démontrée à ce stade. Le présent avis ne prononce pas l'infaisabilité définitive d'une passerelle sur ce site et ne vaut pas validation anticipée d'une variante au sol. Il établit que des verrous majeurs — exigence logistique du corridor S2 (S0), 12 réseaux sans profondeur Z connue, 11 intersections planimétriques potentielles sur 15 appuis, absence de méthode de levage démontrée, pente de la rampe en U et transférabilité post-EPC de la démontabilité — doivent être levés par pièces justificatives et arbitrages préalables avant toute validation des études d'exécution — Bon Pour Exécution (BPE).",
  posture:
    "L'avis technique instruit les faits et formule des conditions vérifiables ; l'arbitrage technique, financier et contractuel relève exclusivement du Maître d'Ouvrage (Direction Régionale Industrielle d'Arzew — RIZ) et des structures habilitées.",
  alerte:
    "Tant que les conditions de coactivité sur 24 mois (plus de 2 190 pics de relève et déplacement des bus devant le Poste S2) et les cheminements provisoires des cycles futurs ne sont pas démontrés, la réalisation puis chaque cycle de démontage/remontage exposent le personnel piéton à un risque grave, voire mortel, nettement supérieur à la situation actuelle sans passerelle.",
};

export const PV_CLAUSES = [
  {
    code: "1",
    title: "Constat sur les données et réseaux",
    body: "Les intersections identifiées sur le fichier CAO constituent des présomptions planimétriques (Z = 0,000 m) ; la confirmation tridimensionnelle des réseaux, des profondeurs et du profil de chaussée reste attendue. Les réserves R-01 à R-12 demeurent ouvertes jusqu'à remise des pièces justificatives et avis écrits des exploitants concernés.",
  },
  {
    code: "2",
    title: "Démontabilité et transférabilité post-EPC",
    body: "La fonction démontable doit être justifiée par un cycle complet réellement transférable à SONATRACH ou à une entreprise tierce après réception : moyens de levage, trois durées d'indisponibilité, stockage pérenne, assemblages conformes à l'EN 1090-2, contrôles/CTC, maintien des garanties et régime décennal (R-09), cheminement piéton provisoire et DQE consolidé. À défaut, la fonctionnalité demeure non démontrée.",
  },
  {
    code: "3",
    title: "Sauvegarde procédurale et contractuelle",
    body: "Le présent procès-verbal retrace les échanges et engagements de séance. Il ne vaut ni approbation globale des études, ni visa Bon Pour Exécution (BPE), ni instruction de démarrage des travaux physiques, ni ordre de modification ou avenant au marché EPC. Toute décision relève exclusivement des autorités habilitées selon le contrat.",
  },
  {
    code: "4",
    title: "Responsables, délais et points d'arrêt",
    body: "Les conditions suspensives S0 à S8 sont assorties d'un responsable et d'un délai cible pour chaque livrable ; à défaut de remise complète dans le délai, la condition est réputée non satisfaite et le point d'arrêt chantier correspondant (PA-1 à PA-4) demeure maintenu.",
  },
  {
    code: "5",
    title: "Consolidation financière par DQE",
    body: "Les projections de coûts cumulés sur 10 ans (investissement initial + cycles récurrents) s'entendent sous hypothèse explicite de fréquence de passage ; elles seront consolidées sur une base fiscale homogène à partir d'un Détail Quantitatif Estimatif (DQE) d'un cycle complet fourni par l'ENCC et de l'historique convois certifié par l'Exploitation.",
  },
  {
    code: "6",
    title: "Unicité du registre officiel des réserves",
    body: "Le registre R-01 à R-12 du présent Avis Technique Préventif V5.1 constitue le registre officiel unique du projet ; toute référence à une réserve en séance ou dans un courrier s'entend au sens de ce registre, selon le tableau de correspondance figurant en Annexe 2.",
  },
];

export const META_ANALYSIS = {
  strengths: [
    "Traçabilité complète : registre unifié R-01 → R-12, conditions S0 → S8, points d'arrêt PA-1 → PA-4, correspondances en annexe pour éviter toute ambiguïté de numérotation.",
    "Chaîne quantitative scriptée : extractions DXF reproductibles (parse_dxf, extract_passerelle), distances mesurées depuis les axes des poteaux, profil en long de 300 points.",
    "Démonstration logique indépendante des chiffres : l'inégalité EB > E0 tient à la seule coexistence piéton/levage, robuste avant consolidation des hypothèses.",
    "Posture d'instruction assumée : l'avis instruit les faits et formule des conditions vérifiables sans usurper l'arbitrage du Maître d'Ouvrage.",
    "Contrôle qualité des données : refus documenté de fusionner les levés non recalables (écart 53–208 m), géoréférencement à deux points de contrôle.",
  ],
  weaknesses: [
    "Fond documentaire unique : les extractions reposent sur un seul fichier CAO (P1) ; P2 est le même fond natif et ne constitue pas une seconde confirmation indépendante.",
    "Présomptions planimétriques : 12 calques réseaux à Z = 0,000 m — les collisions « 0 m » ne sont pas des preuves de collision 3D (réserve R-02).",
    "Hypothèses non consolidées : masse de travée 45–70 T, grue 300–400 T, durées 7–12 j, coûts 6,2–13,5 M DA/cycle — ordres de grandeur à confirmer par DQE.",
    "Tronçon topographique de ~48–60 m sur la 2×2 voies sans points levés et 2 stations sans coordonnées (X, Y, Z).",
    "Versions multiples de documents (avis V1 → V5.1, trois variantes de l'avis faisabilité) : risque de confusion sans gestion stricte des indices.",
  ],
};
