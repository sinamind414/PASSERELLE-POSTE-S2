-- Initialisation du schéma PostgreSQL — Tableau de bord Passerelle S2
-- À exécuter avant le premier lancement : psql "$DATABASE_URL" -f db/bootstrap.sql
CREATE TABLE IF NOT EXISTS supports (
  id serial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  sort_order integer NOT NULL DEFAULT 0,
  branch text NOT NULL,
  zone text NOT NULL,
  abscisse text NOT NULL,
  terrain text NOT NULL,
  slope text,
  status text NOT NULL,
  verdict text NOT NULL,
  note text NOT NULL,
  min_distance_cm integer
);
CREATE TABLE IF NOT EXISTS network_conflicts (
  id serial PRIMARY KEY,
  support_code text NOT NULL,
  network text NOT NULL,
  network_type text NOT NULL,
  distance_m real NOT NULL,
  severity text NOT NULL,
  detail text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS reserves (
  id serial PRIMARY KEY,
  code text NOT NULL UNIQUE,
  sort_order integer NOT NULL DEFAULT 0,
  title text NOT NULL,
  axis text NOT NULL,
  responsible text NOT NULL,
  proof text NOT NULL,
  authority text NOT NULL,
  condition_code text NOT NULL,
  status text NOT NULL DEFAULT 'ouvert',
  status_note text NOT NULL DEFAULT '',
  updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS risks (
  id serial PRIMARY KEY,
  code text NOT NULL,
  axis text NOT NULL,
  axis_label text NOT NULL,
  description text NOT NULL,
  probability integer,
  gravity integer,
  score integer,
  level text NOT NULL,
  linked_reserve text
);
CREATE TABLE IF NOT EXISTS crane_zones (
  id serial PRIMARY KEY,
  code text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0,
  label text NOT NULL,
  coords text NOT NULL,
  portee_m real NOT NULL,
  constraints text NOT NULL,
  verdict text NOT NULL
);
CREATE TABLE IF NOT EXISTS conditions (
  id serial PRIMARY KEY,
  code text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0,
  echelon text NOT NULL,
  content text NOT NULL,
  responsible text NOT NULL,
  imputation text NOT NULL,
  delay text NOT NULL
);
CREATE TABLE IF NOT EXISTS options (
  id serial PRIMARY KEY,
  code text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0,
  name text NOT NULL,
  principle text NOT NULL,
  advantages text NOT NULL,
  residual_risks text NOT NULL,
  priority text NOT NULL
);
CREATE TABLE IF NOT EXISTS costs (
  id serial PRIMARY KEY,
  code text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0,
  label text NOT NULL,
  amount_min real,
  amount_max real,
  hypothesis text NOT NULL
);
CREATE TABLE IF NOT EXISTS repo_assets (
  id serial PRIMARY KEY,
  code text NOT NULL,
  sort_order integer NOT NULL DEFAULT 0,
  label text NOT NULL,
  detail text NOT NULL,
  metric text NOT NULL,
  verdict text NOT NULL
);
CREATE TABLE IF NOT EXISTS profile_points (
  id serial PRIMARY KEY,
  seq integer NOT NULL,
  distance_m real NOT NULL,
  x_abs real NOT NULL,
  y_abs real NOT NULL,
  z_sol real NOT NULL,
  z_tablier real NOT NULL,
  garde_m real NOT NULL
);
CREATE TABLE IF NOT EXISTS reserve_events (
  id serial PRIMARY KEY,
  reserve_code text NOT NULL,
  from_status text NOT NULL,
  to_status text NOT NULL,
  note text NOT NULL,
  author text NOT NULL DEFAULT 'Coordination Travaux RIZ',
  created_at timestamptz NOT NULL DEFAULT now()
);

-- Scénarios de levage sauvegardés (module /levage — calculateur FABLE 5.2)
CREATE TABLE IF NOT EXISTS lift_scenarios (
  id serial PRIMARY KEY,
  label text NOT NULL,
  mass_t real NOT NULL,
  segments integer NOT NULL,
  pad_load_t real NOT NULL,
  plate_m real NOT NULL,
  depth_m real NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
