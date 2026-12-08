"""Expanded CLI contract, security hardening, and edge-case tests for yoink."""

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
        encoding="utf-8",
        errors="replace",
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

    def test_help_and_subcommand_help(self) -> None:
        proc = _run_cli("--help")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for subcmd in ("extract", "analyze", "list", "tree", "languages"):
            self.assertIn(subcmd, proc.stdout)
            sub_help = _run_cli(subcmd, "--help")
            self.assertEqual(sub_help.returncode, 0, sub_help.stderr)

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

    def test_analyze_tree_and_dry_run_extract_on_sample_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = pathlib.Path(tmp) / "repo"
            repo.mkdir()
            (repo / "math_utils.py").write_text(
                "def _helper(x: int) -> int:\n    return x * 2\n\n"
                "def double_plus_one(x: int) -> int:\n    return _helper(x) + 1\n",
                encoding="utf-8",
            )
            an = _run_cli("analyze", "double_plus_one", "--repo", str(repo), "--json")
            self.assertEqual(an.returncode, 0, an.stderr)
            self.assertIsInstance(json.loads(an.stdout), dict)

            for fmt in ("ascii", "mermaid", "dot"):
                tr = _run_cli("tree", "double_plus_one", "--repo", str(repo), "--format", fmt)
                self.assertEqual(tr.returncode, 0, tr.stderr)
                self.assertIn("math_utils", tr.stdout)

            out_dir = pathlib.Path(tmp) / "out"
            dry = _run_cli("extract", str(repo), "--grab", "double_plus_one", "--dry-run", "--out", str(out_dir), "--json")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertFalse(out_dir.exists())

    def test_csproj_xml_entity_declaration_is_safely_skipped(self) -> None:
        from yoink.closure import _parse_manifest_deps

        with tempfile.TemporaryDirectory() as tmp:
            csproj = pathlib.Path(tmp) / "Evil.csproj"
            csproj.write_text(
                '<?xml version="1.0"?>'
                '<!DOCTYPE lolz [<!ENTITY lol "lol">]>'
                '<Project><ItemGroup><PackageReference Include="Newtonsoft.Json" Version="13.0.1" /></ItemGroup></Project>',
                encoding="utf-8",
            )
            deps = _parse_manifest_deps(pathlib.Path(tmp), "csharp")
            self.assertEqual(deps, {})

    def test_missing_symbol_and_unknown_command_exit_nonzero(self) -> None:
        self.assertNotEqual(_run_cli("not-a-command").returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            proc = _run_cli("analyze", "does_not_exist_symbol", "--repo", tmp)
            self.assertNotEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
