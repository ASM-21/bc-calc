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
