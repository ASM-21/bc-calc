# Human verification

Checks only a person can do, ordered by how much each one improves bc-calc (CLAUDE.md A8). Each step should take under five minutes for a player who has never seen this repo. Never send transfer codes, confirmation codes or account details for any of them.

## How to record a result

- A value seen in the game becomes a golden case: send it with the "Submit a golden case" issue form, or follow docs/CONTRIBUTING_GOLDEN.md. A maintainer turns it into `tests/golden/G0001.yml` (and up) with `tools/new_golden.py`.
- A wiki read becomes an S3 source in `src/bc_calc/formulas.json`: the page's permanent revision link (the "Permanent link" in the page's tools menu, a URL with `oldid=`), the section, and a short quote. Then run `make formula-docs` and `make claims`.
- Anything else goes in an issue, and the answer is recorded in docs/OPEN_QUESTIONS.md.

## Steps

1. **Settle the rounding at a .5 boundary (Q9).** Open tests/golden/CANDIDATES.md and pick any row marked "rounding boundary" (C01 to C06) for a cat you own at that level. With your treasure bonuses at 300%, read the stat named in the row from the cat's stats in the game, take a screenshot, and submit it as a golden case with your game version and region. One such value tells which reading the game uses; about 1% of all stat calculations depend on it (docs/ACCURACY.md).
2. **First in-game confirmation of health and attack.** Pick any other row of CANDIDATES.md (C07 onward) for a cat you own. Read the value, screenshot, submit. Any one case makes the level, treasure and rounding formulas verified-in-game for that point. If you do not own the listed level, use your own level and say so.
3. **Treasure bonus not at maximum.** If your health or attack treasure bonus is below 300%, submit any one cat's health with your actual bonus written down. That checks the treasure factor away from its maximum.
4. **Plus levels on the wiki.** Open the wiki's Level-up page (https://battlecats.miraheze.org/wiki/Level-up). Find whether it says plus levels scale stats the same way as base levels. If it does, copy the "Permanent link" and the sentence into an issue. That would add the wiki as a source for the `level_total` formula.
5. **Frame rate (Q10).** Search the wiki for a page that states how many frames the game runs per second (for example a page about attack timing or frames). If one says it, send its permanent link and the sentence. bc-calc uses 30, from Battle Cats Ultimate's code (indirect; battlecatsinfo agrees but is not a second source, D43).
6. **Cross-check with Battle Cats Ultimate.** If you can run BCU, follow docs/CROSSCHECK_BCU.md for at least 10 units (mix rarities, forms and high levels). Send the filled CSV in an issue.
7. **Partial fruit treasures (Q17).** On the wiki's Treasure or Special Abilities pages, look for how Resistant or Insanely Tough scale when fruit treasures are only partly complete (for example at 50%). If a page says, send the permanent link and the sentence.
8. **Enemies you fight often.** For an enemy you use bc-calc against with `--plain-enemy`, open its wiki page and check that it has no barrier, shield, dodge, star or other ability. If it does, open an issue: bc-calc's answer for it would be wrong.
9. **battlecatsinfo (Q2): done.** Its main developer answered on 2026-11-05 (github.com/battlecatsinfo/battlecatsinfo.github.io/issues/50) that its early formulas were mostly taken from Battle Cats Ultimate. Recorded as D43; nothing left to do except, if they later say a particular formula was checked independently, record that with a source.
10. **Where did the wiki's formulas come from? (D40)** Open the history of the wiki's Level-up page (https://battlecats.miraheze.org/w/index.php?title=Level-up&action=history) and find the edit that added "round(Initial Stat x (n + 4) / 5)" and the treasure bonus text. Note its date, author and edit summary, and whether that edit or the talk page says it came from Battle Cats Ultimate's code. Do the same for the Critical and Metal sections of Special Abilities and the Legendary Cat Shield and Sword section of Treasure. Send the findings in an issue. If the text predates BCU's code or clearly does not come from it, the seven formulas that rest on BCU and the wiki can become plain `cross-checked`.
11. **After bc-dataset publishes a release.** Andrew: download the en release zip, run `python tools/readings_scan.py <zip>` for each region and `make claims`, and check that the unit names in tests/golden/CANDIDATES.md still match.
12. **The nyanko question (Q24).** Andrew: decide whether bc-dataset may keep citing the nyanko crate, given its note about "the decompilation". bc-calc does not use it.
