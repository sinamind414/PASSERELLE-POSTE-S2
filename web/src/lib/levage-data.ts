/**
 * Faisabilité du levage — données reprises du dossier PASSERELLE-POSTE-S2.
 * Sources : Avis technique préventif V5.1 (§5), Rapport d'expertise technique HSE
 * (section 5), note de position POS-01, fiche FON-01 et synthèse de relecture
 * critique du 28/11/2026, courriel de la Direction Technique sur les ouvrages
 * souterrains.
 */

/** Rayon repère de l'hypothèse dossier (grue mobile 300–400 T) — indicatif, non normatif. */
export const REF_RADIUS_M = 26;
/** Masse repère haute du dossier pour la travée entière de 38,77 m (t). */
export const REF_MASS_T = 70;
/** Moment repère indicatif du dossier : 70 T à 26 m = 1 820 t·m. */
export const REF_MOMENT_TM = REF_MASS_T * REF_RADIUS_M;
const GRAVITY = 9.81;

export type PadStatus = "intangible" | "negociable" | "aerien";
export type ZoneLock = "hydrocarbure" | "negociable" | "ligne-ht";

export type LiftZone = {
  code: string;
  label: string;
  coords: string;
  porteeM: number;
  pads: { network: string; distance: string; status: PadStatus }[];
  extra: string;
  expertVerdict: string;
  lock: ZoneLock;
  status: string;
  reading: string;
};

export const LIFT_ZONES: LiftZone[] = [
  {
    code: "G1",
    label: "Talus Ouest S2",
    coords: "DXF (65,0 ; 38,0)",
    porteeM: 33.8,
    pads: [
      { network: "42\" Brut", distance: "0,0 m", status: "intangible" },
      { network: "EAU-DRE", distance: "0,9 m", status: "intangible" },
      { network: "HTA 30 kV", distance: "1,4 m", status: "intangible" },
    ],
    extra: "Talus à 20,2 % : portance et stabilité de calage non démontrées.",
    expertVerdict: "IMPOSSIBLE — poinçonnement 42\"",
    lock: "hydrocarbure",
    status: "NON VALIDÉE — patin sur le 42\" Brut (ouvrage non déplaçable)",
    reading:
      "Fermée à cette position. Le patin porte sur la conduite hydrocarbures, sur un talus raide. Pas d'issue sans accord écrit de l'exploitant du 42\" et pont de charge calculé.",
  },
  {
    code: "G2",
    label: "Talus Est S2",
    coords: "DXF (98,0 ; 40,0)",
    porteeM: 32.1,
    pads: [
      { network: "42\" Brut", distance: "0,0 m", status: "intangible" },
      { network: "EAU-DRE", distance: "0,0 m", status: "intangible" },
      { network: "Fibre optique", distance: "2,7 m", status: "intangible" },
    ],
    extra: "Talus à 20,2 %.",
    expertVerdict: "IMPOSSIBLE — 2 réseaux écrasés",
    lock: "hydrocarbure",
    status: "NON VALIDÉE — patins sur le 42\" Brut et l'EAU-DRE",
    reading:
      "Fermée à cette position, pour les mêmes raisons que G1 : conduite hydrocarbures sous le patin et talus.",
  },
  {
    code: "G3",
    label: "Chaussée 2×2 voies / TPC",
    coords: "DXF (65,0 ; 71,0)",
    porteeM: 16.9,
    pads: [
      { network: "HTA 30 kV", distance: "0,0 m", status: "intangible" },
      { network: "Câbles BT du TPC", distance: "0,5 m", status: "intangible" },
    ],
    extra: "Coupure totale de la 2×2 voies pendant l'opération (scénario 7 à 12 jours).",
    expertVerdict: "IMPOSSIBLE — bloque l'axe ZIA",
    lock: "negociable",
    status: "NON VALIDÉE — seule zone dans le rayon, mais ferme la 2×2 voies",
    reading:
      "Seule position dans le rayon de 26 m, mais aucun réseau n'étant déplaçable, ses patins sur le 30 kV (0 m) et le BT (0,5 m) exigent des ponts de charge lourds, des visas écrits exploitants et la fermeture de la 2×2 voies.",
  },
  {
    code: "G4",
    label: "Placette Nord-Est (ouest)",
    coords: "DXF (65,0 ; 94,0)",
    porteeM: 31.2,
    pads: [
      { network: "Gaz RGG3", distance: "0,0 m", status: "intangible" },
      { network: "Fibre optique", distance: "0,1 m", status: "intangible" },
      { network: "HTA 30 kV", distance: "2,0 m", status: "intangible" },
      { network: "EAU-UDE RIZ", distance: "2,4 m", status: "intangible" },
    ],
    extra: "Zone concernée par le projet de réhabilitation RGG3.",
    expertVerdict: "IMPOSSIBLE — patins sur gaz RGG3",
    lock: "hydrocarbure",
    status: "NON VALIDÉE — patin sur le gaz RGG3 (ouvrage non déplaçable)",
    reading:
      "Fermée à cette position. L'avis V5.1 demande une position alternative, à rechercher après détection 3D.",
  },
  {
    code: "G5",
    label: "Emprise de la Rampe en U",
    coords: "DXF (106,0 ; 94,5)",
    porteeM: 36.5,
    pads: [
      { network: "Gaz RGG3", distance: "0,0 m", status: "intangible" },
      { network: "Double EAU-UDE RIZ", distance: "0,0 m", status: "intangible" },
    ],
    extra: "La grue occupe l'emprise de la rampe : celle-ci ne peut être montée qu'après.",
    expertVerdict: "IMPOSSIBLE — superposition totale",
    lock: "hydrocarbure",
    status: "NON VALIDÉE — patins sur RGG3 et EAU-UDE RIZ, collision Rampe U",
    reading:
      "Fermée à cette position : gaz sous le patin et conflit de phasage avec la rampe.",
  },
  {
    code: "G6",
    label: "Parking Nord / stockage",
    coords: "DXF (106,0 ; 118,5)",
    porteeM: 56.6,
    pads: [
      { network: "Ligne HT 60/220 kV GRTE", distance: "0,0 m (patin) · 1,2 m (axe)", status: "aerien" },
      { network: "EAU-DRE", distance: "0,0 m", status: "intangible" },
    ],
    extra: "Tension (60 ou 220 kV) et statut (existante ou projetée) à confirmer par GRTE.",
    expertVerdict: "IMPOSSIBLE — arc HT + hors portée",
    lock: "ligne-ht",
    status: "NON VALIDÉE — sous la ligne HT 60/220 kV et hors portée",
    reading:
      "Fermée : flèche de grue sous une ligne haute tension, et rayon plus de deux fois supérieur au repère.",
  },
];

