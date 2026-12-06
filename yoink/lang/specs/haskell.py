"""Haskell language specification."""

from __future__ import annotations

import re
from yoink.lang import LangSpec

HASKELL_STDLIB = frozenset({
    "Prelude", "Data", "Control", "System", "Text", "GHC", "Numeric", "Foreign", "Debug",
})

HASKELL_SPEC = LangSpec(
    id="haskell",
    name="Haskell",
    extensions=(".hs", ".lhs"),
    std_libs=HASKELL_STDLIB,
    entry_files=("src/Lib.hs", "app/Main.hs", "Main.hs"),
    package_manifests=("package.yaml", "stack.yaml"),
    license_files=("LICENSE",),
    import_res=(
        re.compile(r"^\s*import\s+(?:qualified\s+)?([A-Z][A-Za-z0-9_.]*)", re.MULTILINE),
    ),
    comment_res=(r"\{-[\s\S]*?-\}", r"--[^\n]*"),
    package_manager="cabal",
)
