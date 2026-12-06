"""Bash / POSIX Shell language specification."""

from __future__ import annotations

import re
from yoink.lang import LangSpec

BASH_SPEC = LangSpec(
    id="bash",
    name="Bash / Shell",
    extensions=(".sh", ".bash"),
    std_libs=frozenset(),
    entry_files=("main.sh", "run.sh"),
    package_manifests=(),
    license_files=("LICENSE",),
    import_res=(
        re.compile(r"""^\s*(?:source|\.)\s+['"]?([^\s'"#]+)['"]?""", re.MULTILINE),
    ),
    comment_res=(r"#[^\n]*",),
    package_manager="system",
)
