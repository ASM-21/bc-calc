"""The BCData credit, in the words its maintainer asked for, wherever data values are shown
or shipped (docs/DECISIONS.md D51)."""

from __future__ import annotations

import json

import pytest

from bc_calc.dataset import BCDATA_CREDIT
from tests.corpus import ROOT

SHOWN = ["README.md", "NOTICE", "docs/DATASET.md", "docs/ACCURACY.md", "docs/RECON.md",
         "tests/golden/CANDIDATES.md",
         # Delta audit 2: these show data values too (example output; the self-check's rows).
         "docs/CLI.md", "docs/SELF_CHECK.md"]


def test_the_credit_is_the_maintainers_wording():
    assert BCDATA_CREDIT == (
        "game data sourced from BCData (https://git.battlecatsmodding.org/fieryhenry/BCData) "
        "which is hosted by fieryhenry (https://codeberg.org/fieryhenry)")


@pytest.mark.parametrize("path", SHOWN)
def test_docs_that_show_data_carry_the_credit(path):
    assert BCDATA_CREDIT in (ROOT / path).read_text(encoding="utf-8")


def test_formula_pages_with_real_rows_carry_the_credit():
    pages = [p for p in sorted((ROOT / "docs" / "formulas").glob("*.md"))
             if "real bc-dataset rows" in p.read_text(encoding="utf-8")]
    assert pages
    for page in pages:
        assert BCDATA_CREDIT in page.read_text(encoding="utf-8"), page.name


def test_shipped_rows_carry_the_credit():
    prov = json.loads((ROOT / "fixtures" / "bc-dataset-sample-en" / "PROVENANCE.json")
                      .read_text(encoding="utf-8"))
    assert prov["credit"] == BCDATA_CREDIT
    for path in sorted((ROOT / "tests" / "wiki").glob("W*.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        if case["query"].get("input_source"):
            assert BCDATA_CREDIT in case["inputs_from"], path.name


def test_notice_lists_every_wiki_revision_bc_calc_uses():
    """Delta audit 2: NOTICE said "the eleven cat pages" for ten pages (Madoka Cat has two
    forms). Every wiki revision a formula cites must be named in NOTICE, and the count of cat
    pages behind the attack-cycle wiki cases must be right."""
    import re

    notice = (ROOT / "NOTICE").read_text(encoding="utf-8")
    formulas = json.loads((ROOT / "src" / "bc_calc" / "formulas.json").read_text(encoding="utf-8"))
    for formula in formulas["formulas"]:
        for source in formula["sources"]:
            if source["tier"] == "S3":
                oldid = re.search(r"oldid=(\d+)", source["url"]).group(1)
                assert oldid in notice, (formula["id"], oldid)
    pages = set()
    for path in sorted((ROOT / "tests" / "wiki").glob("W*.json")):
        url = json.loads(path.read_text(encoding="utf-8"))["revision_url"]
        title = re.search(r"title=([^&]+)&", url).group(1)
        if title not in ("Level-up", "Attack_Timings"):
            pages.add(title)
    words = {10: "ten", 11: "eleven", 12: "twelve"}
    assert f"the {words[len(pages)]} cat pages" in notice
