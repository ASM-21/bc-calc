# Roadmap

Scope grows only after the current version is accurate and passes its audit.

## Now

- Stage 3: an independent audit by a fresh session (CLAUDE.md A12).
- Golden cases from players (tests/golden/CANDIDATES.md), starting with the rounding boundaries.
- Wait for bc-dataset's first published release, then tag v0.1.0.

## Next (v1.1, only with sources)

- Talents (Q13).
- Attack interval from data, once a source publishes the attack animation length (Q3).
- Per-hit ability flags, once bc-dataset publishes them (Q21). Enemy abilities and star values are read since D57.
- Witch and EVA Angel Killer: done (D58). An in-game look would make them `verified-in-game` (docs/HUMAN_VERIFICATION.md item 13).
- Abilities that cannot change damage per hit, on either side: done (D60).
- Colossus, Behemoth and Sage slayers and Metal Killer against their own trait; savage blow and strengthen; then waves and surges. These are what still refuse (D60 lists the counts).

## Later (experimental, after the definition of done)

- A JavaScript port checked against tests/vectors/ in CI (docs/PORTING.md).
- Combos.

## Not planned

- Full battle simulation (Battle Cats Ultimate does that).
- Anything CLAUDE.md section 3 rules out: save editing, account access, game assets, raw game files, hosting or paid services.
