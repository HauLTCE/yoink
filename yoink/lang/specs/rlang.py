"""R language specification."""

from __future__ import annotations

import re
from yoink.lang import LangSpec

R_STDLIB = frozenset({
    "base", "stats", "utils", "graphics", "grDevices", "datasets", "methods",
    "tools", "parallel", "splines", "grid", "compiler",
})

R_SPEC = LangSpec(
    id="rlang",
    name="R",
    extensions=(".R", ".r"),
    std_libs=R_STDLIB,
    entry_files=("R/main.R", "main.R"),
    package_manifests=("DESCRIPTION",),
    license_files=("LICENSE",),
    import_res=(
        re.compile(r"""\b(?:library|require|source)\s*\(\s*['"]?([A-Za-z0-9_./-]+)['"]?\s*\)""", re.MULTILINE),
    ),
    comment_res=(r"#[^\n]*",),
    package_manager="cran",
)
