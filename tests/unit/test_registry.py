"""The formula registry matches the code: every formula id the code uses is registered,
every registered formula is used, every formula has a source, and nothing shipped
is unverified."""

from __future__ import annotations

import re
from pathlib import Path

from bc_calc import registry
from bc_calc.labels import Status

SRC = Path(__file__).resolve().parents[2] / "src" / "bc_calc"
STEP_ID = re.compile(r'Step\(\s*(?:f?"[^"]*"|[a-z_.]+),\s*"([a-z_]+)"', re.S)


def _ids_in_code() -> set[str]:
    found: set[str] = set()
    for path in SRC.glob("*.py"):
        found |= set(STEP_ID.findall(path.read_text(encoding="utf-8")))
    return found


def test_every_formula_id_in_code_is_registered_and_every_registered_one_is_used():
    in_code = _ids_in_code()
    registered = set(registry.formulas())
    assert in_code, "the pattern found no Step(...) calls"
    assert in_code - registered == set()
    assert registered - in_code == set()


def test_every_formula_has_a_source_except_caller_input():
    for formula in registry.formulas().values():
        if formula.id == "attack_interval_supplied":
            continue
        assert formula.raw["sources"], formula.id


def test_cross_checked_formulas_cite_two_different_sources():
    for formula in registry.formulas().values():
        if formula.status is Status.CROSS_CHECKED:
            names = {s["name"] for s in formula.raw["sources"]}
            assert len(names) >= 2, formula.id


def test_no_unverified_formula_ships():
    assert registry.status_counts()["unverified"] == 0


def test_status_label_marks_unproven_independence():
    assert registry.get("strong_attack").status_label == "single-source"  # BCU only (D43)
    assert registry.get("cat_hp").status_label == "cross-checked*"  # BCU and the wiki (D40)
    assert registry.get("dps").status_label == "single-source"


def test_plain_cross_checked_needs_an_in_game_source():
    """D40 (Andrew, 2026-10-31): agreement without shown independence is cross-checked*.
    Today only an in-game golden case (S4) shows independence, so plain cross-checked needs one."""
    for formula in registry.formulas().values():
        if formula.status is Status.CROSS_CHECKED and not formula.independence_unproven:
            assert "S4" in {s["tier"] for s in formula.raw["sources"]}, formula.id


def test_wiki_formulas_say_so_in_their_note():
    assert "Battle Cats Wiki" in registry.get("cat_hp").status_note
    assert "battlecatsinfo" in registry.get("strong_attack").status_note


def test_battlecatsinfo_never_counts_as_a_second_source():
    """D43: battlecatsinfo took most formulas from BCU, so BCU plus battlecatsinfo is one source."""
    for formula in registry.formulas().values():
        if formula.status is Status.CROSS_CHECKED:
            others = {s["name"] for s in formula.raw["sources"]
                      if s["name"] not in ("battlecatsinfo",) and s["tier"] != "S1"}
            assert len(others) >= 2, formula.id


def test_single_source_note_names_bcu_only_when_bcu_is_cited():
    """Delta audit: burst_damage and dps cite only battlecatsinfo, so their note must not say
    their one source is Battle Cats Ultimate."""
    for formula in registry.formulas().values():
        names = {s["name"] for s in formula.raw["sources"]}
        if "One source: Battle Cats Ultimate" in formula.status_note:
            assert any(n.startswith("Battle Cats Ultimate") for n in names), formula.id
    assert "Battle Cats Ultimate" not in registry.get("dps").status_note
    assert "not a second source" in registry.get("enemy_hp").status_note  # level_total moved (D48)


def test_wiki_notes_do_not_promise_an_asterisk_a_formula_does_not_have():
    """Delta audit: after D43 seven wiki notes still said "so the asterisk stays"."""
    for formula in registry.formulas().values():
        text = formula.raw.get("wiki_check") or ""
        if formula.status_label != "cross-checked*":
            assert "asterisk" not in text, formula.id


DOCS = SRC.parents[1] / "docs"


def _wiki_pages(formula) -> set[str]:
    """Titles of the wiki pages a formula cites (from the oldid URL)."""
    return {re.search(r"title=([^&]+)&", s["url"]).group(1)
            for s in formula.raw["sources"] if s["tier"] == "S3"}


def test_accuracy_short_version_names_every_cross_checked_formula():
    """Delta audit 2: after D48 the short version still said that everything but the level,
    treasure, critical and Metal formulas rests on Battle Cats Ultimate alone."""
    text = (DOCS / "ACCURACY.md").read_text(encoding="utf-8")
    short = next(p for p in text.split("\n\n") if p.startswith("Short version:"))
    for formula in registry.formulas().values():
        named = f"`{formula.id}`" in short
        assert named == (formula.status is Status.CROSS_CHECKED), formula.id


