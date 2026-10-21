# Decisions

Conservative defaults chosen without asking (CLAUDE.md section 0). Andrew can overturn any of them.

| # | Date | Stage | Decision | Why | Reversible by |
|---|---|---|---|---|---|
| D1 | 2026-10-19 | 1 | Read BCU (no licence file found) for understanding only. Copy no code. Cite file and line at commit 8920447e. | CLAUDE.md section 3: unverified licence means no copying. | Only if BCU adds a licence. |
| D2 | 2026-10-19 | 1 | Use the GitHub copy of BCData (commit ce139aa, data up to en 14.7.0 and jp 15.0.0) to confirm that real stat files exist and parse. Do not commit any of it. | codeberg.org and git.battlecatsmodding.org are blocked here. A10 allows a mirror if staleness is noted. CLAUDE.md section 3 forbids committing raw game files. | When bc-dataset output exists, it replaces BCData as bc-calc's input. |
| D3 | 2026-10-21 | 1 | Treat battlecatsinfo (MIT, commit 4baf8c1) as an S2 independent implementation, and count BCU plus battlecatsinfo agreement as `cross-checked`, with a note that independence is not proven. | It is a separate codebase that never mentions BCU. It is the only second source reachable here. | Andrew (see STAGE1_REPORT decision 2). If he rejects it, those items drop to `single-source`. |
| D4 | 2026-10-21 | 1 | Verdict INCONCLUSIVE rather than GO WITH CHANGES. | The spec's deciding stop condition names the wiki or a data file as the second source. The wiki was blocked, so that condition could not be tested as written. | A short rerun of the wiki reads, or Andrew accepting D3. |
| D5 | 2026-10-21 | 1 | Proposed default for Stage 2: where sources conflict (enemy magnification rounding, Witch and Eva Killer), compute only cases where both readings give the same answer, and raise UnsupportedMechanic otherwise. | A3: conflicting items are `unverified` and ship disabled. | Golden cases or the wiki settle Q4 to Q6. |
| D6 | 2026-10-21 | 1 | Proposed default for Stage 2: attack interval needs per-form attack animation length from bc-dataset. Until that exists, DPS accepts a caller-supplied attack interval in frames, labeled `basis: source` with the caller as source, and otherwise raises UnsupportedMechanic. Do not vendor battlecatsinfo's catstat.tsv as an input. | Suite contract: bc-calc reads bc-dataset output. catstat.tsv also holds in-game description text, which must not be copied. | Andrew. |
| D7 | 2026-10-21 | 1 | battlecatsinfo's `attack_frequency` values may be used as a `reference` tier (tests/reference/) at a pinned commit, with only the numeric columns kept and only for a small sample. | Spec section 8 wants an independent implementation's outputs. MIT licence covers their repo. Small derived samples are allowed. | Andrew. |
| D8 | 2026-10-21 | 1 | Keep the name bc-calc for now. | No collision found in the partial checks. Full GitHub search was not possible. | A by-hand GitHub search by Andrew before creating the repo. |
| D9 | 2026-10-21 | 1 | Talents stay out of v1 (v1.1). | PCoin was not read in this stage, so it has no source yet. Spec item 7 allows this. | Andrew. |

## Differences between sibling inputs and the spec

