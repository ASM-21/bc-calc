"""Result and Step: every answer comes with the steps that produced it.

Numbers inside bc-calc are exact: integers, or fractions.Fraction for
multipliers and averages. A step shows exact values, so a reader can redo it by
hand. Conversion to float happens only when writing JSON.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any

from bc_calc import registry
from bc_calc.labels import Basis, Status, weakest_status

RESULT_SCHEMA_VERSION = "1.2.0"
Number = int | Fraction


def exact_text(value: Any) -> str:
    """Show a number exactly: integers as is, terminating fractions as decimals,
    other fractions as a/b with an approximate decimal."""
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return str(value.numerator)
        den = value.denominator
        while den % 2 == 0:
            den //= 2
        while den % 5 == 0:
            den //= 5
        if den == 1:
            return _terminating_decimal(value)
        return f"{value.numerator}/{value.denominator} (about {float(value):.6g})"
    return str(value)


def _terminating_decimal(value: Fraction) -> str:
    sign = "-" if value < 0 else ""
    value = abs(value)
    whole = value.numerator // value.denominator
    rest = value - whole
    digits = []
    while rest:
        rest *= 10
        digit = rest.numerator // rest.denominator
        digits.append(str(digit))
        rest -= digit
    return f"{sign}{whole}." + "".join(digits)


def json_number(value: Any) -> Any:
    """Convert exact numbers to JSON numbers: int stays int, Fraction becomes int or float."""
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return value.numerator
        return float(value)
    if isinstance(value, Mapping):
        return {k: json_number(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_number(v) for v in value]
    return value


@dataclass(frozen=True)
class Step:
    """One step: label, formula id, the inputs it used, its output and an optional note."""

    label: str
    formula_id: str
    inputs: Mapping[str, Any]
    output: Any
    note: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "formula_id": self.formula_id,
            "inputs": json_number(dict(self.inputs)),
            "output": json_number(self.output),
            "note": self.note,
        }

    def explain(self, number: int) -> str:
        shown = ", ".join(f"{k} = {exact_text(v)}" for k, v in self.inputs.items()) or "constant"
        line = f"{number}. {self.label} [{self.formula_id}]: {shown} -> {exact_text(self.output)}"
        if self.note:
            line += f"\n   note: {self.note}"
        return line


@dataclass(frozen=True)
class Expected:
    """Expected (average) value over chance-based abilities. Always basis modeled."""

    value: Number
    probability_pct: Number
    steps: tuple[Step, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "value": json_number(self.value),
            "basis": str(Basis.MODELED),
            "probability_pct": json_number(self.probability_pct),
            "steps": [s.to_dict() for s in self.steps],
        }


@dataclass(frozen=True)
class Result:
    """The answer to one calculation.

    value is the guaranteed value (no chance-based ability triggered).
    expected, when present, is the average with chance-based abilities (basis modeled).
    status is the weakest status among the formulas used in steps.
    """

    quantity: str
    value: Number
    unit: str
    steps: tuple[Step, ...]
    basis: Basis = Basis.DERIVED
    expected: Expected | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)
    input_source: Mapping[str, Any] | None = None

    @property
    def formula_ids(self) -> list[str]:
        ids: list[str] = []
        all_steps = list(self.steps) + (list(self.expected.steps) if self.expected else [])
        for step in all_steps:
            if step.formula_id not in ids:
                ids.append(step.formula_id)
        return ids

    @property
    def status(self) -> Status:
        return weakest_status([registry.get(fid).status for fid in self.formula_ids])

    @property
    def independence_unproven(self) -> bool:
        """True when the status is cross-checked and a cross-checked formula used rests on
        sources whose independence is not shown (shown to people as cross-checked*)."""
        return self.status is Status.CROSS_CHECKED and any(
            registry.get(fid).independence_unproven
            for fid in self.formula_ids
            if registry.get(fid).status is Status.CROSS_CHECKED
        )

    @property
    def status_label(self) -> str:
        """cross-checked* when any cross-checked formula used rests on unproven independence."""
        return "cross-checked*" if self.independence_unproven else str(self.status)

    @property
    def status_note(self) -> str:
        weakest = self.status
        for fid in self.formula_ids:
            formula = registry.get(fid)
            if formula.status is weakest and (
                weakest is not Status.CROSS_CHECKED or formula.independence_unproven
            ):
                return formula.status_note
        for fid in self.formula_ids:
            if registry.get(fid).status is weakest:
                return registry.get(fid).status_note
        return "No formulas were used."

    def to_dict(self) -> dict[str, Any]:
        from bc_calc import __version__

        return {
            "schema_version": RESULT_SCHEMA_VERSION,
            "quantity": self.quantity,
            "value": json_number(self.value),
            "unit": self.unit,
            "basis": str(self.basis),
            "status": str(self.status),
            "independence_unproven": self.independence_unproven,
            "status_note": self.status_note,
            "steps": [s.to_dict() for s in self.steps],
            "expected": self.expected.to_dict() if self.expected else None,
            "notes": list(self.notes),
            "input_source": _with_credit(self.input_source),
            "bc_calc_version": __version__,
        }

    def explain(self) -> str:
        """Print-friendly explanation: every step, then the value, basis and status."""
        lines = [f"{self.quantity}: {exact_text(self.value)} {self.unit}"]
        lines.append(f"status: {self.status_label} ({self.status_note})")
        lines.append(f"basis: {self.basis}")
        lines.append("steps:")
        lines.extend(step.explain(i) for i, step in enumerate(self.steps, start=1))
        if self.expected is not None:
            chance = exact_text(self.expected.probability_pct)
            lines.append(
                f"expected value (basis modeled, chance {chance}%): "
                f"{exact_text(self.expected.value)} {self.unit}"
            )
            lines.extend(
                step.explain(i) for i, step in enumerate(self.expected.steps, start=1)
            )
        for note in self.notes:
            lines.append(f"note: {note}")
        if self.input_source is not None:
            lines.append(f"input: {source_line(self.input_source)}")
        return "\n".join(lines)


def _with_credit(source: Mapping[str, Any] | None) -> dict[str, Any] | None:
    """The input source for JSON, with BCData's credit (D55). A query file written before
    query schema 1.2.0 has no data_credit; the result still carries it."""
    if source is None:
        return None
    from bc_calc.dataset import BCDATA_CREDIT

    return {**source, "data_credit": source.get("data_credit") or BCDATA_CREDIT}


def source_line(source: Mapping[str, Any]) -> str:
    """One line naming the dataset, region, version and upstream commit of the inputs."""
    commit = source.get("source_commit") or "unknown"
    text = (f"{source['dataset']} {source['region']} {source['game_version']} "
            f"(from {source['origin']}; upstream {source.get('source_name') or 'unknown'} "
            f"at {commit[:12]})")
    if source.get("partial"):
        text += "; partial tables (a sample)"
    return text
