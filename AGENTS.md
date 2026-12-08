# AGENTS.md — `yoink` CLI Reference

Surgical feature extractor: pull a symbol (function, class, or module) plus its transitive dependency closure out of a local or remote repository across 20 languages.

## Global & Shorthand Usage
- `--version` — Print `yoink <version>`.
- `-h, --help` — Show help.
- **Shorthand**: `yoink <src> --grab <symbol> [options]` is equivalent to `yoink extract <src> --grab <symbol> [options]`.

## Commands & Flags

### `yoink extract [src] [options]`
Extract a symbol or module and its dependency closure.
- `src` — Local directory or repository URL (default: `.`).
- `-g, --grab <SYMBOL>` — Target symbol or module to extract.
- `-m, --mode <MODE>` — Extraction mode (default: `bundle`).
- `--bundle` — Output as a clean multi-file bundle.
- `--flat` — Fuse closure into a single standalone file.
- `--flat-name <NAME>` — Filename to use when emitting `--flat`.
- `-o, --out <PATH>` — Output file or directory path.
- `--zip` — Package output as a `.zip` archive.
- `--stdout` — Print flat output directly to stdout.
- `-l, --lang <LANG>` — Force source language instead of auto-detecting.
- `--test <CMD>` — Verification test command to run on the extracted output.
- `--strict` — Fail on unresolved references or ambiguities.
- `--doctor` — Run extraction diagnostics.
- `--allow-gpl` — Allow extraction from GPL/copyleft repositories (blocked by default).
- `--max-depth <INT>` — Limit transitive dependency traversal depth.
- `-f, --force` — Overwrite existing output path.
- `--dry-run` — Preview extraction plan without writing files.
- `--no-manifest` — Omit extraction manifest file.
- `--requirements` — Emit third-party dependency requirements list.
- `--json` — Emit machine-readable JSON output.

### `yoink analyze <target> [options]`
Inspect a target symbol's dependency closure, size, and license without writing files.
- `target` **(required)** — Symbol name to analyze.
- `-r, --repo <PATH>` — Repository path (default: `.`).
- `-l, --lang <LANG>` — Force source language.
- `--strict` — Fail on unresolved references.
- `--json` — Emit JSON output.

### `yoink list [repo] [options]`
List extractable symbols in a repository.
- `repo` — Repository path (default: `.`).
- `-l, --lang <LANG>` — Filter by language.
- `--filter <PATTERN>` — Filter symbol names by substring/pattern.
- `--json` — Emit JSON output.

### `yoink tree <target> [options]`
Visualize a symbol's dependency closure tree.
- `target` **(required)** — Symbol name.
- `-r, --repo <PATH>` — Repository path (default: `.`).
- `-l, --lang <LANG>` — Force source language.
- `-f, --format {ascii,mermaid,dot}` — Output graph format (default: `ascii`).

### `yoink languages [--json]`
List all 20 supported programming languages, file extensions, and package managers.

## Exit Codes & Agent Rules
- Always run `yoink analyze <target> --repo <src> --json` or `yoink extract <src> --grab <target> --dry-run --json` before writing into a repo.
- Never pass `--allow-gpl` unless the user explicitly approves GPL/copyleft compatibility.
- Exit codes: `0` = success, `1` = extraction/analysis error, `2` = CLI/usage or strict/license failure.
