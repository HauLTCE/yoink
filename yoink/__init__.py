"""yoink - surgical feature extractor."""

from __future__ import annotations

__version__ = "2.1.0"

__all__ = [
    "__version__",
    "yoink",
    "extract",
    "analyze",
    "list_symbols",
    "render_tree",
    "format_install_command",
]


def __getattr__(name: str):
    if name in ("yoink", "extract", "analyze", "list_symbols", "render_tree", "format_install_command"):
        from yoink import api

        return getattr(api, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
