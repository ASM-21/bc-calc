<!-- skeleton -->
# Accuracy

How far each output of this tool can be trusted (CLAUDE.md A3). The full status table per formula is written in milestone M4 from the formula registry (`src/bc_calc/formulas.json`).

## Status counts

Formulas in the registry: <!-- claim:formulas-total -->31<!-- /claim -->.

| Status | Formulas |
|---|---|
| verified-in-game | <!-- claim:formulas-verified-in-game -->0<!-- /claim --> |
| cross-checked | <!-- claim:formulas-cross-checked -->0<!-- /claim --> |
| cross-checked* | <!-- claim:formulas-cross-checked-star -->21<!-- /claim --> |
| single-source | <!-- claim:formulas-single-source -->10<!-- /claim --> |
| unverified | <!-- claim:formulas-unverified -->0<!-- /claim --> |

<!-- caveat:cross-checked-asterisk -->`cross-checked*` means two implementations agree, Battle Cats Ultimate and battlecatsinfo, but nobody has shown that battlecatsinfo worked its formulas out independently of Battle Cats Ultimate (docs/OPEN_QUESTIONS.md Q2). If it did not, those formulas are really single-source. A Miraheze wiki read or an in-game golden case would settle each one.

## Test tiers

| Tier | Cases | What it proves |
|---|---|---|
| golden (`tests/golden/`) | <!-- claim:cases-golden -->0<!-- /claim --> | A person saw this value in the game. The only tier that can make a formula verified-in-game. |
| reference (`tests/reference/`) | <!-- claim:cases-reference -->37<!-- /claim --> | Another implementation gives the same value. Agreement between programs, not with the game. |
| regression (`tests/regression/`) | <!-- claim:cases-regression -->200<!-- /claim --> | bc-calc gave this value before. Nothing more. |

<!-- caveat:regression-proves-nothing -->Regression cases are bc-calc's own earlier outputs. They catch accidental changes between versions. They prove nothing about the game, and a formula never gains status from them.

The formula registry is stored as canonical JSON. This check is run by `make examples`:

```console example
$ python tools/stable_json.py --check src/bc_calc/formulas.json
ok: 1 file(s) already canonical
```

## What the statuses mean

One plain line per status and per basis.

## Unverified items

Every unverified item. These ship disabled or hidden.

## Known limits

Scope limits and caveats, each marked with a caveat marker listed in caveats.txt.
