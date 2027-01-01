"""Pone la marca en una copia de akos-web. Uso: uv run python aplica.py /ruta/a/la/copia
Falla si no encuentra lo que tiene que cambiar."""
import json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "03-sistema"))
from iconos import ICONS
from tablero import LENSES, LETTERS, squares, CELL

web = Path(sys.argv[1]).resolve()
src = web / "src"
assert (src / "components/AkosLogo.tsx").exists(), "eso no es akos-web"


def change(file, *pairs):
    path = web / file
    text = path.read_text()
    for old, new in pairs:
        assert old in text, f"{file}: no encuentro {old[:60]!r}"
        text = text.replace(old, new)
    path.write_text(text)


# Lentes de los tres agentes que no estan entre las doce
EXTRA = {
    "backend": ["XXXXXXXX", "X.XXXXXX", "XXXXXXXX", "........", "XXXXXXXX", "X.XXXXXX", "XXXXXXXX", "........"],
    "database": [".XXXXXX.", "XXXXXXXX", "........", "XXXXXXXX", "XXXXXXXX", "........", "XXXXXXXX", ".XXXXXX."],
    "game": ["........", ".XXXXXX.", "XXXXXXXX", "X.XXXX.X", "XXXXXXXX", "XXX..XXX", "XX....XX", "........"],
}
(src / "lib/board-maps.ts").write_text(
    "// Generado por brand/04-aplicacion/aplica.py. Cada dibujo son ocho filas: X encendida, punto apagada.\n"
    f"export const LETTERS = {json.dumps(LETTERS, indent=2)};\n\nexport const LENSES = {json.dumps({**LENSES, **EXTRA}, indent=2)};\n")
icons = ['// Generado por brand/04-aplicacion/aplica.py. Mismos nombres que lucide-react.', 'import type { SVGProps } from "react";', "",
         'type Props = SVGProps<SVGSVGElement> & { size?: number };', "",
         "const icon = (d: string) =>", "  function BoardIcon({ size = 24, strokeWidth: _, ...props }: Props) {", "    return (",
         '      <svg width={size} height={size} viewBox="0 0 8 8" fill="currentColor" shapeRendering="crispEdges" aria-hidden="true" {...props}>',
         "        <path d={d} />", "      </svg>", "    );", "  };", ""]
for name, rows in ICONS.items():
    d = "".join(f"M{m.start()} {j}h{len(m[0])}v1h-{len(m[0])}z" for j, r in enumerate(rows) for m in re.finditer("X+", r))
    icons.append(f'export const {name} = icon("{d}");')
(src / "components/icons.tsx").write_text("\n".join(icons) + '\n\n// Marca ajena: se queda como es.\nexport { Github } from "lucide-react";\n')
shutil.copy(HERE / "web/AkosLogo.tsx", src / "components/AkosLogo.tsx")
shutil.copy(HERE / "web/board.tsx", src / "components/board.tsx")

# Iconos: cambia solo de donde vienen, y el tamaño a multiplos de 8
swapped = 0
for path in src.rglob("*.tsx"):
    text = new = path.read_text()
    if path.name == "icons.tsx":
        continue
    new = new.replace('from "lucide-react"', 'from "@/components/icons"')
    swapped += new != text
    if "/ui/" not in str(path):
        for a, b in (("h-3.5 w-3.5", "h-4 w-4"), ("h-3 w-3", "h-4 w-4"), ("h-5 w-5", "h-6 w-6")):
            new = new.replace(a, b)
        # Los estados hablan con palabras; el color queda para las familias
        if path.name in ("StatusBadge.tsx", "StateBadge.tsx"):
            new = re.sub(r"bg-(emerald|amber|cyan|fuchsia)-500/10 text-\w+-\d+ border-\w+-500/30", "bg-white/5 text-foreground border-border", new)
            new = re.sub(r"border-(emerald|amber)-500/40 bg-\w+-500/10 text-\w+-300", "border-border bg-white/5 text-foreground", new)
        new = new.replace("#08101f", "#0d0d0d")
        new = re.sub(r"(?<![\w-])rounded(?![\w-])", "rounded-sm", new)
        new = re.sub(r"(bg-\[color:var\(--color-core\)\][^\"]*?)text-white", r"\1text-[#141414]", new)
    if new != text:
        path.write_text(new)
assert swapped >= 30, f"solo {swapped} archivos con iconos"

