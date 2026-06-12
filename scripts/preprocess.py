#!/usr/bin/env python3
"""Render citation-enabled Hugo page bundles into an ignored build tree."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "content"
OUTPUT_DIR = ROOT / ".build" / "content"
CSL_FILE = ROOT / "assets" / "csl" / "minimal-numeric.csl"


class PreprocessError(RuntimeError):
    pass


def display_path(path: Path) -> Path:
    try:
        return path.relative_to(ROOT)
    except ValueError:
        return path


def split_front_matter(text: str) -> tuple[str, str]:
    """Return YAML front matter (including delimiters) and Markdown body."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise PreprocessError("content file must start with YAML front matter")

    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "".join(lines[: index + 1]), "".join(lines[index + 1 :])

    raise PreprocessError("YAML front matter is missing its closing delimiter")


def has_pandoc_citations(body: str) -> bool:
    return "[@" in body or "[-@" in body


def render_with_pandoc(
    source_file: Path,
    bibliography: Path,
    pandoc: str,
) -> str:
    front_matter, body = split_front_matter(source_file.read_text(encoding="utf-8"))
    command = [
        pandoc,
        "--from=markdown+tex_math_dollars+tex_math_single_backslash+tex_math_double_backslash+raw_html+footnotes+fenced_code_attributes",
        "--to=html5",
        "--citeproc",
        "--fail-if-warnings",
        "--wrap=none",
        "--mathjax",
        "--highlight-style=pygments",
        f"--bibliography={bibliography}",
        f"--csl={CSL_FILE}",
    ]

    try:
        result = subprocess.run(
            command,
            input=body,
            cwd=source_file.parent,
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as error:
        raise PreprocessError(
            f"Pandoc executable '{pandoc}' was not found. Install Pandoc or pass --pandoc."
        ) from error
    except subprocess.CalledProcessError as error:
        detail = error.stderr.strip() or error.stdout.strip() or "unknown Pandoc error"
        raise PreprocessError(f"{display_path(source_file)}: {detail}") from error

    return f"{front_matter}\n{result.stdout.rstrip()}\n"


def preprocess(source_dir: Path, output_dir: Path, pandoc: str) -> int:
    if not source_dir.is_dir():
        raise PreprocessError(f"source content directory does not exist: {source_dir}")

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_dir, output_dir)

    rendered = 0
    for source_file in sorted(source_dir.rglob("*.md")):
        text = source_file.read_text(encoding="utf-8")
        _, body = split_front_matter(text)
        bibliography = source_file.parent / "references.bib"
        output_file = output_dir / source_file.relative_to(source_dir)

        if bibliography.is_file():
            output_file.write_text(
                render_with_pandoc(source_file, bibliography, pandoc),
                encoding="utf-8",
            )
            rendered += 1
        elif has_pandoc_citations(body):
            raise PreprocessError(
                f"{display_path(source_file)} contains Pandoc citations "
                "but has no references.bib beside it"
            )

    return rendered


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE_DIR)
    parser.add_argument("--output", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--pandoc", default="pandoc")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        rendered = preprocess(args.source.resolve(), args.output.resolve(), args.pandoc)
    except PreprocessError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"Prepared {args.output}; rendered {rendered} citation-enabled post(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
