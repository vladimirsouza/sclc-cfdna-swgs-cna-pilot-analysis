#!/usr/bin/env python3
"""Check that relative Markdown links point to files inside this repository."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
MARKDOWN_FILES = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\((<[^>]+>|[^)\s]+)(?:\s+[^)]*)?\)")
errors = []

for markdown_file in MARKDOWN_FILES:
    if not markdown_file.is_file():
        errors.append(f"Required Markdown file is missing: {markdown_file.relative_to(ROOT)}")
        continue

    text = markdown_file.read_text(encoding="utf-8")
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]

        # Check the file portion of local links, ignoring query strings and section anchors.
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue

        local_target = unquote(parsed.path)
        # Resolve symlinks and parent references before enforcing the repository boundary.
        resolved = (markdown_file.parent / local_target).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(
                f"{markdown_file.relative_to(ROOT)} links outside the repository: {target}"
            )
            continue

        if not resolved.is_file():
            line_number = text.count("\n", 0, match.start()) + 1
            errors.append(
                f"{markdown_file.relative_to(ROOT)}:{line_number} links to missing file: {target}"
            )

if errors:
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    sys.exit(1)

print(f"All local Markdown links resolve ({len(MARKDOWN_FILES)} files checked).")
