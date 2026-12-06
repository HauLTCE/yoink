"""Zig language specification."""

from __future__ import annotations

import re
from yoink.lang import LangSpec

ZIG_STDLIB = frozenset({"std", "builtin", "root"})

ZIG_SPEC = LangSpec(
    id="zig",
    name="Zig",
    extensions=(".zig",),
    std_libs=ZIG_STDLIB,
    entry_files=("src/main.zig", "src/root.zig", "build.zig"),
    package_manifests=("build.zig.zon",),
    license_files=("LICENSE",),
    import_res=(
        re.compile(r"""@import\s*\(\s*"([^"]+)"\s*\)""", re.MULTILINE),
    ),
    comment_res=(r"//[^\n]*",),
    package_manager="zig",
)
