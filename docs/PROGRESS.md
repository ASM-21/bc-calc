Status: STAGE 1 COMPLETE

# Progress

- Stage: 1 (recon). Finished 2026-10-21. No product code written.
- Verdict: INCONCLUSIVE, leaning GO WITH CHANGES. See docs/STAGE1_REPORT.md.

## Done

- docs/RECON.md: reachability log with dates, BCU formulas with file and line at commit 8920447e, BCData GitHub copy check (ce139aa), battlecatsinfo cross-check (4baf8c1, MIT), overlap and name checks, disagreements.
- docs/OPEN_QUESTIONS.md: Q1 to Q16.
- docs/DECISIONS.md: D1 to D9.
- docs/STAGE1_REPORT.md: verdict, evidence table, decisions needed, Stage 2 estimate, items to recheck once bc-dataset output arrives.

## Next

1. Andrew answers the seven decisions in docs/STAGE1_REPORT.md.
2. Optional: rerun the wiki reads with open network (RECON section 1) and update the evidence table.
3. Copy bc-dataset outputs into docs/inputs/bc-dataset/ and run the recheck list in STAGE1_REPORT.md.
4. The orchestrator merges bc-template files.
5. Then Stage 2, starting at M1.

## Blockers

- battlecats.miraheze.org, codeberg.org and git.battlecatsmodding.org were blocked in this sandbox.
- No per-form attack animation length source until bc-dataset publishes one.
- bc-dataset outputs do not exist yet.

## Resume prompt

"Read CLAUDE.md, docs/SPEC.md, docs/PROGRESS.md, docs/STAGE1_REPORT.md and docs/DECISIONS.md. Andrew's decisions on STAGE1_REPORT items 1 to 7 are: <answers>. If network allows, first rerun the Miraheze reads in docs/RECON.md section 1 and update the evidence table. Then start Stage 2 at M1."

Scratch material (not in the repo) is in /tmp/claude-0/-home-claude/e7e83877-3946-59f1-9c91-887c0f764ad9/scratchpad/recon-bc-calc/. The interval check script is scripts/check_itv.py there. It may be gone after a restart; RECON.md records everything needed.
