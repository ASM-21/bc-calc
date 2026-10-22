# Changelog

All notable changes to this repo are listed here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions
follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
Breaking changes to outputs or schemas happen only in major versions.

## [Unreleased]

### Added

- Shared tools in `tools/`: claims checker, console example runner, schema
  validator, data dictionary generator, canonical JSON writer, polite HTTP
  client, one-issue-per-failure GitHub issue tool, static site offline check,
  social preview renderer, keepalive and ship check.
- Makefile targets `verify`, `claims`, `examples`, `test`, `lint` and
  `ship-check`.
- CI and keepalive workflows with third-party actions pinned to commit SHAs.
- "Report a wrong value" issue form.
- Documentation skeletons, LICENSE, NOTICE, CITATION.cff, CONTRIBUTING.md and
  ROADMAP.md.
- bc-calc package skeleton (`src/bc_calc/`): Result and Step with exact numbers
  and `explain()`, status and basis labels, error classes, formula registry,
  and `query.evaluate()` as the single entry point.
- JSON Schemas for queries, results, golden, reference and regression cases,
  test vectors and the formula registry.
- Test tier loader with schema validation and a test that runs every case.
- "Submit a golden case" issue form.
- Core formulas: level multiplier, cat health and attack with treasures,
  enemy health and attack under stage magnification (only where both
  sources agree), trait multipliers on offense and defense, attack timing
  from a supplied animation length or interval, hit damage with critical
  and Metal rules, burst damage, DPS with an expected value for critical
  hits, and damage taken.
- Formula registry (`src/bc_calc/formulas.json`) with sources and status
  for every formula.
- `ReadingsDisagree`: bc-calc answers only when every sourced reading of
  the arithmetic gives the same number.
- Reference tier: 37 cases from battlecatsinfo (MIT).
- docs/LIMITATIONS.md.

### Removed

- The template demo.
