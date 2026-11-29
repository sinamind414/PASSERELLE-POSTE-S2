/**
 * Modèle de faisabilité en fonction de la profondeur des réseaux.
 *
 * Les interfaces planimétriques (distance axe poteau → réseau) proviennent du
 * dossier PASSERELLE-POSTE-S2 : rapport d'implantation, avis technique V5.1 §4,
 * coupes A–A / B–B de la pré-analyse longitudinale, et note POS-01 du 28/11/2026
 * pour les profondeurs.
 *
 * Contrainte impérative du site Arzew (RIZ) : AUCUN des 12 réseaux enterrés
 * n'est déplaçable. Les règles de calcul reprennent la fiche FON-01 (diffusion 2:1,
 * fouille blindée >= 4,5 × 4,5 m, enveloppe horizontale continue entre fouille et
 * bulbe de diffusion afin d'éliminer toute discontinuité sur P1).
 */

export type Family =
  | "hydrocarbures"
  | "gaz"
  | "eau"
  | "electrique"
  | "fibre"
  | "ferroviaire"
  | "equipement";

export type FamilyInfo = {
  label: string;
  short: string;
  minDepth: number;
  maxDepth: number;
  defaultDepth: number;
  /** intangible : réseau enterré non déplaçable sur le site ; surface : contrainte hors profondeur. */
  nature: "intangible" | "surface";
  depthKnown: boolean;
  note: string;
};

export const FAMILIES: Record<Family, FamilyInfo> = {
  hydrocarbures: {
    label: "Conduite hydrocarbures 42\" Brut",
    short: "42\" Brut",
    minDepth: 1.2,
    maxDepth: 2.2,
    defaultDepth: 2,
    nature: "intangible",
    depthKnown: true,
    note: "Non déplaçable ni modifiable — servitude hydrocarbures 5 m et visa écrit exploitant obligatoires.",
  },
  gaz: {
    label: "Gaz RGG3 (projet de réhabilitation)",
    short: "Gaz RGG3",
    minDepth: 1.2,
    maxDepth: 2.2,
    defaultDepth: 2,
    nature: "intangible",
    depthKnown: true,
    note: "Non déplaçable — ouvrage gaz actif suivi sur 50 m par la branche Sud de la rampe en U (P7–P11).",
  },
  eau: {
    label: "Eau industrielle (EAU-DRE, EAU-UDE RIZ)",
    short: "Eau",
    minDepth: 1.2,
    maxDepth: 2.2,
    defaultDepth: 2,
    nature: "intangible",
    depthKnown: true,
    note: "Non déplaçable — double conduite industrielle critique pour les complexes ZIA (P12 à 0,83 m).",
  },
  electrique: {
    label: "Câbles BT et HTA 30 kV",
    short: "Électrique",
    minDepth: 0.8,
    maxDepth: 1.3,
    defaultDepth: 1,
    nature: "intangible",
    depthKnown: true,
    note: "Non déplaçable — câbles sous tension traversant P5 (BT 0,35 m), P6 et P13–P15 (30 kV 0,20–1,19 m).",
  },
  fibre: {
    label: "Fibre optique (28 tronçons actifs)",
    short: "Fibre",
    minDepth: 0.8,
    maxDepth: 1.3,
    defaultDepth: 1,
    nature: "intangible",
    depthKnown: true,
    note: "Non déplaçable — nappe de télécommunications/conduite industrielle active (P6 à 1,96 m, G4 à 0,1 m).",
  },
  ferroviaire: {
    label: "Voie ferrée industrielle (CHF.1–8)",
    short: "Voie ferrée",
    minDepth: 0,
    maxDepth: 0,
    defaultDepth: 0,
    nature: "surface",
    depthKnown: true,
    note: "Ouvrage de surface : le verrou porte sur le gabarit ferroviaire et la décompression du ballast.",
  },
  equipement: {
    label: "Bloc ascenseur A-EQPM",
    short: "Ascenseur",
    minDepth: 0,
    maxDepth: 0,
    defaultDepth: 0,
    nature: "surface",
    depthKnown: false,
    note: "Emprise d'équipement à 0,65 m du 30 kV — périmètre et profondeur non documentés.",
  },
};

export type DepthSettings = {
  /** Côté de la semelle (m). */
  beta: number;
  /** Profondeur du fond de fouille (m, valeur positive). */
  zFond: number;
  /** Charge verticale descendante par appui (T). */
  chargeT: number;
  /** Contrainte admissible par l'exploitant au droit de son réseau (kPa). */
  seuilKpa: number;
  /** Marge de sécurité horizontale (m). */
  marge: number;
  /** Profondeurs retenues par famille (m, valeur positive). */
  depths: Record<Family, number>;
};

