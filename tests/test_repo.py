"""The rules of this repo, checked by the computer."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", ROOT / "CLAUDE.md", *sorted((ROOT / "docs").rglob("*.md"))]


@pytest.mark.parametrize("path", ["photos/me.png", "me.jpg", "models/a.task", "docs/me.webp", "x.mp4"])
def test_git_never_takes_photos_videos_or_models(path):
    found = subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT)
    assert found.returncode == 0


@pytest.mark.parametrize("doc", DOCS, ids=lambda doc: doc.name)
def test_every_doc_has_an_overview_and_working_links(doc):
    text = doc.read_text(encoding="utf-8")
    assert "## Overview" in text and "## Outline" in text
    headings = {
        re.sub(r"[^\w\- ]", "", line.lstrip("# ")).strip().lower().replace(" ", "-")
        for line in text.splitlines()
        if line.startswith("#")
    }
    for link in re.findall(r"\]\(([^)]+)\)", text):
        if link.startswith("#"):
            assert link[1:] in headings, link
        elif not link.startswith("http"):
            assert (doc.parent / link.split("#")[0]).exists(), link


def test_every_doc_can_be_reached_from_the_readme():
    reached, waiting = set(), [ROOT / "README.md"]
    while waiting:
        doc = waiting.pop()
        if doc in reached:
            continue
        reached.add(doc)
        links = re.findall(r"\]\(([^)#]+\.md)", doc.read_text(encoding="utf-8"))
        waiting += [(doc.parent / link).resolve() for link in links if "://" not in link]
    assert set(DOCS) <= reached
