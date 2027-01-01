# AKOS brand

Everything AKOS knows fits on a board of 64 squares, one per pack. Each task lights only its own.

Need a logo? Take it from `05-entrega/`. The rules are on one page: [normas.pdf](05-entrega/normas.pdf) (in Spanish) and [DESIGN.md](05-entrega/DESIGN.md) (in English).

| Folder | What is in it |
|---|---|
| `03-sistema/` | The source: letters, signs and icons drawn on the board, and the scripts that draw them |
| `04-aplicacion/` | The script that put the brand into the website. It ran once; it is kept as a record |
| `05-entrega/` | Files to use: logo (SVG, PNG, PDF), app icons, favicon, icons, loop, colours and terminal versions |

## Rebuild

Edit `03-sistema/tablero.py` or `iconos.py`, never the SVG files. Then, from this folder:

```bash
uv run python 05-entrega/genera.py   # SVG, colours, DESIGN.md, terminal
node 05-entrega/normas.mjs           # rules page (needs Chrome, Inter and JetBrains Mono)
uv run 03-sistema/bucle.py           # loop (needs ffmpeg), written to 03-sistema/bucle.mp4
```

`node 03-sistema/laminas.mjs` reads `packs/` again. It stops if there are no longer 64 packs: then the board needs a new decision, not a quick fix.