export const PAD_STATUS_LABEL: Record<PadStatus, string> = {
  intangible: "Non déplaçable",
  negociable: "Sous pont de charge",
  aerien: "Ligne aérienne",
};

export const LOCK_LABEL: Record<ZoneLock, string> = {
  hydrocarbure: "Patin sur ouvrage hydrocarbure",
  negociable: "Ponts de charge + coupure 2×2",
  "ligne-ht": "Sous ligne HT",
};

/* ----------------------------------------------------------------------- */
/* Calculs                                                                  */
/* ----------------------------------------------------------------------- */

/** Moment de charge d'un colis (t·m). */
export function loadMoment(massT: number, radiusM: number) {
  return massT * radiusM;
}

/**
 * Part du moment repère consommée par un colis.
 * Repère = travée entière levée à 26 m (hypothèse du dossier). Modèle à moment
 * constant : c'est un majorant optimiste, la capacité réelle d'une grue chute
 * plus vite que 1/R aux grands rayons.
 */
export function reachRatio(radiusM: number, massT: number, segments: number) {
  const parcelT = massT / Math.max(1, segments);
  return (parcelT * radiusM) / REF_MOMENT_TM;
}

/**
 * Contrainte transmise à un réseau enterré sous un patin, diffusion 2:1.
 * q = P·g / (B + z)² — formule de la fiche FON-01.
 */
export function diffusedPressureKpa(padLoadT: number, plateM: number, depthM: number) {
  const side = plateM + depthM;
  return (padLoadT * GRAVITY) / (side * side);
}

export type PressureBand = { key: "critique" | "eleve" | "attenue"; label: string };

/** Grille de lecture indicative, calée sur les qualificatifs de la fiche FON-01. */
export function pressureBand(kpa: number): PressureBand {
  if (kpa >= 100) return { key: "critique", label: "Critique" };
  if (kpa >= 40) return { key: "eleve", label: "Très élevée" };
  return { key: "attenue", label: "Atténuée" };
}

export const SCENARIO_LIMITS = {
  massT: { min: 20, max: 120, step: 1 },
  segments: { min: 1, max: 4 },
  padLoadT: { min: 40, max: 160, step: 5 },
  plateM: [2, 3, 4],
  depthM: { min: 0.5, max: 4, step: 0.1 },
} as const;

