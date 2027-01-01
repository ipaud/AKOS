#!/usr/bin/env python3
"""akos board: the pack library as a board, one square per pack.

    akos board                                      every pack
    akos board backend/rest backend/supabase        only those packs lit
    akos board --line backend/rest ux/wcag          one line of emoji, for chats

Exit codes: 0 drawn, 1 usage error (bad flag, unknown pack).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

AKOS_HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKOS_HOME / "schemas"))
from pack_metadata import discover_pack_metadata_paths  # noqa: E402

# Board order. Each family: domains, emoji, RGB, nearest xterm-256 colour.
# There is no pink square emoji, so Operate is purple in chats.
FAMILIES = {
    "People": (("product", "ux", "content", "mobile"), "🟧", (255, 90, 54), 202),
    "Build": (("frontend", "backend", "embedded", "games"), "🟦", (61, 123, 255), 69),
    "Structure": (("architecture", "ai-engineering"), "🟨", (255, 194, 26), 220),
    "Protect": (("security", "testing"), "🟩", (25, 168, 105), 35),
    "Operate": (("devops", "performance"), "🟪", (245, 139, 192), 211),
}
OTHER = "Other"  # a domain `akos create-pack` added that has no family yet
FAMILY_OF = {domain: name for name, (domains, *_) in FAMILIES.items() for domain in domains}
DOMAIN_ORDER = list(FAMILY_OF)
COLUMNS = 8


def load_board() -> list[str]:
    """Every pack id, in board order: by family, then domain, then name."""
    ids = [f"{p.parent.parent.name}/{p.parent.name}" for p in discover_pack_metadata_paths(AKOS_HOME / "packs")]

    def position(pack: str) -> tuple[int, str]:
        domain = pack.split("/")[0]
        return (DOMAIN_ORDER.index(domain) if domain in FAMILY_OF else len(DOMAIN_ORDER), pack)

    return sorted(ids, key=position)


def family(pack: str) -> str:
    return FAMILY_OF.get(pack.split("/")[0], OTHER)


def color_mode(stream) -> str:
    """'none', '256' or 'true'. NO_COLOR wins; a pipe gets no colour."""
    if os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb" or not stream.isatty():
        return "none"
    return "true" if os.environ.get("COLORTERM") in ("truecolor", "24bit") else "256"


def paint(text: str, name: str, mode: str) -> str:
    if mode == "none" or name == OTHER:
        return text
    _, _, rgb, indexed = FAMILIES[name]
    code = "38;2;" + ";".join(map(str, rgb)) if mode == "true" else f"38;5;{indexed}"
    return f"\033[{code}m{text}\033[0m"


def legend(board: list[str], lit: set[str], mode: str) -> list[str]:
    everything = len(lit) == len(board)
    rows = [f"{len(board)} packs" if everything else f"{len(lit)} of {len(board)} packs", ""]
    for name in (*FAMILIES, OTHER):
        packs = [p.split("/")[1] for p in board if p in lit and family(p) == name]
        if packs:
            detail = str(len(packs)) if everything else ", ".join(packs)
            rows.append(f"{paint('■', name, mode)} {name:<10}{detail}")
    return rows


def render_board(board: list[str], lit: set[str], mode: str) -> str:
    rows = [
        " ".join(paint("■", family(p), mode) if p in lit else "·" for p in board[i : i + COLUMNS])
        + "  " * (COLUMNS - len(board[i : i + COLUMNS]))
        for i in range(0, len(board), COLUMNS)
    ]
    notes = legend(board, lit, mode)
    return "\n".join(
        f"{row}    {notes[i] if i < len(notes) else ''}".rstrip() for i, row in enumerate(rows)
    )


def render_line(board: list[str], lit: set[str]) -> str:
    packs = [p for p in board if p in lit]
    squares = "".join(FAMILIES[family(p)][1] if family(p) != OTHER else "⬜" for p in packs)
    return f"{squares} {len(packs)}/{len(board)} · {', '.join(packs)}"


class Parser(argparse.ArgumentParser):
    def error(self, message: str):
        self.print_usage(sys.stderr)
        self.exit(1, f"akos board: {message}\n")


def main(argv: list[str] | None = None) -> int:
    parser = Parser(prog="akos board", description="Draw the pack library: one square per pack.")
    parser.add_argument("packs", nargs="*", metavar="domain/pack", help="packs to light (default: all)")
    parser.add_argument("--line", action="store_true", help="one line of emoji squares, for agent chats")
    args = parser.parse_args(argv)
    if args.line and not args.packs:
        parser.error("--line needs the packs that were loaded")

    board = load_board()
    unknown = sorted(set(args.packs) - set(board))
    if unknown:
        parser.error(f"unknown pack: {', '.join(map(repr, unknown))} (see 'akos list-packs --all')")
    lit = set(args.packs) or set(board)

    sys.stdout.reconfigure(encoding="utf-8")  # squares must survive LANG=C
    print(render_line(board, lit) if args.line else render_board(board, lit, color_mode(sys.stdout)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
