"""CLI contract, packaging metadata, and edge-case tests for yoink."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "yoink", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
    )


class TestYoinkCliAndPackaging(unittest.TestCase):
    def test_pyproject_zero_dependencies(self) -> None:
        py = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(py["project"].get("dependencies", []), [])

    def test_version_flag_matches_pyproject(self) -> None:
        expected = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
        proc = _run_cli("--version")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(expected, proc.stdout + proc.stderr)

    def test_help_flag(self) -> None:
        proc = _run_cli("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for subcmd in ("extract", "analyze", "list", "tree", "languages"):
            self.assertIn(subcmd, proc.stdout)

    def test_languages_json_valid(self) -> None:
        proc = _run_cli("languages", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertIsInstance(data, (list, dict))
        self.assertTrue(len(data) > 0)

    def test_list_empty_directory_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = _run_cli("list", tmp, "--json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertIsInstance(data, (list, dict))

    def test_unknown_command_exits_nonzero(self) -> None:
        proc = _run_cli("not-a-command")
        self.assertNotEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
