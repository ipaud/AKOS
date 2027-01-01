# /// script
# dependencies = ["pillow"]
# ///
"""El tablero en movimiento: dos tareas, dos lentes, el veredicto y el logo. Ejecutar: uv run bucle.py"""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
maps = json.loads((HERE / "mapas.json").read_text())
packs = json.loads((HERE / "packs.json").read_text())
ids = [p["id"] for p in packs]
FAMILY = {"personas": (255, 90, 54), "construir": (61, 123, 255), "estructura": (255, 194, 26), "proteger": (25, 168, 105), "operar": (245, 139, 192)}
COLORS = [FAMILY[p["family"]] for p in packs]
WHITE = [(255, 255, 255)] * 64


def task(*names):
    return [1 if i in {ids.index(n) for n in names} else 0 for i in range(64)]


def drawing(rows):
    return [int(c == "X") for c in "".join(rows)]


PAY = task("ux/steve-krug", "ux/wcag", "content/ux-writing", "security/owasp-top-10")
API = task("backend/supabase", "backend/postgres", "backend/rest", "security/owasp-api-top-10")
SCENES = [([0] * 64, .5), ([1] * 64, 1.1), (PAY, 1.1), (API, 1.1), (drawing(maps["lenses"]["security"]), .9), (drawing(maps["lenses"]["performance"]), .9),
          (drawing(maps["verdicts"]["fixes"]), .9), (drawing(maps["verdicts"]["pass"]), 1.1), (drawing(maps["letters"]["A"]), 2.0), ([0] * 64, .4)]
FPS, MOVE, WAVE, SIDE, AA = 30, .22, .30, 720, 2
CELL = 60 * AA                                   # 8 casillas = 480 px, con 120 de margen


def ease(t):
    t = max(0, min(1, t))
    return 1 - (1 - t) ** 3


def frame(before, after, t, colors):
    im = Image.new("RGB", (SIDE * AA, SIDE * AA), "#141414")
    d = ImageDraw.Draw(im)
    for n in range(64):
        x, y = n % 8, n // 8
        k = ease((t - (x + y) / 14 * WAVE) / MOVE)     # una ola en diagonal
        v = before[n] + (after[n] - before[n]) * k
        s = CELL * (3.2 + 7.2 * v) / 12
        g = tuple(round(120 + (c - 120) * v) for c in colors[n])
        cx, cy = 120 * AA + (x + .5) * CELL, 120 * AA + (y + .5) * CELL
        d.rectangle((cx - s / 2, cy - s / 2, cx + s / 2 - 1, cy + s / 2 - 1), fill=g)
    return im.resize((SIDE, SIDE), Image.LANCZOS)


cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SIDE}x{SIDE}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(HERE / "bucle.mp4")]
pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
before = SCENES[-1][0]
for number, (after, seconds) in enumerate(SCENES):
    colors = COLORS if number < 4 else WHITE          # el color es solo para los packs
    for f in range(round(seconds * FPS)):
        pipe.stdin.write(frame(before, after, (f + 1) / FPS, colors).tobytes())
    before = after
pipe.stdin.close()
assert pipe.wait() == 0, "ffmpeg ha fallado"