def test_human_verification_step_10_covers_every_page_the_wiki_formulas_rest_on():
    """Delta audit 2: step 10 (where the wiki's formulas came from) still named only the pages
    of D40 and said "seven formulas" after D48 added the frame rate and the attack cycle."""
    text = (DOCS / "HUMAN_VERIFICATION.md").read_text(encoding="utf-8")
    step = next(line for line in text.splitlines() if line.startswith("10. "))
    pages = set()
    for formula in registry.formulas().values():
        if formula.status is Status.CROSS_CHECKED:
            pages |= _wiki_pages(formula)
    assert pages
    for page in pages:
        assert page.replace("_", " ") in step.replace("_", " "), page
    assert "seven" not in step


def test_wiki_notes_say_the_wiki_states_a_rule_only_where_it_does():
    """Delta audit 2: the wiki gives the cooldown as 2x - 1 and calls 2x other tools'
    convention; it does not state tba_frames (2x) by itself. D56: it does state backswing in
    words (Attack Timings, Derived terms > Backswing; captures/2026-11-26-wiki-checks.md)."""
    text = registry.get("tba_frames").raw["wiki_check"]
    assert "states this rule" not in text.replace("does not state this rule", "")
    assert "does not state this rule" in text
    assert "2x - 1" in text
    backswing = registry.get("backswing").raw["wiki_check"]
    assert "states this rule in words" in backswing
    assert "does not state" not in backswing
    assert "Backswing is the amount of time between the attack dealing damage" in backswing


def test_a_rule_the_wiki_only_implies_is_not_a_second_source():
    """D54 (Andrew, 2026-11-25): a wiki page counts as a second source only where it states a
    rule. tba_frames is implied by Attack Timings' 2x - 1 cooldown convention, so it is
    single-source. D56 (2026-11-26) corrects D54 for backswing: the page states it in words, so
    it is cross-checked* (BCU plus the wiki). No formula whose wiki note says the page does not
    state its rule may rest on the wiki for cross-checked."""
    tba = registry.get("tba_frames")
    assert tba.status is Status.SINGLE_SOURCE and tba.independence_unproven is False
    assert "2x - 1 cooldown convention" in tba.raw["wiki_check"]
    backswing = registry.get("backswing")
    assert backswing.status is Status.CROSS_CHECKED and backswing.independence_unproven is True
    assert backswing.status_label == "cross-checked*"
    for formula in registry.formulas().values():
        if "does not state this rule" in (formula.raw.get("wiki_check") or ""):
            assert formula.status is not Status.CROSS_CHECKED, formula.id
    counts = registry.status_counts()
    # 15 since D58 (2026-12-14) added the four Witch and EVA Angel Killer factors.
    assert (counts["cross-checked*"], counts["single-source"]) == (15, 20)


def test_wiki_sections_are_the_ones_read_on_2026_11_26():
    """d2-mi9: the section names of the 2026-11-11 quotes, as read on 2026-11-26
    (captures/2026-11-26-wiki-checks.md section 3)."""
    want = {
        "frame_rate": "Special Abilities, section Notes",
        "level_total": "Level-up, section Explanation",
        "attack_interval": "Attack Timings, section Derived terms > Attack Cycle",
        "tba_frames": "Attack Timings, section Terms > Time Between Attacks",
        "backswing": ("Attack Timings, sections Derived terms > Backswing and Derived terms > "
                      "Attack Cycle"),
    }
    for formula_id, path in want.items():
        paths = [s["path"] for s in registry.get(formula_id).raw["sources"] if s["tier"] == "S3"]
        assert path in paths, (formula_id, paths)
    for formula in registry.formulas().values():
        for s in formula.raw["sources"]:
            assert s["path"] not in ("Special Abilities, section frames",
                                     "Level-up, section Level Caps",
                                     "Attack Timings, section attack cycle"), formula.id
    frame = next(s for s in registry.get("frame_rate").raw["sources"] if s["tier"] == "S3")
    assert "519918" in frame["note"] and "515398" in frame["url"]


def test_a_section_read_at_a_later_revision_says_so():
    """Delta audit 3 d3-mi4: the 2026-11-26 read of Special Abilities was of revision 519918;
    bc-calc cites 515398, which nobody reopened, so the note must not say the section was seen
    there (captures/2026-11-26-wiki-checks.md section 3)."""
    frame = next(s for s in registry.get("frame_rate").raw["sources"] if s["tier"] == "S3")
    assert "oldid=515398" in frame["url"]
    assert "at revision 519918" in frame["note"]
    assert "515398 was not reopened" in frame["note"]
    assert "is in Notes and is still present" not in frame["note"]