export const DEFAULT_SETTINGS: DepthSettings = {
  beta: 3,
  zFond: 2,
  chargeT: 150,
  seuilKpa: 50,
  marge: 0.5,
  depths: {
    hydrocarbures: FAMILIES.hydrocarbures.defaultDepth,
    gaz: FAMILIES.gaz.defaultDepth,
    eau: FAMILIES.eau.defaultDepth,
    electrique: FAMILIES.electrique.defaultDepth,
    fibre: FAMILIES.fibre.defaultDepth,
    ferroviaire: 0,
    equipement: 0,
  },
};

/** Fouille blindée minimale 4,5 × 4,5 m (ou semelle + 1,5 m si beta > 3,0 m). */
export const TRENCH_SIDE = 4.5;
/** Demi-largeur encombrement d'un réseau enterré (m). */
export const NET_HALF_WIDTH = 0.5;
/** Distance minimale à la plateforme ferroviaire pour conclure (m). */
export const RAIL_MIN_DISTANCE = 5;

export const LIMITS = {
  beta: { min: 2.4, max: 3.6, step: 0.1 },
  zFond: { min: 1.5, max: 3, step: 0.1 },
  chargeT: { min: 80, max: 250, step: 5 },
  seuilKpa: { min: 20, max: 120, step: 5 },
  marge: { min: 0, max: 1.5, step: 0.1 },
};

export const DEPTH_PRESETS: { label: string; depth: number }[] = [
  { label: "−1,0 m (couverture faible)", depth: 1 },
  { label: "−2,0 m (tranche gaz / 42\")", depth: 2 },
  { label: "−3,5 m (optimiste)", depth: 3.5 },
  { label: "−5,0 m (très profond)", depth: 5 },
];

/* ----------------------------------------------------------------------- */
/* Interfaces par appui (dossier)                                           */
/* ----------------------------------------------------------------------- */

export type NetInterface = { family: Family; name: string; distance: number };

export type SupportInterface = {
  code: string;
  branch: "A–A" | "B–B";
  zone: string;
  nets: NetInterface[];
};

export const INTERFACES: SupportInterface[] = [
  {
    code: "P1",
    branch: "A–A",
    zone: "Galerie S2",
    nets: [
      { family: "hydrocarbures", name: "42\" Brut (HY-42P-BRUT_SPM)", distance: 3.2 },
      { family: "fibre", name: "Fibre et câbles BT", distance: 3.39 },
    ],
  },
  {
    code: "P2",
    branch: "A–A",
    zone: "Mi-talus S2",
    nets: [
      { family: "hydrocarbures", name: "42\" Brut (amont)", distance: 4.26 },
      { family: "eau", name: "EAU-DRE (aval)", distance: 5.42 },
      { family: "fibre", name: "Fibre optique", distance: 4.38 },
    ],
  },
  {
    code: "P3",
    branch: "A–A",
    zone: "Début de travée",
    nets: [
      { family: "ferroviaire", name: "Voie ferrée CHF.1–8", distance: 3.2 },
      { family: "eau", name: "EAU-DRE", distance: 6.47 },
    ],
  },
  { code: "P4", branch: "A–A", zone: "Bord de chaussée SO", nets: [] },
  {
    code: "P5",
    branch: "A–A",
    zone: "Double palée du terre-plein central",
    nets: [{ family: "electrique", name: "Câbles BT du TPC", distance: 0.35 }],
  },
  {
    code: "P6",
    branch: "A–A",
    zone: "Double appui rive NE",
    nets: [
      { family: "electrique", name: "HTA 30 kV", distance: 1.19 },
      { family: "fibre", name: "Nappe fibre optique", distance: 1.96 },
    ],
  },
  {
    code: "P7",
    branch: "B–B",
    zone: "Branche Sud de la rampe",
    nets: [
      { family: "gaz", name: "Gaz RGG3", distance: 1.16 },
      { family: "electrique", name: "HTA 30 kV", distance: 1.8 },
    ],
  },
  {
    code: "P8",
    branch: "B–B",
    zone: "Branche Sud de la rampe",
    nets: [{ family: "gaz", name: "Gaz RGG3", distance: 0.5 }],
  },
  {
    code: "P9",
    branch: "B–B",
    zone: "Branche Sud de la rampe",
    nets: [{ family: "gaz", name: "Gaz RGG3", distance: 0.04 }],
  },
  {
    code: "P10",
    branch: "B–B",
    zone: "Branche Sud de la rampe",
    nets: [{ family: "gaz", name: "Gaz RGG3", distance: 0.59 }],
  },
  {
    code: "P11",
    branch: "B–B",
    zone: "Branche Sud de la rampe",
    nets: [{ family: "gaz", name: "Gaz RGG3", distance: 1 }],
  },
  {
    code: "P12",
    branch: "B–B",
    zone: "Demi-tour Est",
    nets: [
      { family: "hydrocarbures", name: "HY-42p GZ3_vers_GL1Z (DXF RIZ 26/11)", distance: 0.79 },
      { family: "eau", name: "Double EAU-UDE RIZ", distance: 0.83 },
      { family: "gaz", name: "CONDUITE GAZ PROJETEE RGG3", distance: 2.21 },
    ],
  },
  {
    code: "P13",
    branch: "B–B",
    zone: "Branche Nord de la rampe",
    nets: [
      { family: "electrique", name: "HTA 30 kV", distance: 0.2 },
      { family: "eau", name: "EAU.30P SEOR & 20\" UDE (DXF RIZ 26/11)", distance: 0.32 },
    ],
  },
  {
    code: "P14",
    branch: "B–B",
    zone: "Branche Nord de la rampe",
    nets: [
      { family: "eau", name: "EAU-20p UDE DISTRIBUTION (DXF RIZ 26/11)", distance: 0.04 },
      { family: "electrique", name: "HTA 30 kV", distance: 0.22 },
      { family: "equipement", name: "Bloc ascenseur 1200×3000", distance: 0.65 },
    ],
  },
  {
    code: "P15",
    branch: "B–B",
    zone: "Branche Nord de la rampe",
    nets: [
      { family: "electrique", name: "HTA 30 kV", distance: 0.67 },
      { family: "eau", name: "EAU-UDE RIZ", distance: 3.37 },
    ],
  },
];

