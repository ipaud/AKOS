"""akos board: every pack has a square, and only the named ones light up."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

AKOS_HOME = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKOS_HOME / "bin"))
import board  # noqa: E402

API = ["backend/supabase", "backend/postgres", "backend/rest", "security/owasp-api-top-10"]


def run(*args: str, **env: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(AKOS_HOME / "bin/board.py"), *args],
        capture_output=True, encoding="utf-8", env={**os.environ, **env},
    )


class TestBoard(unittest.TestCase):
    def test_every_shipped_domain_has_a_family(self):
        self.assertEqual([p for p in board.load_board() if board.family(p) == board.OTHER], [])

    def test_claude_code_mod_has_the_same_packs_and_colours(self):
        source = (AKOS_HOME / "mods/akos-board/hooks/packs.ts").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^  '([^']+/[^']+)',", source, re.M), board.load_board())
        colours = {d: "#%02x%02x%02x" % rgb for domains, _, rgb, _ in board.FAMILIES.values() for d in domains}
        self.assertEqual(dict(re.findall(r"'([a-z-]+)': '(#[0-9a-f]{6})'", source)), colours)

    def test_line_shows_one_square_per_pack_in_board_order(self):
        total = len(board.load_board())
        self.assertEqual(
            run("--line", *API).stdout,
            f"🟦🟦🟦🟩 4/{total} · backend/postgres, backend/rest, backend/supabase, security/owasp-api-top-10\n",
        )

    def test_board_lights_only_the_named_packs(self):
        rows = [line[: board.COLUMNS * 2 - 1] for line in run(*API).stdout.splitlines()]
        grid = "".join(rows)
        self.assertEqual(grid.count("■"), 4)
        self.assertEqual(grid.count("■") + grid.count("·"), len(board.load_board()))

    def test_repeated_pack_counts_once(self):
        self.assertIn(" 1/", run("--line", "ux/wcag", "ux/wcag").stdout)

    def test_unknown_pack_and_bad_flag_exit_one_without_raw_control_characters(self):
        for args in (["ux/nope"], ["--nope"], ["--line"], ["ux/\x1b[31mred"]):
            with self.subTest(args=args):
                proc = run(*args)
                self.assertEqual((proc.returncode, proc.stdout), (1, ""))
                self.assertNotIn("\x1b", proc.stderr)

    def test_squares_survive_an_ascii_locale(self):
        proc = run("--line", "ux/wcag", LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_color_follows_terminal_and_no_color(self):
        tty = mock.Mock(isatty=lambda: True)
        cases = (
            ({"COLORTERM": "truecolor"}, "true"),
            ({"TERM": "xterm-256color"}, "256"),
            ({"COLORTERM": "truecolor", "NO_COLOR": "1"}, "none"),
        )
        for env, expected in cases:
            with self.subTest(env=env), mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(board.color_mode(tty), expected)
        self.assertNotIn("\x1b", run(COLORTERM="truecolor").stdout)

    def test_skill_squares_match_the_families(self):
        skill = (AKOS_HOME / "skills/akos/SKILL.md").read_text(encoding="utf-8")
        for name, (domains, emoji, *_) in board.FAMILIES.items():
            with self.subTest(family=name):
                self.assertRegex(skill, re.escape(f"{emoji} {', '.join(domains)}"))


if __name__ == "__main__":
    unittest.main()
