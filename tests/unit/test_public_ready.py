"""Public-readiness checks (delta audit 3, docs/AUDIT.md): what a stranger sees once the repo
is public."""

from __future__ import annotations

import json
import subprocess

import pytest

from tests.corpus import ROOT

# Built from parts so that this file does not match itself.
SANDBOX_MARKERS = ("/home/" + "claude", "/tmp/" + "claude", "/root/" + ".", "claude.ai/code/"
                   + "session_")


def _tracked_text_files() -> list:
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
                             check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    files = []
    for name in out.decode("utf-8").split("\0"):
        path = ROOT / name
        if not name or not path.is_file():
            continue
        try:
            files.append((name, path.read_text(encoding="utf-8")))
        except UnicodeDecodeError:
            continue  # binary (the social preview)
    return files


def test_no_tracked_file_names_a_path_or_session_of_the_build_machine():
    """Delta audit 3: the inputs' PROVENANCE.json named where the dev-only zips sat on the
    build machine. Session links belong in commit trailers only."""
    found = [f"{name}: {marker}" for name, text in _tracked_text_files()
             for marker in SANDBOX_MARKERS if marker in text]
    assert not found, found


def test_readme_quick_start_clones_before_the_sample_commands():
    """Delta audit 3 d3-mi2: the quick start's commands read fixtures/, which a pip install
    from the tag does not bring, so the README gives the clone before the first such command
    and says where the full data comes from."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    quick = readme.split("## Use it in 30 seconds", 1)[1].split("\n## ", 1)[0]
    clone = quick.find("git clone https://github.com/ASM-21/bc-calc\ncd bc-calc\n")
    first_sample_command = quick.find("$ bc-calc ")
    assert clone != -1 and first_sample_command != -1
    assert clone < first_sample_command
    assert "fixtures/bc-dataset-sample-en" in quick[first_sample_command:]
    for path in ("README.md", "docs/DATASET.md"):
        text = (ROOT / path).read_text(encoding="utf-8")
        assert "https://github.com/ASM-21/bc-dataset/releases" in text, path


NOT_PUBLISHED_CAVEATS = ("readme-no-dataset-release", "dataset-not-yet-published")


def stale_caveats(published: bool, caveat_ids: list[str]) -> list[str]:
    """The not-published caveats must stand while bc-dataset has no release and go once the
    inputs come from a published one (docs/LAUNCH_CHECKLIST.md)."""
    if published:
        return [f"{c}: bc-dataset has published; rewrite this caveat and drop it from "
                "caveats.txt" for c in NOT_PUBLISHED_CAVEATS if c in caveat_ids]
    return [f"{c}: bc-dataset has not published; keep this caveat"
            for c in NOT_PUBLISHED_CAVEATS if c not in caveat_ids]


def _inputs_published() -> bool:
    inputs = ROOT / "docs" / "inputs" / "bc-dataset"
    prov = json.loads((inputs / "PROVENANCE.json").read_text(encoding="utf-8"))
    latest = json.loads((inputs / "LATEST.json").read_text(encoding="utf-8"))
    return bool(prov.get("published")) or any(
        r.get("published") or r.get("asset_url") for r in latest["regions"].values())


def test_not_published_caveats_follow_the_inputs():
    """Delta audit 3 d3-mi3: bc-calc goes public right after bc-dataset's first release, and
    then README and DATASET must stop saying there is none."""
    lines = (ROOT / "caveats.txt").read_text(encoding="utf-8").splitlines()
    ids = [x.strip() for x in lines if x.strip() and not x.startswith("#")]
    assert stale_caveats(_inputs_published(), ids) == []


def test_stale_caveats_catches_both_directions():
    assert stale_caveats(True, list(NOT_PUBLISHED_CAVEATS)) and stale_caveats(False, [])
    assert stale_caveats(True, []) == [] and stale_caveats(False, list(NOT_PUBLISHED_CAVEATS)) == []


def test_dev_only_zips_are_named_by_file_name_only():
    prov = json.loads((ROOT / "docs" / "inputs" / "bc-dataset" / "PROVENANCE.json")
                      .read_text(encoding="utf-8"))
    for key, asset in prov.get("release_assets_dev_only", {}).items():
        assert "/" not in asset["path"] and asset["path"].endswith(".zip"), key


def test_synthetic_worked_examples_say_truly_why_they_are_synthetic():
    """Delta audit 3 d3-mi5: the pages said no form in the committed sample has the ability,
    but the sample's ability rows list critical for en unit 6 form 2, whose stats row is past
    the sample's first 20 rows. The claim now names forms whose stats are in the sample, and
    this checks it against the sample for every ability an example adds synthetically."""
    import csv
    import importlib.util

    spec = importlib.util.spec_from_file_location("formula_docs",
                                                  ROOT / "tools" / "formula_docs.py")
    formula_docs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(formula_docs)
    sample = ROOT / "fixtures" / "bc-dataset-sample-en"
    with (sample / "unit_form_stats.csv").open(encoding="utf-8", newline="") as f:
        with_stats = {(r["unit_id"], r["form"]) for r in csv.DictReader(f)}
    with (sample / "unit_form_abilities.csv").open(encoding="utf-8", newline="") as f:
        carriers: dict[str, set] = {}
        for r in csv.DictReader(f):
            carriers.setdefault(r["ability"], set()).add((r["unit_id"], r["form"]))
    assert carriers.get("critical") and not carriers["critical"] & with_stats
    checked = set()
    for query, text in formula_docs._sample_queries().values():
        if "a SYNTHETIC ability added" not in text:
            continue
        assert "no form whose stats are in the committed sample has this ability" in text
        for ability in query["cat"]["abilities"]:
            assert not carriers.get(ability["name"], set()) & with_stats, ability["name"]
            checked.add(ability["name"])
    assert {"critical", "massive_damage", "insane_damage", "resistant",
            "insanely_tough"} <= checked
    for page in sorted((ROOT / "docs" / "formulas").glob("*.md")):
        assert "no form in the committed sample has" not in page.read_text(encoding="utf-8")
