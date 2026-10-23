"""Claim producers for bc-calc: counts from the formula registry, the test tiers and
the readings scans of bc-dataset releases.

Every number about formulas, test cases or scans in README.md and docs/ comes from
here (CLAUDE.md A6). `make claims` rewrites the markers; `make verify` fails when a
marker is stale.
"""

from __future__ import annotations

import json
from pathlib import Path

from bc_calc import registry
from tests.corpus import counts

ROOT = Path(__file__).resolve().parent.parent
SCANS = ROOT / "docs" / "scans"


def _status(label: str):
    return lambda: str(registry.status_counts()[label])


def _tier(tier: str):
    return lambda: str(counts()[tier])


def _scan_files() -> dict[str, dict]:
    out = {}
    for path in sorted(SCANS.glob("readings-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        out[data["input_source"]["region"]] = data
    return out


def _scan(region: str, key: str):
    return lambda: f"{_scan_files()[region]['counts'][key]:,}"


def _scan_version(region: str):
    return lambda: _scan_files()[region]["input_source"]["game_version"]


def _scan_share(region: str):
    def share() -> str:
        c = _scan_files()[region]["counts"]
        return f"{100 * c['stat_readings_disagree'] / c['stat_calculations']:.1f}%"
    return share


CLAIMS = {
    "formulas-total": lambda: str(len(registry.formulas())),
    "formulas-verified-in-game": _status("verified-in-game"),
    "formulas-cross-checked": _status("cross-checked"),
    "formulas-cross-checked-star": _status("cross-checked*"),
    "formulas-single-source": _status("single-source"),
    "formulas-unverified": _status("unverified"),
    "cases-golden": _tier("golden"),
    "cases-reference": _tier("reference"),
    "cases-regression": _tier("regression"),
    "cases-wiki": _tier("wiki"),
    "cases-vectors": lambda: str(sum(counts().values())),
}
for _region in ("en", "jp", "kr", "tw"):
    CLAIMS[f"scan-{_region}-version"] = _scan_version(_region)
    CLAIMS[f"scan-{_region}-share"] = _scan_share(_region)
    for _key in ("forms", "stat_calculations", "stat_readings_disagree",
                 "forms_with_a_disagreement", "burst_answered", "burst_needs_ability_hits",
                 "burst_unmodeled_ability", "burst_readings_disagree"):
        CLAIMS[f"scan-{_region}-{_key.replace('_', '-')}"] = _scan(_region, _key)
