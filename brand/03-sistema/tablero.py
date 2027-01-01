"""El sistema de las 64 casillas: logo, letras, veredictos y lentes. Ejecutar: uv run python tablero.py
Todo sale de mapas de 8 filas: X encendida, punto apagada. Escribe svg/ y mapas.json."""
import json
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "svg"
CELL, LIT, OFF = 12, 10.4, 3.2     # casilla, encendida y apagada (la version que eligio Pau)
F, E = "XXXXXXXX", "XX......"
H = "XX....XX"
R, D = ".XXXXXX.", "XXXXXXX."

LETTERS = {
    "A": [R, F, H, H, F, F, H, H],
    "B": [D, F, H, D, D, H, F, D],
    "C": [R, F, H, E, E, H, F, R],
    "D": [D, F, H, H, H, H, F, D],
    "E": [F, F, E, "XXXXXX..", "XXXXXX..", E, F, F],
    "F": [F, F, E, "XXXXXX..", "XXXXXX..", E, E, E],
    "G": [".XXXXXXX", F, E, "XX..XXXX", "XX..XXXX", H, F, R],
    "H": [H, H, H, F, F, H, H, H],
    "I": ["XX"] * 8,
    "J": ["......XX"] * 5 + [H, F, R],
    "K": ["XX...XXX", "XX..XXX.", "XX.XXX..", "XXXXX...", "XXXXX...", "XX.XXX..", "XX..XXX.", "XX...XXX"],
    "L": [E] * 6 + [F, F],
    "M": [H, "XXX..XXX", F, F, "XX.XX.XX", H, H, H],
    "N": [H, "XXX...XX", "XXXX..XX", "XXXXX.XX", "XX.XXXXX", "XX..XXXX", "XX...XXX", H],
    "O": [R, F, H, H, H, H, F, R],
    "P": [D, F, H, H, F, D, E, E],
    "Q": [R, F, H, H, "XX.XX.XX", "XX.XXXXX", F, ".XXXXXXX"],
    "R": [D, F, H, F, D, "XX..XXX.", "XX...XXX", H],
    "S": [".XXXXXXX", F, E, D, ".XXXXXXX", "......XX", F, D],
    "T": [F, F] + ["...XX..."] * 6,
    "U": [H] * 6 + [F, R],
    "V": [H, H, H, H, "XXX..XXX", R, "..XXXX..", "...XX..."],
    "W": [H, H, H, "XX.XX.XX", F, F, "XXX..XXX", H],
    "X": [H, "XXX..XXX", R, "..XXXX..", "..XXXX..", R, "XXX..XXX", H],
    "Y": [H, H, "XXX..XXX", R, "..XXXX..", "...XX...", "...XX...", "...XX..."],
    "Z": [F, F, "....XXX.", "...XXX..", "..XXX...", ".XXX....", F, F],
    "0": [R, F, "XX...XXX", "XX..X.XX", "XX.X..XX", "XXX...XX", F, R],
    "1": ["..XX", ".XXX", "XXXX", "..XX", "..XX", "..XX", "..XX", "..XX"],
    "2": [D, F, "......XX", ".XXXXXXX", D, E, F, F],
    "3": [D, F, "......XX", "..XXXXX.", "..XXXXX.", "......XX", F, D],
    "4": [H, H, H, F, F, "......XX", "......XX", "......XX"],
    "5": [F, F, E, D, F, "......XX", F, D],
    "6": [R, F, E, D, F, H, F, R],
    "7": [F, F, "......XX", ".....XXX", "....XXX.", "...XXX..", "...XX...", "...XX..."],
    "8": [R, F, H, R, R, H, F, R],
    "9": [R, F, H, F, ".XXXXXXX", "......XX", F, R],
}
VERDICTS = {
    "pass": ["........", "......XX", ".....XXX", "XX..XXX.", "XXXXXX..", ".XXXX...", "..XX....", "........"],
    "fixes": ["...XX...", "...XX...", "...XX...", "...XX...", "...XX...", "........", "...XX...", "...XX..."],
    "blocked": LETTERS["X"],
    "incomplete": ["........", "........", "........", "XX.XX.XX", "XX.XX.XX", "........", "........", "........"],
}
LENSES = {
    "product": ["XX......", "XXXXXXX.", "XXXXXXXX", "XXXXXXX.", "XXXXXX..", "XX......", "XX......", "XX......"],
    "ux": ["XX......", "XXXX....", "XXXXXX..", "XXXXXXXX", "XXXXX...", "XX.XXX..", "....XXX.", ".....XX."],
    "accessibility": ["...XX...", "...XX...", F, F, "...XX...", "..XXXX..", ".XX..XX.", ".XX..XX."],
    "mobile": [R, ".X....X.", ".X....X.", ".X....X.", ".X....X.", R, ".XX..XX.", R],
    "copy": [F, F, "........", "XXXXXX..", "XXXXXX..", "........", "XXXX....", "XXXX...."],
    "frontend": [F, "X.X.XXXX", F, "X......X", "X......X", "X......X", "X......X", F],
    "architecture": ["..XXXX..", "..XXXX..", "...XX...", R, ".X....X.", "XXX..XXX", "XXX..XXX", "XXX..XXX"],
    "security": ["..XXXX..", ".XX..XX.", ".XX..XX.", F, "XXX..XXX", "XXX..XXX", F, F],
    "performance": ["....XXX.", "...XXX..", "..XXX...", R, "...XXX..", "..XXX...", ".XXX....", ".X......"],
    "testing": ["..XXXX..", "...XX...", "...XX...", "..XXXX..", ".XX..XX.", R, F, F],
    "personal": ["........", ".XX..XX.", F, F, F, R, "..XXXX..", "...XX..."],
    "release": ["...XX...", "..XXXX..", R, F, "...XX...", "...XX...", "........", F],
}