change("src/styles.css",
       ('--font-display: "Space Grotesk"', '--font-display: "Inter"'),
       ("--color-graphite: #0b1220", "--color-graphite: #141414"), ("--color-graphite-2: #0f1728", "--color-graphite-2: #1c1c1c"),
       ("--color-slate: #1f2937", "--color-slate: #2b2b2b"), ("--color-core: #0a46ff", "--color-core: #ffffff"),
       ("--color-signal: #00e5ff", "--color-signal: #ffffff"), ("--color-cloud: #f2f4f7", "--color-cloud: #faf8f3"),
       ("--primary: #0a46ff;\n  --primary-foreground: #ffffff;\n  --secondary: #1f2937", "--primary: #ffffff;\n  --primary-foreground: #141414;\n  --secondary: #2b2b2b"),
       ("--primary: #0a46ff", "--primary: #141414"), ("--accent: #0a46ff", "--accent: #141414"), ("--ring: #0a46ff", "--ring: #141414"),
       ("--accent: #00e5ff;\n  --accent-foreground: #0b1220", "--accent: #ffffff;\n  --accent-foreground: #141414"), ("--ring: #00e5ff", "--ring: #ffffff"),
       ("#0b1220", "#141414"), ("#0f1728", "#1c1c1c"), ("#1a2436", "#262626"), ("#f2f4f7", "#faf8f3"), ("#9ca3af", "#a8a8a8"),
       ("rgba(255, 255, 255, 0.08)", "rgba(255, 255, 255, 0.14)"),
       *((f"--radius-{k}: {v}px", f"--radius-{k}: 0px") for k, v in (("sm", 6), ("md", 8), ("lg", 12), ("xl", 16), ("2xl", 20))),
       ("--radius: 12px", "--radius: 0px"),
       ("font-family: var(--font-display);\n    letter-spacing: -0.02em;", "font-family: var(--font-display);\n    font-weight: 700;\n    letter-spacing: -0.025em;"),
       ("""    linear-gradient(rgba(255, 255, 255, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.04) 1px, transparent 1px);
  background-size: 44px 44px;""", """    conic-gradient(from 270deg at 4px 4px, rgba(255, 255, 255, 0.07) 90deg, transparent 0);
  background-size: 24px 24px;"""))
change("src/routes/__root.tsx", ("family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&", "family=Inter:wght@400;500;600;700&"))
for f in ("index", "producto"):
    change(f"src/routes/{f}.tsx", ('import { KnowledgeGraph } from "@/components/KnowledgeGraph"', 'import { KnowledgeBoard } from "@/components/board"'), ("<KnowledgeGraph", "<KnowledgeBoard"))
if (src / "components/KnowledgeGraph.tsx").exists():
    (src / "components/KnowledgeGraph.tsx").unlink()
change("src/components/MetricCard.tsx", ("{value}</div>", "<BoardText>{value}</BoardText></div>"), ("interface Props", 'import { BoardText } from "./board";\n\ninterface Props'))
change("src/components/PackCard.tsx",
       ('import { ArrowUpRight, Package }', 'import { ArrowUpRight }'), ('import { StatusBadge }', 'import { PackMark } from "./board";\nimport { StatusBadge }'),
       ("""        <div className="rounded-md border border-border bg-white/[0.02] p-2">
          <Package className="h-4 w-4 text-[color:var(--color-signal)]" />
        </div>""", "        <PackMark pack={pack} />"))
change("src/components/AgentCard.tsx",
       ('import { Bot } from "@/components/icons"', 'import { LensIcon } from "@/components/board"'),
       ("""        <div className="rounded-md border border-border bg-white/[0.02] p-2">
          <Bot className="h-4 w-4 text-[color:var(--color-signal)]" />
        </div>""", "        <LensIcon agent={agent.slug} />"),
       ("group text-left", "group flex flex-col text-left"))
for f in ("Header", "Footer"):
    change(f"src/components/{f}.tsx", ("<AkosLogo size={26} />", "<AkosLogo size={24} />"))

change("src/routes/index.tsx",
       ('import { KnowledgeBoard }', 'import { KnowledgeBoard, LensIcon }'),
       ('<Bot className="h-6 w-6 text-[color:var(--color-signal)]" />', "<LensIcon agent={a.slug} />"),
       (" shadow-[0_0_60px_-30px_rgba(0,229,255,0.35)]", ""), ("font-medium text-red-400", "font-medium text-foreground"), ("font-medium text-emerald-400", "font-medium text-foreground"))
change("src/routes/packs.$slug.tsx",
       ("""            <div className="rounded-lg border border-border bg-card p-3">
              <BookOpen className="h-6 w-6 text-[color:var(--color-signal)]" />
            </div>""", '            <PackMark pack={pack} className="h-24 w-24 md:h-40 md:w-40" />'),
       ('from "@/components/icons";', 'from "@/components/icons";\nimport { PackMark } from "@/components/board";'))

shutil.copy(HERE.parent / "05-entrega/DESIGN.md", web / "DESIGN.md")
# Favicon: placa negra, A en blanco, sobre una reticula de 16
tile = squares(LETTERS["A"], dots=False, lit=CELL)
(web / "public/favicon.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path fill="#141414" d="M0 0h16v16H0z"/><path fill="#fff" transform="translate(2 2) scale(.125)" d="{tile}"/></svg>\n')
assert (web / "public/favicon.ico").exists()
shutil.copy(HERE.parent / "05-entrega/archivos/icon/favicon.ico", web / "public/favicon.ico")
subprocess.run(["rsvg-convert", "-w", "1280", str(HERE.parent / "05-entrega/svg/redes.svg"), "-o", str(web / "public/og.png")], check=True)
change("src/routes/__root.tsx", ("https://storage.googleapis.com/gpt-engineer-file-uploads/attachments/og-images/9baa7998-d851-4c79-967f-d2d3cb9e85ec", "https://akos.ipaud.dev/og.png"))
left = [str(p.relative_to(web)) for p in src.rglob("*.tsx") if p.name != "icons.tsx" and re.search(r'lucide-react|Space Grotesk|#0a46ff|#00e5ff|KnowledgeGraph|#0b1220', p.read_text(), re.I)]
print(f"{swapped} archivos con iconos. Queda por mirar: {left or 'nada'}")