/* ----------------------------------------------------------------------- */
/* Évaluation géotechnique monotone (raccord continu fouille / bulbe 2:1)   */
/* ----------------------------------------------------------------------- */

export type Verdict = "ok" | "conditions" | "a-confirmer" | "bloque";

export const VERDICT_LABEL: Record<Verdict, string> = {
  ok: "Faisable",
  conditions: "Sous conditions",
  "a-confirmer": "À confirmer",
  bloque: "Non faisable",
};

const RANK: Record<Verdict, number> = {
  ok: 0,
  conditions: 1,
  "a-confirmer": 2,
  bloque: 3,
};

export type NetCheck = {
  family: Family;
  name: string;
  distance: number;
  depth: number;
  /** Distance horizontale minimale requise (m). */
  required: number;
  /** Marge disponible : distance − requise (m). */
  margin: number;
  /** Contrainte transmise au réseau, si dans la zone d'influence sous fouille (kPa). */
  pressureKpa: number | null;
  verdict: Verdict;
  motif: string;
};

export type SupportCheck = {
  code: string;
  branch: string;
  zone: string;
  verdict: Verdict;
  governing: string;
  margin: number | null;
  checks: NetCheck[];
};

const round = (value: number, digits = 2) => {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
};

/** Contrainte transmise à la profondeur z sous une semelle (diffusion 2:1). */
export function footingPressureKpa(
  chargeT: number,
  beta: number,
  zFond: number,
  zNet: number,
) {
  if (chargeT <= 0) return 0;
  const spread = Math.max(zNet - zFond, 0);
  const side = beta + spread;
  return (chargeT * 9.81) / (side * side);
}

