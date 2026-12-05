#!/usr/bin/env python3
"""Check simple relative Markdown links in the root README without network access.

Assumptions: links use inline ``[text](destination)`` syntax and destinations
contain no literal whitespace or unescaped closing parenthesis. Code fences are
ignored. Dependencies: Python 3's standard library and the repository files.
The check does not parse all Markdown, validate anchors, check external links,
or establish the accuracy of the research claims. Tests cover the supported
link syntax, missing paths, fences and exclusions. This is documentation tooling,
not an implementation or validation of a PostHumanOS research program.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
INLINE_DESTINATION = re.compile(r"\]\(([^\s)]+)(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def missing_relative_links(readme: Path) -> list[str]:
    """Return missing relative destinations, retaining their original spelling."""
    missing: list[str] = []
    fence_character: str | None = None
    fence_length = 0
    for line in readme.read_text(encoding="utf-8").splitlines():
        fence = FENCE.match(line)
        if fence:
            token = fence.group(1)
            if fence_character is None:
                fence_character, fence_length = token[0], len(token)
            elif token[0] == fence_character and len(token) >= fence_length:
                fence_character, fence_length = None, 0
            continue
        if fence_character is not None:
            continue
        for destination in INLINE_DESTINATION.findall(line):
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or not parsed.path or parsed.path.startswith("/"):
                continue
            path = readme.parent / unquote(parsed.path)
            if not path.exists():
                missing.append(destination)
    return missing


def main() -> int:
    readme = ROOT / "README.md"
    try:
        missing = missing_relative_links(readme)
    except (OSError, ValueError) as exc:
        print(f"Unable to check README links: {exc}")
        return 1
    if missing:
        for destination in missing:
            print(f"Missing relative README link: {destination}")
        return 1
    print("Root README: all supported relative inline link targets exist.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