export const SCENARIO_PRESETS = [
  { label: "Réseaux à −1,0 m, plaque 2×2", massT: 70, segments: 1, padLoadT: 120, plateM: 2, depthM: 1 },
  { label: "Réseaux à −2,0 m, plaque 3×3", massT: 70, segments: 1, padLoadT: 120, plateM: 3, depthM: 2 },
  { label: "Réseaux à −3,5 m, plaque 3×3", massT: 70, segments: 1, padLoadT: 120, plateM: 3, depthM: 3.5 },
];

/** Valeurs publiées par la fiche FON-01 (100 à 120 T par patin) — sert de contrôle. */
export const DOSSIER_PRESSURES = [
  { depth: "−1,0 m", plate2: "109–131", plate3: "61–74", qualif: "Critique" },
  { depth: "−2,0 m", plate2: "61–74", plate3: "39–47", qualif: "Très élevée" },
  { depth: "> −3,5 m", plate2: "32–39", plate3: "23–28", qualif: "Atténuée" },
];

export const NETWORK_DEPTHS = [
  { family: "BT, fibre optique, HTA 30 kV", depth: "−0,80 à −1,30 m" },
  { family: "42\" Brut, gaz RGG3, EAU-UDE RIZ, EAU-DRE", depth: "−1,20 à −2,20 m" },
];

/* ----------------------------------------------------------------------- */
/* Solutions                                                                */
/* ----------------------------------------------------------------------- */

export type Lever = {
  code: string;
  title: string;
  origin: "Dossier" | "Piste à instruire";
  principle: string;
  solves: string;
  remains: string;
  needs: string;
};

/** Leviers pour rendre UN levage faisable (la passerelle est conservée). */
export const LIFT_LEVERS: Lever[] = [
  {
    code: "A1",
    title: "Lever depuis G3, sous fermeture programmée de la 2×2",
    origin: "Dossier",
    principle:
      "Installer la grue sur la chaussée, seule position dans le rayon repère (16,9 m), pendant une fenêtre de coupure négociée avec l'Exploitation.",
    solves: "La portée, et l'absence d'ouvrage hydrocarbure sous les patins.",
    remains:
      "La fermeture de l'axe (scénario 7 à 12 jours), le câble HTA 30 kV sous un patin et les câbles BT à 0,5 m.",
    needs:
      "Étude de levage signée (S5), fenêtre validée par l'Exploitation, accès des secours maintenu, accord du propriétaire du 30 kV.",
  },
  {
    code: "A2",
    title: "Ponts de charge sous les patins",
    origin: "Dossier",
    principle:
      "Remplacer les simples plaques par des structures qui enjambent le réseau et reportent la charge de part et d'autre. La fiche FON-01 refuse les plaques seules sous 100 T par patin.",
    solves: "La contrainte transmise au réseau, qui peut être ramenée sous le seuil accepté par l'exploitant.",
    remains:
      "La servitude du 42\" Brut et du gaz : l'accord écrit de l'exploitant reste nécessaire, et il n'est pas acquis.",
    needs: "Détection 3D (S1), calcul de diffusion et d'ovalisation, avis écrits des exploitants.",
  },
  {
    code: "A3",
    title: "Déplacer les patins après détection 3D",
    origin: "Dossier",
    principle:
      "Les six zones sont des emprises de 10 × 10 m testées à des points fixes. Une fois les réseaux localisés en X, Y, Z, chercher des positions où les quatre patins tombent entre les couloirs.",
    solves: "Potentiellement les conflits de G4 et G5, pour lesquelles l'avis V5.1 demande une position alternative.",
    remains:
      "Rien ne garantit qu'une telle position existe : la note POS-01 décrit le site comme un couloir de servitudes enterrées.",
    needs: "Détection géoréférencée et sondages manuels (S1), puis nouvelle étude de levage.",
  },
  {
    code: "A4",
    title: "Poser la travée en tronçons",
    origin: "Piste à instruire",
    principle:
      "Diviser la travée de 38,77 m en deux ou trois colis. Chaque levage est plus léger : grue plus petite, réactions aux patins plus faibles.",
    solves: "La portée (voir le calculateur) et une partie de la charge sur les réseaux.",
    remains:
      "Il faut un appui provisoire ou un assemblage en hauteur, or le terre-plein central abrite des câbles BT à 0,35 m de P5. Plus de levages, donc plus de coupures.",
    needs: "Reprise de la conception de la travée par l'ENCC et vérification des états provisoires.",
  },
  {
    code: "A5",
    title: "Mise en place sans grue lourde : ripage ou remorques modulaires",
    origin: "Dossier",
    principle:
      "Assembler la travée au sol puis la translater ou la lever sur remorques automotrices depuis la chaussée. L'avis V5.1 cite ces moyens pour une structure réellement démontable.",
    solves:
      "Les charges ponctuelles de 80 à 120 T : l'effort est réparti sur de nombreux essieux, et la ligne HT n'est plus concernée.",
    remains: "Une coupure de la 2×2 reste nécessaire, et une aire d'assemblage est à trouver.",
    needs: "Travée conçue pour ce mode de pose, donc incidence contractuelle sur le marché EPC (question C-04).",
  },
];