export function checkNetwork(
  net: NetInterface,
  settings: DepthSettings,
): NetCheck {
  const info = FAMILIES[net.family];
  const depth = settings.depths[net.family] ?? info.defaultDepth;
  const base = {
    family: net.family,
    name: net.name,
    distance: round(net.distance),
    depth: round(depth),
  };

  if (net.family === "ferroviaire") {
    const verdict: Verdict = net.distance >= RAIL_MIN_DISTANCE ? "conditions" : "a-confirmer";
    return {
      ...base,
      required: RAIL_MIN_DISTANCE,
      margin: round(net.distance - RAIL_MIN_DISTANCE),
      pressureKpa: null,
      verdict,
      motif:
        verdict === "a-confirmer"
          ? "Plateforme et ballast trop proches : gabarit ferroviaire à justifier, indépendamment de la profondeur."
          : "Distance suffisante à la voie, sous réserve de l'accord de l'exploitant ferroviaire.",
    };
  }

  if (net.family === "equipement") {
    return {
      ...base,
      required: TRENCH_SIDE / 2,
      margin: round(net.distance - TRENCH_SIDE / 2),
      pressureKpa: null,
      verdict: "a-confirmer",
      motif:
        "Profondeur et périmètre du bloc ascenseur non documentés : à clarifier par l'ENCC.",
    };
  }

  // Enveloppe continue : la fouille blindée (>= 4,5 m ou beta + 1,5 m) décomprime
  // le sol jusqu'au fond de fouille ; sous zFond, le bulbe 2:1 s'élargit sans jamais
  // réduire l'emprise d'influence de la fouille (supprime l'artefact N->C->N sur P1).
  const spread = Math.max(depth - settings.zFond, 0);
  const trenchHalf = Math.max(TRENCH_SIDE, settings.beta + 1.5) / 2;
  const bulbHalf = (settings.beta + spread) / 2;
  const effectiveHalf = Math.max(trenchHalf, bulbHalf);
  const required = effectiveHalf + NET_HALF_WIDTH + settings.marge;
  const margin = net.distance - required;

  // Un réseau situé directement sous l'empreinte de la semelle ne peut pas être
  // enjambé : la semelle repose au-dessus d'un ouvrage non déplaçable et scelle sa maintenance.
  if (depth > settings.zFond && net.distance < settings.beta / 2 + NET_HALF_WIDTH) {
    return {
      ...base,
      required: round(settings.beta / 2 + NET_HALF_WIDTH + settings.marge),
      margin: round(net.distance - (settings.beta / 2 + NET_HALF_WIDTH + settings.marge)),
      pressureKpa: Math.round(
        footingPressureKpa(settings.chargeT, settings.beta, settings.zFond, depth),
      ),
      verdict: "bloque",
      motif:
        "Directement sous l'empreinte de la semelle (réseau non déplaçable) : aucune profondeur ne permet de l'enjamber ni de préserver son accès.",
    };
  }

  // Hors de l'emprise de fouille et hors du bulbe de diffusion :
  // aucun réseau enterré n'étant déplaçable, l'accord écrit de l'exploitant reste requis.
  if (margin >= 0) {
    return {
      ...base,
      required: round(required),
      margin: round(margin),
      pressureKpa: null,
      verdict: "conditions",
      motif:
        depth <= settings.zFond
          ? "Hors de l'emprise de fouille, mais réseau actif non déplaçable : sondage manuel et accord écrit exploitant requis."
          : "Hors du bulbe de diffusion et de la fouille, mais réseau actif non déplaçable : accord écrit exploitant requis.",
    };
  }

  // Dans la tranche de fouille (depth <= zFond) et dans l'emprise requise
  if (depth <= settings.zFond) {
    return {
      ...base,
      required: round(required),
      margin: round(margin),
      pressureKpa: null,
      verdict: "bloque",
      motif:
        "Dans l'emprise de fouille ou sa bande de garde : réseau actif non déplaçable (dévoiement exclu).",
    };
  }

  // Plus profond que zFond, mais dans la zone d'influence latérale / bulbe 2:1
  const pressure = footingPressureKpa(
    settings.chargeT,
    settings.beta,
    settings.zFond,
    depth,
  );

  if (pressure > settings.seuilKpa) {
    return {
      ...base,
      required: round(required),
      margin: round(margin),
      pressureKpa: Math.round(pressure),
      verdict: "bloque",
      motif: `${Math.round(pressure)} kPa transmis au réseau non déplaçable : dépasse le seuil de ${settings.seuilKpa} kPa.`,
    };
  }

  return {
    ...base,
    required: round(required),
    margin: round(margin),
    pressureKpa: Math.round(pressure),
    verdict: "conditions",
    motif: `${Math.round(pressure)} kPa sous le seuil (${settings.seuilKpa} kPa), mais réseau non déplaçable dans la zone d'influence : visa écrit exploitant et calcul géotechnique obligatoires.`,
  };
}

export function checkSupport(
  support: SupportInterface,
  settings: DepthSettings,
): SupportCheck {
  if (support.nets.length === 0) {
    return {
      code: support.code,
      branch: support.branch,
      zone: support.zone,
      verdict: "ok",
      governing: "Aucun réseau tracé à moins de 8 m",
      margin: null,
      checks: [],
    };
  }

  const checks = support.nets.map((net) => checkNetwork(net, settings));
  const governing = checks.reduce((worstCheck, check) =>
    RANK[check.verdict] > RANK[worstCheck.verdict] ? check : worstCheck,
  );

  return {
    code: support.code,
    branch: support.branch,
    zone: support.zone,
    verdict: governing.verdict,
    governing: governing.name,
    margin: governing.margin,
    checks,
  };
}

