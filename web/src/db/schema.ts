import {
  integer,
  pgTable,
  real,
  serial,
  text,
  timestamp,
  uniqueIndex,
} from "drizzle-orm/pg-core";

/** Appuis P1 -> P15 de la passerelle (coupes A-A / B-B). */
export const supports = pgTable(
  "supports",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    branch: text("branch").notNull(),
    zone: text("zone").notNull(),
    abscisse: text("abscisse").notNull(),
    terrain: text("terrain").notNull(),
    slope: text("slope"),
    status: text("status").notNull(),
    verdict: text("verdict").notNull(),
    note: text("note").notNull(),
    minDistanceCm: integer("min_distance_cm"),
  },
  (table) => [uniqueIndex("supports_code_idx").on(table.code)],
);

/** Interfaces planimetriques reseau mesurees depuis l'axe de chaque poteau. */
export const networkConflicts = pgTable(
  "network_conflicts",
  {
    id: serial("id").primaryKey(),
    supportCode: text("support_code")
      .notNull()
      .references(() => supports.code, { onDelete: "cascade" }),
    network: text("network").notNull(),
    networkType: text("network_type").notNull(),
    distanceM: real("distance_m").notNull(),
    severity: text("severity").notNull(),
    detail: text("detail").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
  },
  (table) => [
    uniqueIndex("network_conflicts_support_order_idx").on(
      table.supportCode,
      table.sortOrder,
    ),
  ],
);

/** Registre officiel unifie des reserves R-01 -> R-12 (Avis technique V5.1). */
export const reserves = pgTable(
  "reserves",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    title: text("title").notNull(),
    axis: text("axis").notNull(),
    responsible: text("responsible").notNull(),
    proof: text("proof").notNull(),
    authority: text("authority").notNull(),
    conditionCode: text("condition_code").notNull(),
    status: text("status").notNull().default("ouvert"),
    statusNote: text("status_note").notNull().default(""),
    updatedAt: timestamp("updated_at", { withTimezone: true })
      .notNull()
      .defaultNow(),
  },
  (table) => [uniqueIndex("reserves_code_idx").on(table.code)],
);

/** Registre preliminaire des risques documentaires et scenarios A/B/C. */
export const risks = pgTable(
  "risks",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    axis: text("axis").notNull(),
    axisLabel: text("axis_label").notNull(),
    description: text("description").notNull(),
    probability: integer("probability"),
    gravity: integer("gravity"),
    score: integer("score"),
    level: text("level").notNull(),
    linkedReserve: text("linked_reserve"),
  },
  (table) => [uniqueIndex("risks_code_idx").on(table.code)],
);

/** Zones de grutage G1 -> G6 examinees (portees vs repere 26 m). */
export const craneZones = pgTable(
  "crane_zones",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    label: text("label").notNull(),
    coords: text("coords").notNull(),
    porteeM: real("portee_m").notNull(),
    constraints: text("constraints").notNull(),
    verdict: text("verdict").notNull(),
  },
  (table) => [uniqueIndex("crane_zones_code_idx").on(table.code)],
);

/** Conditions suspensives S0 -> S8. */
export const conditions = pgTable(
  "conditions",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    echelon: text("echelon").notNull(),
    content: text("content").notNull(),
    responsible: text("responsible").notNull(),
    imputation: text("imputation").notNull(),
    delay: text("delay").notNull(),
  },
  (table) => [uniqueIndex("conditions_code_idx").on(table.code)],
);

/** Comparatif neutralise des cinq variantes d'arbitrage. */
export const options = pgTable(
  "options",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    name: text("name").notNull(),
    principle: text("principle").notNull(),
    advantages: text("advantages").notNull(),
    residualRisks: text("residual_risks").notNull(),
    priority: text("priority").notNull(),
  },
  (table) => [uniqueIndex("options_code_idx").on(table.code)],
);

