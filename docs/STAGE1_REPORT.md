# Stage 1 report: bc-calc

Date: 2026-10-21 (work began 2026-10-19; paused for a usage limit and a sandbox restart). Details and citations: docs/RECON.md. Unresolved items: docs/OPEN_QUESTIONS.md. Choices: docs/DECISIONS.md.

## Verdict: INCONCLUSIVE (leaning GO WITH CHANGES)

The deciding stop condition is the first NO-GO rule: level scaling, attack timing and damage must be sourced from BCU plus at least one independent source (wiki or data file). The Miraheze wiki, which is the named second source, was blocked, so that rule could not be tested as written.

Blocked hosts that matter: battlecats.miraheze.org (curl and WebFetch), codeberg.org and git.battlecatsmodding.org (current BCData), plus battlecats.fandom.com, gitlab.com, bc.godfat.org, thanksfeanor.pythonanywhere.com, api.github.com search and github.com web search.

What was verified anyway:
- BCU source, read at a pinned commit, gives every v1 formula.
- A second, separate implementation, battlecatsinfo (MIT, maintained), agrees with BCU on:
  - the level multiplier
  - the cat HP and attack integer steps
  - the treasure factors
  - the trait multipliers
  - the attack interval rule (all 2,177 form rows in its data fit BCU's rule)
- Real stat data exists: BCData's GitHub copy, stale at en 14.7.0 and jp 15.0.0, parses as BCU reads it.

So the second NO-GO rule (no real data) is not triggered.

If Andrew accepts battlecatsinfo as the independent source (decision 2), or a short rerun reads the wiki and it agrees, the verdict becomes GO WITH CHANGES. Recommendation: rerun only the wiki reads (section 1 of RECON.md) with open network.

## Evidence table

Status per CLAUDE.md A3. `cross-checked*` means BCU and battlecatsinfo agree but their independence is not proven (Q2). Nothing can be `verified-in-game` here.

| # | Upstream fact | Source(s) | Result | Status |
|---|---|---|---|---|
| 1 | Level multiplier = 1 - g0/100 + sum of g[block]/100 per level, with level and plus-level added together | BCU UnitLevel.java 66-80, EForm.java 41; battlecatsinfo unit.mjs 2504-2512 | Agree when g0 = 20 (battlecatsinfo fixes the start at 0.8) | cross-checked* (Q8 for g0 not 20) |
| 2 | Growth curve and max levels come from unitlevel.csv (20 values) and unitbuy.csv (columns 50, 51) | BCU PackData.java 224-257; BCData ce139aa files fetched | Files exist and have that shape | single-source for column meaning |
| 3 | Treasure attack and HP factor = 1 + 0.005 * treasure | BCU Treasure.java 147-149, 263-265; battlecatsinfo unit.mjs 350-355 | Agree | cross-checked* |
| 4 | Treasure maximum 300 | BCU Data.java 1183 | Default value only | single-source (Q11) |
| 5 | Cat HP = trunc(round(base * levelMult) * treasure), then the combo step | BCU Entity.java 1508-1513; battlecatsinfo unit.mjs 1376-1386 | Agree (no combo) | cross-checked* |
| 6 | Cat attack per hit, same steps | BCU AtkModelEntity.java 75; battlecatsinfo unit.mjs 1468-1490 | Agree (no combo); combo step disagrees (round vs trunc) | cross-checked* (combo: unverified) |
| 7 | Enemy stats under stage magnification and crowns | BCU Entity.java 1491, AtkModelEntity.java 51, EStage.java 34, 79-80; battlecatsinfo unit.mjs 484-486, 782 | Disagree on rounding order | unverified (Q4, Q5) |
| 8 | Alien and starred alien treasure factors (7 - t/100, 16 - t/100) | BCU Treasure.java 140-142, 457-461; battlecatsinfo unit.mjs 383-388 | Agree | cross-checked* |
| 9 | 30 frames per second | BCU EStage.java 49 (indirect); battlecatsinfo unit.mjs 538-544 | Agree, both indirect | cross-checked* (Q10) |
| 10 | TBA in frames = CSV value * 2 | BCU DefaultData.java 61-62; battlecatsinfo catstat.tsv (Basic Cat 30 vs CSV 15) | Agree | cross-checked* |
| 11 | Attack interval = longPre + max(TBA - 1, backswing) | BCU DefaultData.java 41-48; battlecatsinfo catstat.tsv, 2,177 of 2,177 rows | Agree | cross-checked* |
| 12 | Backswing comes from attack animation length (maanim), not the stat CSV | BCU AnimU.java 80-83, MaAnim.java 85-103; BCData has no .maanim files | Data for it is missing from BCData's GitHub copy | single-source; data UNKNOWN until bc-dataset (Q3) |
| 13 | Multi-hit delays: pre, pre1 - pre, pre2 - pre1 | BCU DefaultData.java 95-115 | Read | single-source |
| 14 | Strong Against: attack 1.5 + 0.1 * fruit, damage taken 0.5 - fruit/30 | BCU Treasure.java 359-392, 410-414; battlecatsinfo unit.mjs 368-373, 1521, 1678 | Agree | cross-checked* |
| 15 | Massive Damage 3 + fruit/3; Insane Damage 5 + fruit/3 | BCU Treasure.java 394-405; battlecatsinfo unit.mjs 374-376, 1674-1676 | Agree | cross-checked* |
| 16 | Resistant 0.25 - fruit/60; Insanely Tough 1/6 - fruit/126 | BCU Treasure.java 419-452; battlecatsinfo unit.mjs 377-379, 1517-1519 | Agree (1/5 and 1/7 at full fruit) | cross-checked* |
| 17 | Integer truncation after each damage multiplier, in BCU's order | BCU EEnemy.java 86-157, EUnit.java 298-365 | battlecatsinfo uses floats for display, so it does not confirm this | single-source |
| 18 | Critical hit doubles damage | BCU AtkModelEntity.java 282-283, Entity.java 2495-2517; battlecatsinfo unit.mjs (times 2) | Agree | cross-checked* |
| 19 | Non-critical hit on Metal does 1 damage | BCU Entity.java 2505-2511 | Read | single-source |
| 20 | Witch Killer and Eva Killer damage taken | BCU Treasure.java 277-293; battlecatsinfo unit.mjs 1507-1510 | Disagree (look swapped) | unverified (Q6) |
| 21 | Which abilities are probabilistic (knockback, freeze, slow, critical, savage blow, and others) | BCU DataUnit.java 61-70, 142-143 | Read | single-source |
| 22 | Talent effects | BCU PCoin.java (not read) | Not read | unverified (Q13) |
| 23 | Game versions: global 15.6, Japan 15.7 | BCU-assets commits (15.5.1, Jul 2026); BCData GitHub (en 14.7.0, jp 15.0.0) | Not confirmed | unverified (Q14) |
| 24 | Fandom wiki stale after 13.6 | none reachable | Blocked | unverified (Q15) |

## What failed or is unverified

- No Miraheze page could be read, so there are no S3 citations and no BCU-versus-wiki comparison.
- Current BCData (Forgejo, Codeberg) was blocked. Only the stale GitHub copy was read.
- Attack animation length is not in BCData's GitHub copy. Without it, attack interval and DPS cannot be computed from data for any form.
- Two disagreements need a third source: enemy magnification rounding, and Witch/Eva Killer defense.
- GitHub repository search was unavailable, so the name check is partial.
- Every `cross-checked*` item rests on BCU and battlecatsinfo agreeing. If battlecatsinfo copied BCU, those items are really `single-source`.

## Proposed scope changes

1. Add battlecatsinfo to the spec as a named S2 source. Use its numeric `attack_frequency` values as a small `reference` tier sample at a pinned commit (D7). Never copy its description text.
2. Make bc-dataset publish a per-form attack animation length (frames). Until it does, `bc-calc dps` and `burst` timing take a caller-supplied attack interval or raise UnsupportedMechanic (D6).
3. Enemy magnification: compute only cases where both readings give the same answer (the product is a whole number, no crown, no alien treasure). Raise UnsupportedMechanic otherwise, until Q4 and Q5 are settled (D5).
4. v1 abilities: Strong Against, Massive Damage, Insane Damage, Resistant, Insanely Tough, and Critical hit (expected value labeled `modeled`). Leave out Witch, Eva, Baron, Behemoth, Sage and Villain killers, Metal (except the critical rule), and base attack.
5. Talents move to v1.1 (D9).
6. The DPS chain must label its 30 frames-per-second constant as `cross-checked*` with both indirect citations.

## Licence and terms findings

| Upstream | Licence evidence (date checked) | Use in bc-calc |
|---|---|---|
| BCU_java_util_common, BCU-java-PC, BCU-assets | No licence file found (2026-10-19). Unverified. | Read for understanding only. No code copied. List in NOTICE as "unverified". |
| BCData (GitHub copy, fieryhenry) | No licence file found (2026-10-19). Unverified. The game data is PONOS's. | Input format reference only. Nothing committed. |
| battlecatsinfo/battlecatsinfo.github.io | MIT, "Copyright (c) 2026 battlecatsinfo" (2026-10-21). Game data inside is PONOS's. | S2 reading and a small numeric reference sample with attribution. No description text. |
| Miraheze wiki | Not checked (blocked). | Link only. Licence and page revisions to be recorded in a rerun. |
| thanksfeanor guides | Not checked (blocked). | Leads only. Not cited as a source. |

Nothing found suggests the planned use is forbidden. BCU's and BCData's licences remain unknown, which is why the code-copying ban applies.

## Name collision result

No collision found, but the check is partial: GitHub repository search (API and web) was not available here.

Checks run on 2026-10-21:
- `git ls-remote` found no public repos at ASM-21/bc-calc, bc-math or bc-mechanics.
- A web search found no Battle Cats project named bc-calc.

Overlapping tools:
- battlecatsinfo: maintained, MIT, overlaps on stats and DPS. It is a Chinese-language website with no explanations, sources, status labels or test corpus.
- BCU: maintained, no licence. It is a simulator.
- Neither offers an explained, sourced Python library, so bc-calc still seems worth building in its narrowed form.
- Recommendation: contact the battlecatsinfo maintainers before launch, both as a courtesy and to settle Q2.

## Decisions I need from Andrew

1. Rerun the wiki reads (Miraheze Level-up, Treasure, Special Abilities, Cat Stats Tool) with open network, then settle the verdict. **Default:** yes, a targeted rerun of RECON section 1 only.
2. Accept battlecatsinfo as an independent S2 source, so that BCU plus battlecatsinfo agreement counts as `cross-checked`. **Default:** accept, keeping the asterisk note until Q2 is answered.
3. Ask bc-dataset to publish per-form attack animation length (frames) so bc-calc can compute attack intervals. **Default:** yes; until then, DPS needs a caller-supplied interval.
4. Enemy magnification conflict. **Default:** support only the cases where both readings agree, and raise UnsupportedMechanic for the rest.
5. Keep building bc-calc despite battlecatsinfo's overlap. **Default:** yes, as a narrowed library: explained, sourced formulas plus a golden corpus. Coordinate with battlecatsinfo before launch.
6. Name. **Default:** keep `bc-calc`, after a by-hand GitHub search for "bc-calc", "bc-math" and "bc-mechanics" before creating the repo.
7. Talents. **Default:** v1.1.

## Recheck once bc-dataset outputs are in docs/inputs/bc-dataset/

1. Field and ID names (`unit_id`, `form`, `enemy_id`) against BCU's column readings in RECON section 2.1; log differences in DECISIONS.md.
2. Every unitlevel row's first growth value (Q8).
3. Whether a per-form attack animation length or backswing column exists (Q3).
4. Max level and max plus-level columns (fact 2).
5. Enemy fields for magnification, star and alien flags (Q4, Q5).
6. Game version per region from LATEST.json (Q14) and how stale it is.
7. Talent tables, if Andrew pulls talents into v1 (Q13).
8. The licence and provenance bc-dataset records for its own upstream.
9. Rebuild the illustration in RECON section 3 from real bc-dataset output in place of BCData.

## Stage 2 estimate

| Milestone | Content | Sessions |
|---|---|---|
| M1 contracts | Schemas for Result, steps and inputs; golden loader and schema; tier labels; claims; empty valid outputs; CI | 1 |
| M2 core | Level and treasure stats, trait multipliers, the five abilities plus critical, attack timing from a supplied or dataset interval, burst and DPS, a rounding module with one test per rule, UnsupportedMechanic paths | 1 to 2 |
| M3 delivery | bc-dataset loader (needs its schema), plain-dict constructors, CLI commands with `--json` and `--explain`, test vectors export | 1 |
| M4 docs | Formula pages, FORMULAS.md, LIMITATIONS.md, CANDIDATES.md (30 cases), CROSSCHECK_BCU.md, ACCURACY.md, 5-record self-check | 1 |

Expected: 4 to 5 sessions. M3 cannot finish until bc-dataset has a published schema, and DPS on real units waits on decision 3.

## Top-up after bc-dataset inputs (2026-10-23)

bc-dataset's outputs (snapshot of 17e5326, not yet audited) are in docs/inputs/bc-dataset/. Every item in the recheck list above was rechecked; details in docs/RECON.md section 8, differences in docs/DECISIONS.md (I1 to I14).

The verdict still holds: GO WITH CHANGES. No stop condition is triggered.

- Real data is available for all four regions (en 14.7.0, jp 15.0.0, kr 14.7.0, tw 14.7.0), about a year behind the live game.
- Every unit's first growth value is 20, so the level multiplier readings agree for every current unit (Q8).
- No form has two trait abilities from one group (Q18).
- The reference tier's inputs match bc-dataset's rows (Q20 answered).
- Still missing: attack animation length (Q3). New unknowns: per-hit ability flags (Q21), enemy star (Q22) and enemy abilities (Q23). bc-calc raises for these until the caller states them (D31).
- bc-calc adopts bc-dataset's trait and ability names (D28).
- New for Andrew: bc-dataset cites the nyanko crate, which says part of it rests on "the decompilation" (Q24). bc-calc uses it as a lead only (D29).

## Wiki pass (2026-10-23)

The postponed wiki reads (decision 1) were done by the suite orchestrator through Andrew's browser and handed to this session (docs/RECON.md section 9). The Level-up, Treasure and Special Abilities pages agree with BCU on level scaling, treasures, the trait factors at no fruit and full fruit, critical and Metal, and their 21 worked examples match bc-calc. On Witch and EVA Angel Killer defense the wiki agrees with battlecatsinfo, not BCU. Nothing on enemy magnification rounding or the frame rate. The NO-GO condition that names the wiki is now tested and not triggered for level scaling and damage; attack timing still rests on BCU plus battlecatsinfo. Verdict unchanged: GO WITH CHANGES.
