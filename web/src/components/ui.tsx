import type { ReactNode } from "react";

const TONES: Record<string, string> = {
  red: "border-red-500/40 bg-red-500/10 text-red-300",
  amber: "border-amber-500/40 bg-amber-500/10 text-amber-300",
  emerald: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
  sky: "border-sky-500/40 bg-sky-500/10 text-sky-300",
  violet: "border-violet-500/40 bg-violet-500/10 text-violet-300",
  slate: "border-slate-600/50 bg-slate-700/20 text-slate-300",
};

export type PanelTone = keyof typeof TONES;

export function Panel({
  title,
  subtitle,
  tag,
  tone = "slate",
  children,
  className = "",
}: {
  title?: string;
  subtitle?: string;
  tag?: string;
  tone?: PanelTone | string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`panel p-4 sm:p-5 ${className}`}>
      {(title || tag) && (
        <div className="mb-3 flex flex-wrap items-start justify-between gap-2">
          <div>
            {title && (
              <h2 className="text-sm font-semibold tracking-wide text-slate-100">
                {title}
              </h2>
            )}
            {subtitle && (
              <p className="mt-0.5 text-[11px] leading-relaxed text-slate-400">
                {subtitle}
              </p>
            )}
          </div>
          {tag && (
            <span
              className={`mono rounded border px-2 py-0.5 text-[10px] uppercase tracking-widest ${
                TONES[tone] ?? TONES.slate
              }`}
            >
              {tag}
            </span>
          )}
        </div>
      )}
      {children}
    </section>
  );
}

export function Kpi({
  label,
  value,
  hint,
  tone = "slate",
}: {
  label: string;
  value: string;
  hint?: string;
  tone?: PanelTone | string;
}) {
  const toneText: Record<string, string> = {
    red: "text-red-400",
    amber: "text-amber-400",
    emerald: "text-emerald-400",
    sky: "text-sky-400",
    violet: "text-violet-400",
    slate: "text-slate-100",
  };
  return (
    <div className="panel px-4 py-3">
      <p className="mono text-[10px] uppercase tracking-[0.18em] text-slate-500">
        {label}
      </p>
      <p className={`mt-1 text-2xl font-semibold ${toneText[tone] ?? "text-slate-100"}`}>
        {value}
      </p>
      {hint && <p className="mt-1 text-[11px] leading-snug text-slate-400">{hint}</p>}
    </div>
  );
}

const SUPPORT_STATUS: Record<string, { label: string; cls: string }> = {
  impossible: {
    label: "IMPOSSIBLE",
    cls: "border-red-500/50 bg-red-500/15 text-red-300",
  },
  bloque: {
    label: "BLOQUÉ 42 pouces",
    cls: "border-red-500/40 bg-red-500/10 text-red-300",
  },
  "tres-contraint": {
    label: "TRÈS CONTRAINT",
    cls: "border-amber-500/50 bg-amber-500/10 text-amber-300",
  },
  "a-justifier": {
    label: "À JUSTIFIER",
    cls: "border-sky-500/50 bg-sky-500/10 text-sky-300",
  },
  libre: {
    label: "ZONE LIBRE*",
    cls: "border-emerald-500/50 bg-emerald-500/10 text-emerald-300",
  },
};

export function SupportStatusPill({ status }: { status: string }) {
  const entry = SUPPORT_STATUS[status] ?? {
    label: status,
    cls: TONES.slate,
  };
  return (
    <span
      className={`mono inline-block whitespace-nowrap rounded border px-2 py-0.5 text-[10px] font-semibold tracking-wider ${entry.cls}`}
    >
      {entry.label}
    </span>
  );
}

const LEVELS: Record<string, string> = {
  critique: "border-red-500/50 bg-red-500/15 text-red-300",
  "g4 potentiel": "border-red-500/40 bg-red-500/10 text-red-300",
  majeur: "border-amber-500/50 bg-amber-500/15 text-amber-300",
  modere: "border-sky-500/50 bg-sky-500/10 text-sky-300",
  faible: "border-emerald-500/40 bg-emerald-500/10 text-emerald-300",
  "reserve doc.": "border-slate-600/60 bg-slate-700/25 text-slate-300",
};

export function LevelBadge({ level }: { level: string }) {
  const key = level
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .toLowerCase();
  const cls = LEVELS[key] ?? TONES.slate;
  return (
    <span
      className={`mono inline-block whitespace-nowrap rounded border px-2 py-0.5 text-[10px] uppercase tracking-wider ${cls}`}
    >
      {level}
    </span>
  );
}

const NETWORK_COLORS: Record<string, string> = {
  hydrocarbures: "text-red-300 border-red-500/40 bg-red-500/10",
  gaz: "text-amber-300 border-amber-500/40 bg-amber-500/10",
  electrique: "text-orange-300 border-orange-500/40 bg-orange-500/10",
  eau: "text-sky-300 border-sky-500/40 bg-sky-500/10",
  fibre: "text-fuchsia-300 border-fuchsia-500/40 bg-fuchsia-500/10",
  ferroviaire: "border-violet-500/40 bg-violet-500/10 text-violet-300",
  equipement: "border-slate-600/60 bg-slate-700/25 text-slate-300",
};

export function NetworkBadge({ type }: { type: string }) {
  const cls = NETWORK_COLORS[type] ?? TONES.slate;
  const labels: Record<string, string> = {
    hydrocarbures: "42 pouces Brut",
    gaz: "Gaz RGG3",
    electrique: "HTA / BT",
    eau: "Eau",
    fibre: "Fibre",
    ferroviaire: "Voie ferrée",
    equipement: "Équipement",
  };
  return (
    <span
      className={`mono inline-block rounded border px-2 py-0.5 text-[10px] tracking-wide ${cls}`}
    >
      {labels[type] ?? type}
    </span>
  );
}

export function Field({
  label,
  value,
}: {
  label: string;
  value: ReactNode;
}) {
  return (
    <div className="border-l border-slate-700/60 pl-3">
      <p className="mono text-[10px] uppercase tracking-[0.16em] text-slate-500">
        {label}
      </p>
      <p className="mt-0.5 text-[12px] leading-relaxed text-slate-200">{value}</p>
    </div>
  );
}

export function PageHeader({
  eyebrow,
  title,
  lead,
}: {
  eyebrow: string;
  title: string;
  lead: string;
}) {
  return (
    <div className="mb-6">
      <p className="mono text-[11px] uppercase tracking-[0.22em] text-amber-500/90">
        {eyebrow}
      </p>
      <h1 className="mt-1 text-2xl font-semibold text-slate-50 sm:text-3xl">
        {title}
      </h1>
      <p className="mt-2 max-w-4xl text-sm leading-relaxed text-slate-400">{lead}</p>
    </div>
  );
}