export type NoCraneOption = {
  code: string;
  title: string;
  principle: string;
  gain: string;
  remains: string;
};

/** Solutions qui suppriment le besoin de levages répétés. */
export const NO_REPEAT_OPTIONS: NoCraneOption[] = [
  {
    code: "B1",
    title: "Ouvrage fixe à gabarit relevé",
    principle:
      "Abandonner la fonction démontable et relever le tablier. La variante B étudiée au dossier (tablier de +31,85 à +33,64 m) donne 9,98 m et 6,03 m de tirant d'air, contre 4,40 à 4,80 m pour l'esquisse.",
    gain: "Un seul levage, à la construction, au lieu d'un levage à chaque convoi.",
    remains:
      "9,98 m ne laisse pas passer un convoi de 14 m : la solution dépend de la réponse S0 ou d'une déviation permanente. Les fondations restent à réimplanter hors des couloirs hydrocarbures, et les travées de cette variante (37 et 47 m) sont plus lourdes à lever.",
  },
  {
    code: "B2",
    title: "Option 0 — supprimer la traversée",
    principle:
      "Réorganiser les quais de dépose et de reprise des bus pour que le personnel n'ait plus à traverser la 2×2.",
    gain: "Aucune grue, aucune fondation, gabarit aérien libre. C'est l'option que le dossier classe prioritaire.",
    remains: "Faisabilité foncière, retournement des bus, sûreté du Poste S2 et accord de l'Exploitation : elle doit aussi être démontrée.",
  },
  {
    code: "B3",
    title: "Option 3 — sécuriser la traversée au sol",
    principle:
      "Feux asservis aux relèves, barrières automatiques, ralentisseurs, éclairage et vidéosurveillance. Enveloppe indicative de 15 à 35 M DA.",
    gain: "Aucune grue, très peu d'interférences avec les réseaux.",
    remains: "Un risque résiduel véhicule/piéton, que l'étude HSE doit démontrer acceptable (scénario C4).",
  },
];

export const DECISION_STEPS = [
  {
    code: "1",
    title: "Trancher S0",
    delay: "J + 3",
    body: "L'Exploitation confirme par écrit le gabarit réel des convois, leur fréquence sur 5 à 10 ans, le délai de libération exigé et l'existence d'une déviation. Tant que cette réponse manque, étudier les grues n'a pas d'objet.",
  },
  {
    code: "2",
    title: "Si des convois de 14 m passent sans déviation",
    delay: "Décision MOA",
    body: "La passerelle démontable impose un levage à chaque convoi, depuis G3, route fermée. Le dossier conclut que ce cycle ne peut pas être autorisé : retenir une solution sans grue (B2 ou B3).",
  },
  {
    code: "3",
    title: "Si un ouvrage fixe est acceptable",
    delay: "J + 20 à J + 35",
    body: "Lancer la détection 3D (S1) puis l'étude de levage signée (S5) pour un levage unique : G3 sous fermeture programmée, avec ponts de charge ou pose par remorques modulaires. Réimplanter les appuis hors des couloirs du 42\" et du RGG3.",
  },
  {
    code: "4",
    title: "Dans tous les cas",
    delay: "Continu",
    body: "Le point d'arrêt PA-3 reste en place : aucune amenée de grue avant l'étude de levage signée, les distances HT validées par GRTE et le plan de circulation approuvé.",
  },
];

export const LIFT_SOURCES = [
  "Avis technique préventif V5.1 (27/11/2026) — §5 grutage G1–G6, §6.1 démontabilité, PA-3",
  "Rapport d'expertise technique HSE — section 5, tableau des zones de calage",
  "Note de position RIZ/DT/S2-2026-POS-01 (28/11/2026) — profondeurs et diffusion 2:1",
  "Fiche RIZ/DT/S2-2026-FON-01 (28/11/2026) — matrice selon la profondeur des réseaux",
  "Synthèse de relecture critique (28/11/2026) — « 0/6 démontrée » n'est pas « 0/6 impossible »",
  "Courriel de la Direction Technique — ouvrages hydrocarbures non déplaçables",
  "CONCEPT_V3_TOURS_ET_PENTES.md — variante B, tirants d'air 9,98 m et 6,03 m",
];