/** Postes financiers indicatifs (a consolider par DQE). */
export const costs = pgTable(
  "costs",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    label: text("label").notNull(),
    amountMin: real("amount_min"),
    amountMax: real("amount_max"),
    hypothesis: text("hypothesis").notNull(),
  },
  (table) => [uniqueIndex("costs_code_idx").on(table.code)],
);

/** Inventaire / cartographie du depot GitHub analyse. */
export const repoAssets = pgTable(
  "repo_assets",
  {
    id: serial("id").primaryKey(),
    code: text("code").notNull(),
    sortOrder: integer("sort_order").notNull().default(0),
    label: text("label").notNull(),
    detail: text("detail").notNull(),
    metric: text("metric").notNull(),
    verdict: text("verdict").notNull(),
  },
  (table) => [uniqueIndex("repo_assets_code_idx").on(table.code)],
);

/** Profil en long echantillonne (extraction du dossier, 300 points -> 101). */
export const profilePoints = pgTable(
  "profile_points",
  {
    id: serial("id").primaryKey(),
    seq: integer("seq").notNull(),
    distanceM: real("distance_m").notNull(),
    xAbs: real("x_abs").notNull(),
    yAbs: real("y_abs").notNull(),
    zSol: real("z_sol").notNull(),
    zTablier: real("z_tablier").notNull(),
    gardeM: real("garde_m").notNull(),
  },
  (table) => [uniqueIndex("profile_points_seq_idx").on(table.seq)],
);

/** Journal des mises a jour du registre des reserves. */
export const reserveEvents = pgTable("reserve_events", {
  id: serial("id").primaryKey(),
  reserveCode: text("reserve_code")
    .notNull()
    .references(() => reserves.code, { onDelete: "cascade" }),
  fromStatus: text("from_status").notNull(),
  toStatus: text("to_status").notNull(),
  note: text("note").notNull(),
  author: text("author").notNull().default("Coordination Travaux RIZ"),
  createdAt: timestamp("created_at", { withTimezone: true })
    .notNull()
    .defaultNow(),
});

/** Scenarios de levage enregistres depuis le calculateur (page Faisabilite levage). */
export const liftScenarios = pgTable("lift_scenarios", {
  id: serial("id").primaryKey(),
  label: text("label").notNull(),
  massT: real("mass_t").notNull(),
  segments: integer("segments").notNull(),
  padLoadT: real("pad_load_t").notNull(),
  plateM: real("plate_m").notNull(),
  depthM: real("depth_m").notNull(),
  createdAt: timestamp("created_at", { withTimezone: true })
    .notNull()
    .defaultNow(),
});

export type LiftScenario = typeof liftScenarios.$inferSelect;

/** Scenarios de profondeur reseau enregistres depuis la page Scenarios. */
export const depthScenarios = pgTable("depth_scenarios", {
  id: serial("id").primaryKey(),
  label: text("label").notNull(),
  beta: real("beta").notNull(),
  zFond: real("z_fond").notNull(),
  chargeT: real("charge_t").notNull(),
  seuilKpa: real("seuil_kpa").notNull(),
  marge: real("marge").notNull(),
  /** Profondeurs par famille de reseau, en JSON. */
  depths: text("depths").notNull(),
  okCount: integer("ok_count").notNull(),
  blockedCount: integer("blocked_count").notNull(),
  createdAt: timestamp("created_at", { withTimezone: true })
    .notNull()
    .defaultNow(),
});

export type DepthScenario = typeof depthScenarios.$inferSelect;

export type Support = typeof supports.$inferSelect;
export type NetworkConflict = typeof networkConflicts.$inferSelect;
export type Reserve = typeof reserves.$inferSelect;
export type Risk = typeof risks.$inferSelect;
export type CraneZone = typeof craneZones.$inferSelect;
export type Condition = typeof conditions.$inferSelect;
export type OptionRow = typeof options.$inferSelect;
export type CostRow = typeof costs.$inferSelect;
export type RepoAsset = typeof repoAssets.$inferSelect;
export type ProfilePoint = typeof profilePoints.$inferSelect;
export type ReserveEvent = typeof reserveEvents.$inferSelect;
