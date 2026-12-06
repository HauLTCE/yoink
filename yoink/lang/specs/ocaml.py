"""OCaml language specification."""

from __future__ import annotations

import re
from yoink.lang import LangSpec

OCAML_STDLIB = frozenset({
    "Stdlib", "List", "Array", "String", "Bytes", "Buffer", "Printf", "Format",
    "Sys", "Unix", "Hashtbl", "Map", "Set", "Option", "Result", "Seq", "Char",
    "Int", "Float", "Filename", "Arg", "Digest", "Random", "Queue", "Stack",
})

OCAML_SPEC = LangSpec(
    id="ocaml",
    name="OCaml",
    extensions=(".ml", ".mli"),
    std_libs=OCAML_STDLIB,
    entry_files=("lib/main.ml", "bin/main.ml", "main.ml"),
    package_manifests=("dune-project", "opam"),
    license_files=("LICENSE",),
    import_res=(
        re.compile(r"^\s*open\s+([A-Z][A-Za-z0-9_.]*)", re.MULTILINE),
        re.compile(r"^\s*include\s+([A-Z][A-Za-z0-9_.]*)", re.MULTILINE),
    ),
    comment_res=(r"\(\*[\s\S]*?\*\)",),
    package_manager="opam",
)
