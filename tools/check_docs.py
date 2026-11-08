#!/usr/bin/env python3
"""Check that the documentation and the repository tree agree.

This repository is mostly documentation, so the ways it can be wrong are
not crashes but mismatches: a document that names a path the tree does not
have, a validation command that cannot run, a figure note that describes
an asset in a state it is no longer in, or a dataset whose counts are
quoted from the wrong source.

Every check below is written so that it can fail. A check that cannot fail
is worse than no check, because it looks like coverage.

Usage:

    python tools/check_docs.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

#: The image suffixes that count as a rendered figure asset.
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp")

#: The participant counts of the DIRECT Phase II release. They belong to a
#: different dataset from REST-meta-MDD and must never be quoted as the
#: REST-meta-MDD counts.
DIRECT_PHASE_II_COUNTS = ("1,660", "1,341")

#: A backticked token that names a path in the repository.
_PATH_TOKEN = re.compile(r"`([^`\n]+)`")

#: A Markdown link or image target.
_LINK_TARGET = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+)")

#: A phrase that claims a binary asset could not be committed.
_UNCOMMITTED_ASSET = re.compile(r"(?:can|could)\s*not\s+be\s+committed", re.IGNORECASE)

#: A fenced Mermaid block.
_MERMAID_BLOCK = re.compile(r"```mermaid\n(.*?)```", re.DOTALL)

#: The text of one Mermaid node, between its brackets or braces.
_MERMAID_NODE = re.compile(r"[\[{]([^\]}]*)[\]}]")

#: A word of a Mermaid label. Hyphens are kept, because the labels that
#: distinguish one route from another are hyphenated.
_LABEL_WORD = re.compile(r"[A-Za-z][A-Za-z-]{2,}")

#: The end of a sentence.
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def _read(relative_path: str) -> str:
    """Return the text of a tracked Markdown file.

    Args:
        relative_path: The path of the file, relative to the repository
            root.

    Returns:
        The text of the file.
    """
    return (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")


def _markdown_files() -> list[Path]:
    """Return every tracked Markdown file, relative to the repository root.

    Returns:
        The relative paths of the Markdown files, sorted.
    """
    paths = []
    for path in REPOSITORY_ROOT.rglob("*.md"):
        if ".git" in path.parts:
            continue
        paths.append(path.relative_to(REPOSITORY_ROOT))
    return sorted(paths)


def _section(text: str, heading: str) -> str:
    """Return the body of a Markdown section.

    Args:
        text: The text of the document.
        heading: The heading to look for, without its leading hashes.

    Returns:
        The lines of the section, or an empty string when the heading is
        absent.
    """
    lines = text.splitlines()
    collected: list[str] = []
    inside = False
    for line in lines:
        if line.startswith("#"):
            if inside:
                break
            inside = line.lstrip("#").strip().lower() == heading.lower()
            continue
        if inside:
            collected.append(line)
    return "\n".join(collected)


def _paragraphs(text: str) -> list[str]:
    """Split a Markdown document into paragraphs.

    A table row is kept as its own paragraph, so that a row is never
    joined with the row above it.

    Args:
        text: The text of the document.

    Returns:
        The paragraphs of the document.
    """
    blocks: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if current:
                blocks.append(" ".join(current))
                current = []
            continue
        if stripped.startswith("|"):
            if current:
                blocks.append(" ".join(current))
                current = []
            blocks.append(stripped)
            continue
        current.append(stripped)
    if current:
        blocks.append(" ".join(current))
    return blocks


def _sentences(text: str) -> list[str]:
    """Split a document into sentences.

    Args:
        text: The text of the document.

    Returns:
        The sentences of the document.
    """
    sentences = []
    for paragraph in _paragraphs(text):
        for sentence in _SENTENCE_END.split(paragraph):
            sentence = sentence.strip()
            if sentence:
                sentences.append(sentence)
    return sentences


def check_readme_table_paths() -> list[str]:
    """Check that the paths the README lists in its contents table exist.

    Returns:
        The problems that were found.
    """
    problems = []
    readme = _read("README.md")
    table = _section(readme, "What is included")
    if not table.strip():
        return ["README.md has no 'What is included' section"]
    rows = [line for line in table.splitlines() if line.strip().startswith("|")]
    for row in rows:
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        if not cells:
            continue
        named = _PATH_TOKEN.findall(cells[0])
        if not named:
            continue
        path = named[0].strip()
        if path in {"Path", "---"} or set(path) <= {"-", ":", " "}:
            continue
        if not (REPOSITORY_ROOT / path).exists():
            problems.append(
                f"README.md lists {path!r} in its contents table, but that path "
                "does not exist in the repository"
            )
    return problems


def check_validation_command() -> list[str]:
    """Check that the README's validation command can actually run.

    Returns:
        The problems that were found.
    """
    problems = []
    readme = _read("README.md")
    section = _section(readme, "Use and validation")
    commands = [
        line.strip()
        for line in section.splitlines()
        if line.strip().startswith("python -m pytest")
    ]
    if not commands:
        return [
            "README.md's 'Use and validation' section names no pytest command, "
            "so the repository documents no way to check itself"
        ]
    pyproject = REPOSITORY_ROOT / "pyproject.toml"
    if not pyproject.exists():
        problems.append("the repository has no pyproject.toml, so pytest has no configuration")
    else:
        content = pyproject.read_text(encoding="utf-8")
        if "[tool.pytest.ini_options]" not in content:
            problems.append(
                "pyproject.toml has no [tool.pytest.ini_options] table, so a bare "
                "pytest run may collect nothing"
            )
        if "pytest" not in content:
            problems.append("pytest is not declared as a dependency of the repository")
    tests_directory = REPOSITORY_ROOT / "tests"
    if not tests_directory.is_dir():
        problems.append("the repository has no tests/ directory")
    else:
        collected = [
            path.name
            for path in tests_directory.rglob("*.py")
            if path.name.startswith("test_") or path.name.endswith("_test.py")
        ]
        if not collected:
            problems.append(
                "the tests/ directory holds no file matching the default pytest "
                "patterns, so 'python -m pytest -q' would collect nothing"
            )
    return problems


def check_dataset_counts() -> list[str]:
    """Check that the REST-meta-MDD counts are not quoted from another dataset.

    Returns:
        The problems that were found.
    """
    problems = []
    for relative_path in _markdown_files():
        text = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        for sentence in _sentences(text):
            if "REST-meta-MDD" not in sentence:
                continue
            for count in DIRECT_PHASE_II_COUNTS:
                if count in sentence:
                    problems.append(
                        f"{relative_path}: a sentence that mentions REST-meta-MDD "
                        f"quotes {count!r}, which is the count of the DIRECT "
                        "Phase II release, a different dataset"
                    )
    return problems


def check_links() -> list[str]:
    """Check that every internal Markdown link resolves.

    Returns:
        The problems that were found.
    """
    problems = []
    for relative_path in _markdown_files():
        text = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        for target in _LINK_TARGET.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (REPOSITORY_ROOT / relative_path).parent / target
            if not resolved.exists():
                problems.append(
                    f"{relative_path}: the link target {target!r} does not resolve "
                    f"to {resolved.relative_to(REPOSITORY_ROOT)}"
                )
    return problems


def check_path_tokens() -> list[str]:
    """Check that every path named in backticks exists in the tree.

    Args:
        Returns:
            The problems that were found.
    """
    problems = []
    for relative_path in _markdown_files():
        text = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        for token in _PATH_TOKEN.findall(text):
            token = token.strip()
            if "/" not in token:
                continue
            if any(character.isspace() for character in token):
                continue
            if token.startswith(("http://", "https://", "mailto:", "-", "$")):
                continue
            if "\\" in token:
                # A LaTeX fragment, not a path.
                continue
            beside = (REPOSITORY_ROOT / relative_path).parent / token
            at_root = REPOSITORY_ROOT / token
            if not beside.exists() and not at_root.exists():
                problems.append(
                    f"{relative_path}: the path {token!r} is named in the text "
                    "but does not exist in the repository"
                )
    return problems


def check_figure_notes() -> list[str]:
    """Check that a figure source does not describe a stale asset state.

    Returns:
        The problems that were found.
    """
    problems = []
    for relative_path in _markdown_files():
        parent = (REPOSITORY_ROOT / relative_path).parent
        if parent.name != "figures":
            continue
        siblings = [
            path
            for path in parent.iterdir()
            if path.suffix.lower() in IMAGE_SUFFIXES and path.name != relative_path.name
        ]
        if not siblings:
            continue
        text = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        if _UNCOMMITTED_ASSET.search(text):
            names = ", ".join(sorted(path.name for path in siblings))
            problems.append(
                f"{relative_path}: the note says the asset could not be "
                f"committed, but {names} is present in the same directory"
            )
    return problems


def check_figure_sources_agree() -> list[str]:
    """Check that a Mermaid figure and its drawing carry the same labels.

    The Mermaid block is the editable description of a figure and the SVG
    is what is rasterised into the PNG the documents embed. If the two
    drift apart, the rendered figure stops saying what the source says,
    which is invisible to a reader.

    Returns:
        The problems that were found.
    """
    problems = []
    for relative_path in _markdown_files():
        parent = (REPOSITORY_ROOT / relative_path).parent
        if parent.name != "figures":
            continue
        drawings = sorted(parent.glob("*.svg"))
        if not drawings:
            continue
        text = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        for block in _MERMAID_BLOCK.findall(text):
            for node in _MERMAID_NODE.findall(block):
                label = node.replace('"', " ").replace("<br/>", " ").replace("<br>", " ")
                for word in _LABEL_WORD.findall(label):
                    for drawing in drawings:
                        drawing_text = drawing.read_text(encoding="utf-8")
                        if word.lower() not in drawing_text.lower():
                            problems.append(
                                f"{relative_path}: the label {word!r} of the "
                                f"Mermaid figure does not appear in "
                                f"{drawing.relative_to(REPOSITORY_ROOT)}, so the "
                                "rendered figure no longer says what the source says"
                            )
    return problems


def main() -> int:
    """Run every check and report the problems.

    Returns:
        0 when every check passed, 1 otherwise.
    """
    checks = (
        ("README contents table names existing paths", check_readme_table_paths),
        ("README validation command can run", check_validation_command),
        ("REST-meta-MDD counts are not quoted from another dataset", check_dataset_counts),
        ("internal Markdown links resolve", check_links),
        ("paths named in backticks exist", check_path_tokens),
        ("figure notes describe the asset as it is", check_figure_notes),
        ("Mermaid figures and their drawings agree", check_figure_sources_agree),
    )
    failures = 0
    for title, check in checks:
        problems = check()
        if problems:
            failures += 1
            print(f"FAIL: {title}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"ok: {title}")
    if failures:
        print(f"\n{failures} of {len(checks)} checks failed", file=sys.stderr)
        return 1
    print(f"\nall {len(checks)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
