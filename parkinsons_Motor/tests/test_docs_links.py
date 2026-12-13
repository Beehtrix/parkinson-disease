"""Every relative link in the repository's Markdown must point at an existing file."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORED = ("parkinsons_Motor/static/",)
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE_BLOCK = re.compile(r"```.*?```", flags=re.S)


def markdown_files() -> list[str]:
    output = subprocess.run(
        ["git", "ls-files", "-z", "*.md"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    return [f for f in output.split("\0") if f and not f.startswith(VENDORED)]


def relative_links(path: Path) -> list[str]:
    """Local link targets as paths on disk: no fragment, and percent-encoding decoded."""
    text = CODE_BLOCK.sub("", path.read_text(encoding="utf-8", errors="replace"))
    targets = []
    for match in LINK.finditer(text):
        # The fragment goes first: a "#" that is part of a filename is written %23,
        # and must still be encoded when the anchor is cut off.
        target = match.group(1).split("#", 1)[0]
        if target and not re.match(r"^[a-z]+:", target):
            targets.append(unquote(target))
    return targets


def missing_links(path: Path) -> list[str]:
    return [t for t in relative_links(path) if not (path.parent / t).exists()]


@pytest.mark.parametrize("doc", markdown_files())
def test_relative_links_resolve(doc: str) -> None:
    missing = missing_links(REPO_ROOT / doc)
    assert not missing, f"{doc} links to missing files: {missing}"


def _page(tmp_path: Path, text: str, *existing: str) -> Path:
    for name in existing:
        (tmp_path / name).write_text("x", encoding="utf-8")
    page = tmp_path / "page.md"
    page.write_text(text, encoding="utf-8")
    return page


def test_percent_encoded_links_resolve_to_the_decoded_filename(tmp_path: Path) -> None:
    page = _page(
        tmp_path,
        "[space](first%20guide.md) [accent](gu%C3%ADa.md) [cjk](%E6%96%87%E6%A1%A3.md)",
        "first guide.md",
        "guía.md",
        "文档.md",
    )

    assert relative_links(page) == ["first guide.md", "guía.md", "文档.md"]
    assert missing_links(page) == []


def test_percent_encoded_links_to_missing_files_are_reported_decoded(tmp_path: Path) -> None:
    page = _page(tmp_path, "[space](no%20such%20guide.md) [accent](falta%20gu%C3%ADa.md)")

    assert missing_links(page) == ["no such guide.md", "falta guía.md"]


def test_a_file_named_with_a_literal_percent_sequence_is_not_the_target(tmp_path: Path) -> None:
    # Only the undecoded name exists, so the link to "first guide.md" is still broken.
    page = _page(tmp_path, "[space](first%20guide.md)", "first%20guide.md")

    assert missing_links(page) == ["first guide.md"]


def test_the_fragment_is_cut_off_before_decoding(tmp_path: Path) -> None:
    page = _page(
        tmp_path,
        "[anchor](first%20guide.md#set-up) [hash](issue%23392.md) [both](issue%23392.md#notes)"
        " [gone](issue%23404.md#notes) [here](#top)",
        "first guide.md",
        "issue#392.md",
    )

    assert relative_links(page) == [
        "first guide.md",
        "issue#392.md",
        "issue#392.md",
        "issue#404.md",
    ]
    assert missing_links(page) == ["issue#404.md"]


def test_external_urls_stay_excluded_even_when_percent_encoded(tmp_path: Path) -> None:
    page = _page(
        tmp_path,
        "[web](https://example.com/first%20guide.md) [mail](mailto:a%40example.com)"
        " [plain](guide.md)",
        "guide.md",
    )

    assert relative_links(page) == ["guide.md"]


def test_markdown_files_handles_spaces_non_ascii_and_vendored(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[list[str], dict[str, object]]] = []

    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append((cmd, kwargs))
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout=(
                "README.md\0"
                "docs/first contribution.md\0"
                "docs/guía.md\0"
                "docs/文档.md\0"
                "parkinsons_Motor/static/README.md\0"
            ),
        )

    monkeypatch.setattr(subprocess, "run", fake_run)

    result = markdown_files()

    assert result == [
        "README.md",
        "docs/first contribution.md",
        "docs/guía.md",
        "docs/文档.md",
    ]
    assert len(calls) == 1
    cmd, kwargs = calls[0]
    assert cmd == ["git", "ls-files", "-z", "*.md"]
    assert kwargs["cwd"] == REPO_ROOT
    assert kwargs["check"] is True


def test_markdown_files_empty_output(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(args=cmd, returncode=0, stdout="")

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert markdown_files() == []
