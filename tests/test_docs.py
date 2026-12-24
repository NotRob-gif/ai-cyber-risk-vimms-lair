"""Checks the write-ups for broken links, so nobody clicks into a dead end."""

import re

import pytest

from riskcase import settings

PAGES = [settings.ROOT / "README.md", *sorted((settings.ROOT / "docs").glob("*.md")),
         settings.ROOT / "data" / "README.md", settings.ROOT / "aws" / "README.md"]


def anchors(page):
    """The #names GitHub gives to a page's headings."""
    headings = re.findall(r"^#+ (.+)$", page.read_text(encoding="utf-8"), re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in headings}


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(settings.ROOT)))
def test_every_link_to_a_file_works(page):
    for link in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
        if link.startswith(("http://", "https://")):
            continue
        path, _, anchor = link.partition("#")
        target = (page.parent / path).resolve() if path else page
        assert target.exists(), f"{link} does not exist"
        if anchor and target.suffix == ".md":
            assert anchor in anchors(target), f"{link} points to a heading that does not exist"


def test_the_readme_leads_to_every_write_up():
    linked = set(re.findall(r"\(docs/([\w-]+\.md)", (settings.ROOT / "README.md").read_text(encoding="utf-8")))
    assert linked == {page.name for page in (settings.ROOT / "docs").glob("*.md")}
