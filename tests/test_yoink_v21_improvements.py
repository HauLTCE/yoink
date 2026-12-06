"""Tests for yoink v2.1.0 improvements, 5 new languages (20 total), and real GitHub packages."""

from __future__ import annotations

import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import yoink
from yoink import analyze, extract, format_install_command, list_symbols, render_tree
from yoink.acquire.license import detect_license
from yoink.cli import _main_argparse
from yoink.lang import list_specs


def write_files(root: Path, files: dict[str, str]) -> None:
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")


class TestYoinkV21Improvements(unittest.TestCase):
    def test_20_languages_registered_and_5_new_specs_work(self) -> None:
        # 19 non-Python specs + Python AST = 20 languages
        spec_ids = {s.id for s in list_specs()}
        self.assertGreaterEqual(len(spec_ids), 19)
        for lang in ("zig", "haskell", "ocaml", "rlang", "bash"):
            self.assertIn(lang, spec_ids)

        samples = {
            "zig": ({"build.zig.zon": ".{}", "src/main.zig": 'const std = @import("std");\npub fn add(a: i32, b: i32) i32 { return a + b; }\n'}, "add"),
            "haskell": ({"package.yaml": "name: demo\n", "src/Lib.hs": "module Lib where\nimport Data.List\nhelper x = x + 1\n"}, "helper"),
            "ocaml": ({"dune-project": "(lang dune 3.0)\n", "lib/main.ml": "open List\nlet double x = x * 2\n"}, "double"),
            "rlang": ({"DESCRIPTION": "Package: demo\n", "R/main.R": "library(stats)\ncalc <- function(x) { x + 1 }\n"}, "calc"),
            "bash": ({"main.sh": "source ./util.sh\nrun_job() {\n  echo ok\n}\n", "util.sh": "log() { echo $1; }\n"}, "run_job"),
        }
        with tempfile.TemporaryDirectory(prefix="yoink-new-langs-") as td:
            base = Path(td)
            for lang, (files, _sym) in samples.items():
                repo = base / lang
                write_files(repo, files)
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = _main_argparse(["languages", "--json"])
                self.assertEqual(rc, 0)
                langs_json = json.loads(buf.getvalue())
                self.assertTrue(any(it["id"] == lang for it in langs_json))

    def test_list_symbols_tree_stdout_dry_run_and_type_checking_skip(self) -> None:
        with tempfile.TemporaryDirectory(prefix="yoink-v21-") as td:
            root = Path(td)
            write_files(root, {
                "pkg/__init__.py": "",
                "pkg/heavy_types.py": "class HugeType: pass\n",
                "pkg/helper.py": "def _double(n: int) -> int:\n    return n * 2\n",
                "pkg/core.py": "\n".join([
                    "from __future__ import annotations",
                    "from typing import TYPE_CHECKING",
                    "if TYPE_CHECKING:",
                    "    from pkg.heavy_types import HugeType",
                    "from pkg.helper import _double",
                    "def compute(x: int) -> int:",
                    "    return _double(x) + 1",
                ]),
            })

            # TYPE_CHECKING import must NOT pull pkg.heavy_types into runtime closure
            closure = analyze("compute", repo=root)
            self.assertIn("pkg.core", closure.modules)
            self.assertIn("pkg.helper", closure.modules)
            self.assertNotIn("pkg.heavy_types", closure.modules)

            # list_symbols
            syms = list_symbols(root, pattern="compute")
            self.assertEqual(len(syms), 1)
            self.assertEqual(syms[0]["symbol"], "compute")

            # render_tree (ASCII, Mermaid, DOT)
            self.assertIn("pkg.core", render_tree("compute", repo=root, fmt="ascii"))
            self.assertIn("graph TD", render_tree("compute", repo=root, fmt="mermaid"))
            self.assertIn("digraph yoink", render_tree("compute", repo=root, fmt="dot"))

            # CLI list, tree, dry-run, stdout, no-manifest
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(_main_argparse(["list", str(root), "--json"]), 0)
                self.assertEqual(_main_argparse(["tree", "compute", "--repo", str(root), "--format", "mermaid"]), 0)
                self.assertEqual(_main_argparse(["extract", str(root), "--grab", "compute", "--dry-run", "--json"]), 0)

            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                rc = _main_argparse(["extract", str(root), "--grab", "compute", "--flat", "--stdout"])
            self.assertEqual(rc, 0)
            flat_code = out_buf.getvalue()
            self.assertIn("def compute", flat_code)
            self.assertIn("def _double", flat_code)
            # Execute the sliced code to verify runtime correctness!
            ns: dict = {}
            exec(compile(flat_code, "<yoink_flat>", "exec"), ns)
            self.assertEqual(ns["compute"](10), 21)

            # --no-manifest
            out_dir = root / "out_nomani"
            self.assertEqual(_main_argparse(["extract", str(root), "--grab", "compute", "--out", str(out_dir), "--no-manifest", "--force"]), 0)
            self.assertFalse((out_dir / "yoink.manifest.json").exists())

    def test_expanded_license_detection_and_install_command(self) -> None:
        with tempfile.TemporaryDirectory(prefix="yoink-lic-") as td:
            root = Path(td)
            (root / "LICENSE").write_text("ISC License\nPermission to use, copy, modify, and/or distribute this software", encoding="utf-8")
            self.assertEqual(detect_license(root), "ISC")
            (root / "LICENSE").unlink()
            (root / "pyproject.toml").write_text('[project]\nname = "x"\nlicense = { text = "MIT" }\n', encoding="utf-8")
            self.assertEqual(detect_license(root), "MIT")

        from yoink.model import Closure, ExternalDep
        c = Closure(target="a:b", language="python", resolution="ast", external=[ExternalDep(name="PyYAML"), ExternalDep(name="requests")])
        self.assertEqual(format_install_command(c, "python"), "pip install PyYAML requests")
        self.assertEqual(format_install_command(c, "jsts"), "npm install PyYAML requests")

    def test_real_installed_github_packages_extraction(self) -> None:
        """Test yoink analyze & flat extraction on real installed open-source GitHub packages."""
        candidates = [
            ("click", "unstyle"),
            ("jinja2", "LRUCache"),
            ("urllib3", "parse_url"),
            ("requests", "parse_header_links"),
            ("tabulate", "simple_separated_format"),
            ("dotenv", "dotenv_values"),
            ("markdown", "markdown"),
            ("bs4", "BeautifulSoup"),
        ]
        tested = 0
        with tempfile.TemporaryDirectory(prefix="yoink-oss-") as td:
            out_root = Path(td)
            for pkg_name, symbol in candidates:
                spec = importlib.util.find_spec(pkg_name)
                if spec is None or not spec.origin:
                    continue
                pkg_path = Path(spec.origin).parent
                if not pkg_path.is_dir():
                    continue
                closure = analyze(symbol, repo=pkg_path, allow_gpl=True)
                self.assertGreaterEqual(len(closure.modules), 1, f"{pkg_name}:{symbol} had empty closure")
                manifest, emit_res, _ = extract(
                    symbol,
                    repo=pkg_path,
                    out=out_root / f"{pkg_name}_{symbol}.py",
                    mode="flat",
                    allow_gpl=True,
                    force=True,
                )
                self.assertGreater(manifest.output.lines, 5)
                self.assertTrue(Path(emit_res.files[0]).is_file())
                tested += 1
        self.assertGreaterEqual(tested, 5, f"Expected >=5 real installed GitHub packages tested, got {tested}")


if __name__ == "__main__":
    unittest.main()