def squares(rows, x=0, dots=True, lit=LIT):
    d = []
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            s = lit if c == "X" else OFF if dots else 0
            if s:
                p = (CELL - s) / 2
                d.append(f"M{x + i*CELL + p:g} {j*CELL + p:g}h{s:g}v{s:g}h{-s:g}z")
    return "".join(d)


def word(text, dots=False, lit=LIT):
    d, x = "", 0
    for c in text:
        if c != " ":
            d += squares(LETTERS[c], x, dots, lit)
        x += (len(LETTERS[c][0]) + 1 if c != " " else 4) * CELL
    return d, x - CELL


def save(name, d, w=96):
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} 96" fill="currentColor"><path d="{d}"/></svg>\n')


def check():
    for group in (LETTERS, VERDICTS, LENSES):
        for name, rows in group.items():
            assert len(rows) == 8 and len({len(r) for r in rows}) == 1, name
            assert len(rows[0]) <= 8 and set("".join(rows)) <= set("X."), name
    drawn = ["".join(r) for g in (LETTERS, LENSES) for r in g.values()]
    assert len(set(drawn)) == len(drawn), "dos dibujos iguales"


def terminal(text):
    """Dos filas de casillas por linea de texto, con medios bloques."""
    out = []
    for j in range(0, 8, 2):
        line = ""
        for c in text:
            top, low = LETTERS[c][j], LETTERS[c][j + 1]
            line += "".join({"XX": "█", "X.": "▀", ".X": "▄", "..": " "}[a + b] for a, b in zip(top, low)) + " "
        out.append(line.rstrip())
    return "\n".join(out)


if __name__ == "__main__":
    check()
    OUT.mkdir(exist_ok=True)
    save("simbolo", squares(LETTERS["A"]))
    save("simbolo-pequeno", squares(LETTERS["A"], dots=False, lit=CELL))
    for name, lit in (("nombre", LIT), ("nombre-pequeno", CELL)):
        d, w = word("AKOS", lit=lit)
        save(name, d, w)
    for prefix, group in (("veredicto", VERDICTS), ("lente", LENSES)):
        for name, rows in group.items():
            save(f"{prefix}-{name}", squares(rows))
            save(f"{prefix}-{name}-pequeno", squares(rows, dots=False, lit=CELL))
    (HERE / "mapas.json").write_text(json.dumps({"letters": LETTERS, "verdicts": VERDICTS, "lenses": LENSES}))
    (HERE / "terminal.txt").write_text(terminal("AKOS") + "\n")
    print(terminal("AKOS"))
