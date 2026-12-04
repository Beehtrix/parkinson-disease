"""Every relative link in the repository's Markdown must point at an existing file."""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORED = ("parkinsons_Motor/static/",)
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE_BLOCK = re.compile(r"```.*?```", flags=re.S)


def markdown_files() -> list[str]:
    tracked = subprocess.run(
        ["git", "ls-files", "*.md"], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    return [f for f in tracked if not f.startswith(VENDORED)]


def relative_links(path: Path) -> list[str]:
    text = CODE_BLOCK.sub("", path.read_text(encoding="utf-8", errors="replace"))
    targets = []
    for match in LINK.finditer(text):
        target = match.group(1).split("#", 1)[0]
        if target and not re.match(r"^[a-z]+:", target):
            targets.append(target)
    return targets


@pytest.mark.parametrize("doc", markdown_files())
def test_relative_links_resolve(doc: str) -> None:
    path = REPO_ROOT / doc
    missing = [t for t in relative_links(path) if not (path.parent / t).exists()]
    assert not missing, f"{doc} links to missing files: {missing}"