export function checkAllSupports(settings: DepthSettings) {
  return INTERFACES.map((support) => checkSupport(support, settings));
}

/** Matrice : tous les appuis à une profondeur imposée à tous les réseaux. */
export function matrixAtDepth(settings: DepthSettings, depth: number): SupportCheck[] {
  const uniform: DepthSettings = {
    ...settings,
    depths: {
      hydrocarbures: depth,
      gaz: depth,
      eau: depth,
      electrique: depth,
      fibre: depth,
      ferroviaire: 0,
      equipement: 0,
    },
  };
  return checkAllSupports(uniform);
}

/** Fenêtre de faisabilité d'un appui, profondeur par profondeur. */
export function supportWindow(
  support: SupportInterface,
  settings: DepthSettings,
  from = 0.5,
  to = 6,
  step = 0.1,
) {
  const samples: { depth: number; verdict: Verdict }[] = [];
  for (let depth = from; depth <= to + 1e-9; depth += step) {
    const uniform: DepthSettings = {
      ...settings,
      depths: {
        hydrocarbures: depth,
        gaz: depth,
        eau: depth,
        electrique: depth,
        fibre: depth,
        ferroviaire: 0,
        equipement: 0,
      },
    };
    samples.push({
      depth: round(depth, 1),
      verdict: checkSupport(support, uniform).verdict,
    });
  }
  return samples;
}

export type Summary = {
  ok: number;
  conditions: number;
  aConfirmer: number;
  bloque: number;
  total: number;
};

export function summarize(checks: SupportCheck[]): Summary {
  return checks.reduce<Summary>(
    (acc, check) => {
      if (check.verdict === "ok") acc.ok += 1;
      else if (check.verdict === "conditions") acc.conditions += 1;
      else if (check.verdict === "a-confirmer") acc.aConfirmer += 1;
      else acc.bloque += 1;
      acc.total += 1;
      return acc;
    },
    { ok: 0, conditions: 0, aConfirmer: 0, bloque: 0, total: 0 },
  );
}

/** Verdict de la pré-analyse du dossier, rappelé pour comparaison. */
export const DOSSIER_VERDICT: Record<string, string> = {
  P1: "BLOQUÉ (servitude 42\")",
  P2: "TRÈS CONTRAINT (talus 20,2 %)",
  P3: "À JUSTIFIER (gabarit et ballast)",
  P4: "ZONE LIBRE (à confirmer)",
  P5: "IMPOSSIBLE (collision BT)",
  P6: "IMPOSSIBLE (30 kV et fibre)",
  P7: "IMPOSSIBLE (RGG3 et 30 kV)",
  P8: "IMPOSSIBLE (gaz dans la fouille)",
  P9: "IMPOSSIBLE (gaz à 4 cm)",
  P10: "IMPOSSIBLE (gaz dans la fouille)",
  P11: "IMPOSSIBLE (RGG3)",
  P12: "IMPOSSIBLE (EAU-UDE RIZ)",
  P13: "IMPOSSIBLE (30 kV à 20 cm)",
  P14: "IMPOSSIBLE (30 kV à 22 cm)",
  P15: "IMPOSSIBLE (30 kV)",
};

export const MATRIX_DEPTHS = [0.8, 1, 1.3, 1.5, 2, 2.2, 2.5, 3, 3.5, 4, 5];

export const MODEL_ASSUMPTIONS = [
  "Contrainte site : aucun des 12 réseaux enterrés actifs n'est déplaçable (hydrocarbures, gaz, eau industrielle, HTA/BT et fibre).",
  "Emprise de fouille blindée : max(4,5 m ; côté semelle + 1,5 m), raccordée en continu avec le bulbe de diffusion 2:1 (élimine toute discontinuité sur P1).",
  "Diffusion de charge 2:1 : la largeur chargée vaut le côté de semelle plus la hauteur de sol traversée (convention fiche FON-01).",
  "Encombrement d'un réseau enterré : 0,5 m de part et d'autre de son axe.",
  "Contrainte admissible du réseau : paramètre réglable, aucune valeur n'est fournie au dossier. Seul l'exploitant peut la fixer par écrit.",
  "Les distances planimétriques proviennent du DXF (Z = 0,000 m) ; les profondeurs réelles relèvent de la détection 3D (condition S1).",
];
