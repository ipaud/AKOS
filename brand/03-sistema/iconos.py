"""Los iconos de la web, con los nombres de lucide-react. Ejecutar: uv run python iconos.py (escribe iconos.json e iconos.html)
El logo de GitHub no esta: es una marca ajena y se queda como es."""
import json
from pathlib import Path
from tablero import LENSES, VERDICTS

F, N, E4 = "XXXXXXXX", "........", "XX......"
R = ".XXXXXX."


def turn(rows):
    """Un cuarto de vuelta a la derecha."""
    return ["".join(row[i] for row in reversed(rows)) for i in range(8)]


def mirror(rows):
    return [r[::-1] for r in rows]


DOWN = [N, N, "XX....XX", "XXX..XXX", R, "..XXXX..", "...XX...", N]
RIGHT = [N, ".....X..", ".....XX.", F, F, ".....XX.", ".....X..", N]
TARGET = ["..XXXX..", ".X....X.", "X..XX..X", "X.XXXX.X", "X.XXXX.X", "X..XX..X", ".X....X.", "..XXXX.."]
DOC = ["XXXXXX..", "X....XX.", "X.....XX", "X.XXX..X", "X......X", "X.XXXX.X", "X......X", F]
DISC = ["..XXXX..", R, F, F, F, F, R, "..XXXX.."]
GAUGE = ["..XXXX..", ".X....X.", "X....X.X", "X...X..X", "X..XX..X", "X..XX..X", "X......X", "XXXXXXXX"]
CHECK = [N, ".......X", "......XX", "X....XX.", "XX..XX..", ".XXXX...", "..XX....", N]
ICONS = {
    "AlertTriangle": ["...XX...", "..XXXX..", "..X..X..", ".XX..XX.", ".XX..XX.", "XXXXXXXX", "XXX..XXX", "XXXXXXXX"],
    "ArrowLeft": mirror(RIGHT), "ArrowRight": RIGHT,
    "ArrowUpRight": [N, "..XXXXX.", "....XXX.", "...XXXX.", "..XXX.X.", ".XXX....", ".XX.....", N],
    "Ban": ["..XXXX..", R, F, "X......X", "X......X", F, R, "..XXXX.."],
    "BookOpen": [N, "XXX..XXX", "X..XX..X", "X..XX..X", "X..XX..X", "X..XX..X", F, "...XX..."],
    "Bot": ["...XX...", "...XX...", F, "X..XX..X", "X..XX..X", F, "XX....XX", F],
    "Boxes": ["..XXXX..", "..XXXX..", "..XXXX..", N, "XXX..XXX", "XXX..XXX", "XXX..XXX", N],
    "Camera": ["..XXX...", F, "XXX..XXX", "XX.XX.XX", "XX.XX.XX", "XXX..XXX", F, N],
    "Check": CHECK,
    "CheckCircle2": ["..XXXX..", R, "XXXXXX.X", "XXXXX.XX", "X.XX.XXX", "XX..XXXX", R, "..XXXX.."],
    "ChevronDown": DOWN, "ChevronLeft": turn(DOWN), "ChevronUp": DOWN[::-1], "ChevronRight": mirror(turn(DOWN)),
    "Circle": DISC,
    "CircleDashed": ["..X..X..", ".X....X.", "X......X", N, N, "X......X", ".X....X.", "..X..X.."],
    "ClipboardList": ["..XXXX..", F, "X......X", "X.XXXX.X", "X......X", "X.XXXX.X", "X......X", F],
    "Copy": ["XXXXXX..", "X....X..", "X.XXXXXX", "X.X....X", "X.X....X", "XXX....X", "..X....X", "..XXXXXX"],
    "Cpu": [".X.XX.X.", F, ".X....X.", "XX.XX.XX", "XX.XX.XX", ".X....X.", F, ".X.XX.X."],
    "ExternalLink": ["XXX.XXXX", "X....XXX", "X....XXX", "X...XX.X", "X..XX...", "X......X", "X......X", F],
    "FileSearch": ["XXXXXX..", "X....X..", "X.......", "X..XXX..", "X.XX.XX.", "X..XXX..", "X.....X.", "XXX....X"],
    "FileText": DOC, "ScrollText": DOC,
    "FlaskConical": LENSES["testing"],
    "Gauge": GAUGE, "GaugeCircle": GAUGE,
    "GitBranch": ["XX...XX.", "XX...XX.", ".X....X.", R, ".X......", ".X......", E4, E4],
    "Globe": ["..XXXX..", ".X.XX.X.", "X..XX..X", "XXXXXXXX", "X..XX..X", "X..XX..X", ".X.XX.X.", "..XXXX.."],
    "GripVertical": ["..X..X..", N, "..X..X..", N, "..X..X..", N, "..X..X..", N],
    "History": ["..XXXX..", ".X....X.", "X..X...X", "X..X...X", "X..XXX.X", "X......X", ".X....X.", "..XXXX.."],
    "Layers": ["XXXXXX..", "XXXXXX..", "XXXXXX.X", "XXXXXX.X", "XXXXXX.X", "XXXXXX.X", ".......X", "..XXXXXX"],
    "Library": ["XX.XX...", "XX.XX...", "XX.XX.X.", "XX.XX.X.", "XX.XX.XX", "XX.XX..X", "XX.XX..X", "XXXXXXXX"],
    "LinkIcon": [N, "XXXXX...", "X...X...", "X.XXXXXX", "XXXXXX.X", "...X...X", "...XXXXX", N],
    "ListChecks": ["XX.XXXXX", "XX.XXXXX", N, "XX.XXXXX", "XX.XXXXX", N, "XX.XXXXX", "XX.XXXXX"],
    "Menu": [F, F, N, F, F, N, F, F],
    "Minus": [N, N, N, F, F, N, N, N],
    "MoreHorizontal": VERDICTS["incomplete"],
    "Network": LENSES["architecture"],
    "Package": [F, F, N, F, "XXX..XXX", F, F, F],
    "PanelLeft": [F] + ["XXX....X"] * 6 + [F],
    "Play": [E4, "XXXX....", "XXXXXX..", F, F, "XXXXXX..", "XXXX....", E4],
    "Plug": [".X....X.", ".X....X.", F, F, R, "..XXXX..", "...XX...", "...XX..."],
    "Radar": TARGET, "Target": TARGET,
    "Route": ["XXX.....", "XXX.....", R, "......X.", R, ".X......", ".XXXXXXX", ".....XXX"],
    "Rss": ["XXXXX...", ".....XX.", "XXX...X.", "...XX..X", "....X..X", "XX..X..X", "XX..X..X", N],
    "Search": [".XXXX...", "XX..XX..", "X....X..", "X....X..", "XX..XX..", R, ".....XXX", "......XX"],
    "Shield": [F, F, F, F, F, R, "..XXXX..", "...XX..."],
    "ShieldAlert": [F, "XXX..XXX", "XXX..XXX", F, "XXX..XXX", R, "..XXXX..", "...XX..."],
    "ShieldCheck": [F, "XXXXXX.X", "XXXXX.XX", "X.XX.XXX", "XX..XXXX", R, "..XXXX..", "...XX..."],
    "Sparkles": ["...X....", "...X....", "..XXX...", "XXXXXXX.", "..XXX...", "...X..X.", "...X.XXX", "......X."],
    "Unlock": ["..XXXX..", ".XX..XX.", ".XX.....", F, "XXX..XXX", "XXX..XXX", F, F],
    "User": ["..XXXX..", "..XXXX..", "..XXXX..", N, R, F, F, F],
    "Users": [".XX..XX.", ".XX..XX.", N, "XXX..XXX", "XXX..XXX", "XXX..XXX", "XXX..XXX", N],
    "Workflow": ["XXX.....", "XXX.....", "XXX.....", ".X......", ".X...XXX", ".XXXXXXX", ".....XXX", N],
    "X": VERDICTS["blocked"],
    "XCircle": ["..XXXX..", ".X....X.", "X.X..X.X", "X..XX..X", "X..XX..X", "X.X..X.X", ".X....X.", "..XXXX.."],
}
for side in ("Down", "Left", "Right"):
    ICONS[f"Chevron{side}Icon"] = ICONS[f"Chevron{side}"]

if __name__ == "__main__":
    for name, rows in ICONS.items():
        assert len(rows) == 8 and {len(r) for r in rows} == {8} and set("".join(rows)) <= set("X."), name
    here = Path(__file__).parent
    (here / "iconos.json").write_text(json.dumps(ICONS, indent=0))

    def draw(rows, px):
        d = "".join(f"M{i} {j}h1v1h-1z" for j, r in enumerate(rows) for i, c in enumerate(r) if c == "X")
        return f'<svg viewBox="0 0 8 8" width="{px}" height="{px}" shape-rendering="crispEdges"><path d="{d}"/></svg>'
    cards = "".join(f'<div style="width:130px;text-align:center"><div style="display:flex;gap:12px;justify-content:center;align-items:end">{draw(r, 56)}{draw(r, 16)}</div><small>{n}</small></div>' for n, r in ICONS.items() if not n.endswith("nIcon") and not n.endswith("tIcon"))
    (here / "iconos.html").write_text(f'<meta charset="utf-8"><body style="margin:40px;font:12px Inter;display:flex;flex-wrap:wrap;gap:30px 12px">{cards}</body>')
    print(len(ICONS), "iconos")