None recorded. docs/inputs/bc-dataset/ is empty because bc-dataset has not run yet (Andrew's choice). The items to recheck when it arrives are listed in docs/STAGE1_REPORT.md.

## Inherited from bc-template

Made while building the template, 2026-10-19 to 2026-10-21.

1. Lockfile tool: uv (0.11.32 was installed), not pip-tools. uv.lock pins every package with hashes and `uv run --frozen` uses it as is. CI installs the same uv version.
2. Resolution cut-off: `exclude-newer = "2026-10-05T00:00:00Z"` in pyproject.toml, about two weeks before the lock was made, so no package released in the last two weeks is used. This picked Pillow 12.3.0, not 13.0.0 (released 2026-10-16).
3. Template packages live in dependency groups (`tools`, `dev`), not in `[project] dependencies`, so a tool installed with pip from a git tag does not pull in Pillow or pytest.
4. Font: Pillow's embedded Aileron Regular through `ImageFont.load_default(size=...)` instead of a vendored font file. Licence CC0 1.0, recorded in NOTICE as single-source. It covers printable ASCII only, so the preview tool refuses other characters.
5. The social preview check compares decoded pixels, not PNG bytes, because PNG compression can differ between builds of zlib while the pixels do not.
6. The committed social preview sits at `.github/social-preview.png`, the one image path ship-check allows.
7. `make claims` writes claim markers and then lints numbers; `make verify` runs the claims check only. Markers inside code spans and code blocks are documentation, not markers. docs/inputs/ is not scanned by the claims or examples tools, because it holds copies of other repos' docs.
8. `--lint-numbers` also skips console example blocks (their output is checked by `make examples`) and docs/DATA_DICTIONARY.md (generated from schemas). Dates such as 2026-10-19 are reported, since a date is a claim too.
9. caveats.txt sits at the repo root. A caveat marker found in the docs but not listed there is a warning, not a failure.
10. Console examples: `exit=N` applies to the last command of a block; earlier commands must exit 0. stdout and stderr are compared together. The runner also enforces the "do not modify tracked files" rule by comparing `git diff` before and after.
11. Schema validation requires every schema to declare Draft 2020-12 and a `schema_version` property, and YAML timestamps are read as strings so YAML and JSON behave the same. A MAP.yml pattern that matches no files is a warning, so empty-but-valid outputs do not fail.
12. The data dictionary also requires a top-level `title` and `description` on each schema, and walks nested objects, array items, `$defs`, `anyOf` and `oneOf`.
13. stable_json writes two-space indented JSON with `", "` and `": "` separators (compact separators for JSONL), floats in Python's shortest round-trip form, -0.0 as 0.0, and refuses NaN and Infinity.
14. polite_http retries only network errors and HTTP 5xx; any other 4xx fails at once without retry, and 403 and 429 raise StopFetching. The duplicate-URL guard counts a URL as fetched even when the fetch fails, so a caller cannot loop on it.
15. gh_issue uses the REST API through urllib, not the `gh` CLI, so it needs nothing but Python and GITHUB_TOKEN. It lists issues with `state=all` and ignores labels when searching, so removing a label never causes a duplicate. A closed issue with the same key is reopened rather than duplicated. It sends `Accept: application/vnd.github+json` and no API version header, so the API default version applies.
16. gh_issue tests use hand-written issue lists (`SYNTHETIC_issues.json`) in the shape of the REST API response, not recorded responses: the GitHub REST API answered HTTP 403 from this sandbox for repositories not attached to the session.
17. site_offline_check flags every absolute URL string in JavaScript, not only those passed to fetch and similar calls, because a string can reach `img.src` or similar. Namespace URIs go in the allow-list. `<link>` tags whose rel is only canonical, alternate, author, license or me are not loads and are allowed.
18. Keepalive measures the committer date of the newest commit, commits only when it is strictly more than 45 days old, and the workflow pushes. It commits as `github-actions[bot]` with the address shown in the actions/checkout README at the pinned commit.
19. ship-check allows two commit author addresses: Andrew's noreply address from CLAUDE.md and the GitHub Actions bot address, because the keepalive and "commit only when output changed" pipelines commit as the bot. This is wider than "only the noreply address in CLAUDE.md"; tools/ship_check.toml is the one place to narrow it.
20. ship-check limits: data files up to 256 KB outside folders named fixtures, samples or data (any depth). Its files are tracked files plus untracked files that are not ignored. It fails outside a git checkout, since commit authors cannot be checked there. It also checks that CITATION.cff matches project.json, so a renamed repo cannot keep the template's citation.
21. Demo files outside `template_demo/` (one schema, one claim producer, one doc page) all carry template_demo in their names, so ship-check catches any that M1 forgets.
22. Every listed doc in docs/ starts as a skeleton, including TAKEDOWN.md, which already holds real text and only needs review. Exceptions: docs/DATA_DICTIONARY.md is generated and has no marker, and docs/PROGRESS.md has the marker on its second line because CLAUDE.md section 0 requires its first line to be `Status: ...`.
23. CI does not use actions/setup-node. `make test` runs `node --test` when node is on PATH, skips it with a note when node is missing and no JavaScript tests exist, and fails when JavaScript tests exist without node.
24. The keepalive workflow pushes to `GITHUB_REF`, which for a scheduled run is the default branch per the GitHub docs. The schedule event has no webhook payload, so `github.event.repository` is not used.
25. The issue form's region dropdown lists only the suite's region codes (en, jp, kr, tw) and "not sure", without naming countries, so it states no game fact.
26. The two tests that run ship-check on a copy of the real template (fails untouched, passes once finished) run only while TEMPLATE_README.md exists, that is, only in bc-template. In a tool repo they skip, so placeholder or skeleton rules do not fail `make verify` in the middle of Stage 2; the repo meets ship-check for real at M4. The start-a-repo commands in TEMPLATE_README.md were tested end to end on 2026-10-21 in a scratch folder: `make verify` passed in the new repo, with these two tests skipped.
