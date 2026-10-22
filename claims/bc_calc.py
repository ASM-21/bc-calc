"""Claim producers for bc-calc: counts from the formula registry and the test tiers.

Every number about formulas or test cases in README.md and docs/ comes from here
(CLAUDE.md A6). `make claims` rewrites the markers; `make verify` fails when a
marker is stale.
"""

from __future__ import annotations

from bc_calc import registry
from tests.corpus import counts


def _status(label: str):
    return lambda: str(registry.status_counts()[label])


def _tier(tier: str):
    return lambda: str(counts()[tier])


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
}
