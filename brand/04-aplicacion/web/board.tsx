import { Link } from "@tanstack/react-router";
import { useState } from "react";
import { PACKS, type Pack } from "@/lib/akos-data";
import { useLocale } from "@/lib/locale";
import { LETTERS, LENSES } from "@/lib/board-maps";

/** Las cinco familias, en el orden del tablero. Sus colores van siempre sobre negro. */
export const FAMILIES = [
  {
    id: "personas",
    es: "Personas",
    en: "People",
    color: "#FF5A36",
    areas: ["product", "ux", "content", "mobile"],
  },
  {
    id: "construir",
    es: "Construir",
    en: "Build",
    color: "#3D7BFF",
    areas: ["frontend", "backend", "embedded", "games"],
  },
  {
    id: "estructura",
    es: "Estructura",
    en: "Structure",
    color: "#FFC21A",
    areas: ["architecture", "ai-engineering"],
  },
  {
    id: "proteger",
    es: "Proteger",
    en: "Protect",
    color: "#19A869",
    areas: ["security", "testing"],
  },
  {
    id: "operar",
    es: "Operar",
    en: "Operate",
    color: "#F58BC0",
    areas: ["devops", "performance"],
  },
] as const;

const areaOf = (pack: Pack) => pack.id.split("/")[0];
export const familyOf = (pack: Pack) =>
  FAMILIES.find((f) => (f.areas as readonly string[]).includes(areaOf(pack)));

const BOARD = FAMILIES.flatMap((f) =>
  f.areas.flatMap((area) =>
    PACKS.filter((p) => areaOf(p) === area).sort((a, b) => a.id.localeCompare(b.id)),
  ),
);

const TASKS = [
  {
    es: "Un formulario de pago",
    en: "A payment form",
    packs: ["ux/steve-krug", "ux/wcag", "content/ux-writing", "security/owasp-top-10"],
  },
  {
    es: "Una API con Supabase",
    en: "A Supabase API",
    packs: ["backend/supabase", "backend/postgres", "backend/rest", "security/owasp-api-top-10"],
  },
  {
    es: "Una web que va lenta",
    en: "A slow website",
    packs: ["performance/core-web-vitals", "performance/web-dev", "frontend/react"],
  },
];

/** El tablero de la portada: 64 packs, cada uno en su casilla. */
export function KnowledgeBoard() {
  const { locale } = useLocale();
  const en = locale === "en";
  const [task, setTask] = useState<number | null>(1);
  const isLit = (p: Pack) => task === null || TASKS[task].packs.includes(p.id);
  const lit = BOARD.filter(isLit);
  return (
    <div className="mx-auto w-full max-w-[460px]">
      {/* Dibujo que también se puede pulsar; con teclado o lector se llega a los packs por su página. */}
      <div className="grid grid-cols-8" aria-hidden="true">
        {BOARD.map((p) => (
          <Link
            key={p.id}
            to="/packs/$slug"
            params={{ slug: p.slug }}
            title={p.title}
            tabIndex={-1}
            className="group flex aspect-square items-center justify-center p-[6.5%]"
          >
            <span
              className="block h-full w-full transition-transform duration-200 group-hover:scale-100 motion-reduce:transition-none"
              style={{
                background: isLit(p) ? familyOf(p)?.color : "#8a8a8a",
                transform: isLit(p) ? undefined : "scale(.3)",
              }}
            />
          </Link>
        ))}
      </div>
      <p className="mt-4 text-base text-foreground" aria-live="polite">
        {task === null
          ? en
            ? `${BOARD.length} packs, one per square.`
            : `${BOARD.length} packs, uno por casilla.`
          : en
            ? `${BOARD.length} packs. This task only uses ${lit.length}.`
            : `${BOARD.length} packs. Esta tarea solo usa ${lit.length}.`}
      </p>
      <p className="mt-1 min-h-10 font-mono text-xs text-muted-foreground">
        {task === null
          ? FAMILIES.map((f) => (
              <span key={f.id} className="mr-4 inline-flex items-center gap-1.5">
                <span className="h-2.5 w-2.5" style={{ background: f.color }} />
                {en ? f.en : f.es}
              </span>
            ))
          : lit.map((p) => p.title.split(" — ")[0]).join(" · ")}
      </p>
      <div
        className="mt-3 flex flex-wrap gap-2"
        role="group"
        aria-label={en ? "Example tasks" : "Tareas de ejemplo"}
      >
        {[null, 0, 1, 2].map((i) => (
          <button
            key={String(i)}
            type="button"
            aria-pressed={task === i}
            onClick={() => setTask(i)}
            className="min-h-9 border border-border px-3 text-xs text-foreground hover:bg-white/5 aria-pressed:bg-white aria-pressed:text-[#141414]"
          >
            {i === null
              ? en
                ? "All packs"
                : "Todos los packs"
              : en
                ? TASKS[i].en
                : TASKS[i].es}
          </button>
        ))}
      </div>
    </div>
  );
}

/** El tablero en pequeño, con la casilla del pack encendida. */
export function PackMark({ pack, className = "h-16 w-16" }: { pack: Pack; className?: string }) {
  const at = BOARD.findIndex((p) => p.id === pack.id);
  return (
    <svg viewBox="0 0 96 96" className={`shrink-0 ${className}`} aria-hidden="true">
      {BOARD.map((p, n) => {
        const s = n === at ? 12 : 3.2;
        return (
          <rect
            key={p.id}
            x={(n % 8) * 12 + (12 - s) / 2}
            y={Math.floor(n / 8) * 12 + (12 - s) / 2}
            width={s}
            height={s}
            fill={n === at ? familyOf(pack)?.color : "#8a8a8a"}
          />
        );
      })}
    </svg>
  );
}

const AGENT_LENS: Record<string, keyof typeof LENSES> = {
  "accessibility-reviewer": "accessibility",
  "architecture-reviewer": "architecture",
  "copy-reviewer": "copy",
  "frontend-reviewer": "frontend",
  "mobile-reviewer": "mobile",
  "performance-reviewer": "performance",
  "product-reviewer": "product",
  "release-reviewer": "release",
  "security-reviewer": "security",
  "testing-reviewer": "testing",
  "ux-reviewer": "ux",
  "backend-reviewer": "backend",
  "database-reviewer": "database",
  "game-runtime-reviewer": "game",
};

const cells = (rows: readonly string[], x = 0) =>
  rows.flatMap((row, j) =>
    [...row].flatMap((c, i) => (c === "X" ? [`M${x + i} ${j}h1v1h-1z`] : [])),
  );

export function LensIcon({ agent }: { agent: string }) {
  return (
    <svg viewBox="0 0 8 8" className="h-8 w-8" shapeRendering="crispEdges" aria-hidden="true">
      <path fill="currentColor" d={cells(LENSES[AGENT_LENS[agent] ?? "ux"]).join("")} />
    </svg>
  );
}

/** Números y palabras cortas con el alfabeto de la marca. Si falta un signo, texto normal. */
export function BoardText({ children }: { children: string }) {
  const chars = [...children];
  if (chars.some((c) => !(c in LETTERS))) return <>{children}</>;
  let x = 0;
  const d = chars.map((c) => {
    const rows = LETTERS[c as keyof typeof LETTERS];
    const path = cells(rows, x).join("");
    x += rows[0].length + 1;
    return path;
  });
  return (
    <>
      <span className="sr-only">{children}</span>
      <svg
        viewBox={`0 0 ${x - 1} 8`}
        className="h-10"
        shapeRendering="crispEdges"
        aria-hidden="true"
      >
        <path fill="currentColor" d={d.join("")} />
      </svg>
    </>
  );
}
