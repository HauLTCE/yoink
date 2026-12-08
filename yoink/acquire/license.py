"""SPDX-flavored license sniffing from root LICENSE/COPYING files and project manifests."""

from __future__ import annotations

import json
import logging
import tomllib
from pathlib import Path

_logger = logging.getLogger(__name__)

_PREFIXES = ("LICENSE", "LICENCE", "COPYING")
_READ_BYTES = 8192


def find_license_file(root: Path) -> Path | None:
    """First top-level LICENSE*/COPYING*/LICENCE* file under root."""
    try:
        for child in sorted(Path(root).iterdir()):
            if child.is_file() and child.name.upper().startswith(_PREFIXES):
                return child
    except OSError:
        return None
    return None


def _classify(text: str) -> str:
    t = text.lower()

    if "apache license" in t and "version 2" in t:
        return "Apache-2.0"
    if "mozilla public license" in t and "2.0" in t:
        return "MPL-2.0"
    if "gnu affero general public license" in t or "agpl" in t:
        return "AGPL-3.0"
    if "gnu lesser general public license" in t or "lgpl" in t:
        return "LGPL-2.1"
    if "gnu general public license" in t:
        if "version 3" in t or "gplv3" in t or "gpl-3" in t:
            return "GPL-3.0"
        if "version 2" in t or "gplv2" in t or "gpl-2" in t:
            return "GPL-2.0"
        return "GPL-3.0"
    if "boost software license" in t:
        return "BSL-1.0"
    if "creative commons" in t and ("cc0" in t or "public domain dedication" in t):
        return "CC0-1.0"
    if "isc license" in t or ("permission to use, copy, modify, and/or distribute this software" in t):
        return "ISC"
    if "the unlicense" in t or "unlicense.org" in t:
        return "Unlicense"
    if "redistribution and use in source and binary forms" in t:
        if "neither the name" in t or "nor the names" in t:
            return "BSD-3-Clause"
        return "BSD-2-Clause"
    if "permission is hereby granted, free of charge" in t and (
        "the software" in t or "mit license" in t
    ):
        return "MIT"
    return "other"


def _detect_from_manifests(root: Path) -> str | None:
    pyproject = root / "pyproject.toml"
    if pyproject.is_file():
        try:
            data = tomllib.loads(pyproject.read_text(encoding="utf-8", errors="ignore"))
            lic = data.get("project", {}).get("license")
            if isinstance(lic, dict) and lic.get("text"):
                return str(lic["text"])
            if isinstance(lic, str) and lic.strip():
                return lic.strip()
        except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
            _logger.debug("Skipping unreadable pyproject.toml for license detection: %s", exc)

    pkg_json = root / "package.json"
    if pkg_json.is_file():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
            if isinstance(data.get("license"), str) and data["license"].strip():
                return data["license"].strip()
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            _logger.debug("Skipping unreadable package.json for license detection: %s", exc)
    return None


def detect_license(root: Path) -> str | None:
    """Best-effort SPDX id for the repo's root license file or project manifest."""
    lic = find_license_file(root)
    if lic is None:
        return _detect_from_manifests(root)
    try:
        head = lic.read_bytes()[:_READ_BYTES].decode("utf-8", errors="replace")
    except OSError:
        return None
    if not head.strip():
        return None
    return _classify(head)


__all__ = ["detect_license", "find_license_file"]
