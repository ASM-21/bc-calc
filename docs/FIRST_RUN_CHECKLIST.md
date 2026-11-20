# First run checklist

What a human checks after the first real run in GitHub Actions (CLAUDE.md A10). The first part comes from the template and applies to every repo; the second is bc-calc's own.

## From the template

1. CI: open the Actions tab after the first push and confirm the `ci` workflow ran `make verify` and passed. Assumed, not verified from this sandbox: that the ubuntu-latest runner image provides `make` and `node`. If `make` is missing the job fails at once; if `node` is missing, `make test` skips JavaScript tests with a note, or fails if the repo has JavaScript tests.
2. Action pins: the three action SHAs in docs/MAINTAINING.md were checked with `git ls-remote` on 2026-10-19. Confirm each step in the first run log shows the same commit. No line is marked `# SHA UNVERIFIED`.
3. Keepalive: run the `keepalive` workflow once by hand (Actions tab, "Run workflow", default branch). On an active repo it should print "keepalive: not needed" and make no commit.
4. Keepalive assumption, unverified: the GitHub docs read on 2026-10-19 say scheduled workflows are disabled after 60 days without "repository activity", but do not say whether a push made with the workflow's GITHUB_TOKEN counts. Once the repo has been quiet for about 50 days, check in the Actions tab that a keepalive commit appeared and that scheduled workflows are still enabled. If they were disabled, re-enable them by hand and record it in docs/DECISIONS.md.
5. Keepalive push permission: the first time the keepalive commits, confirm the push succeeded. If branch protection blocks the bot, allow it or switch the job to open a pull request instead.
6. Issue forms: confirm "Report a wrong value" appears under New issue and blank issues are offered only to maintainers. Create the label `wrong-value` in the repo, since an issue form does not create missing labels.
7. Failure issues: the first time a pipeline gate fails, confirm exactly one issue was opened for its failure key, and that a second failure updated that issue instead of opening another.
8. Social preview: upload `.github/social-preview.png` in the repo settings and check it in a link preview.

## This repo

bc-calc has no scheduled pipeline and fetches nothing in CI: its only workflow input is the committed sample in `fixtures/bc-dataset-sample-en/`. A failed run changes nothing.

9. CI on the first push: `make verify` and `make ship-check` both pass. The test run reports a few skipped tests: the ones marked `dev_zip` need a bc-dataset release zip and are skipped in CI by design, plus the template's two tests that only run in bc-template.
10. Install from the tag: after the v0.1.0 tag is pushed, run `pip install git+https://github.com/ASM-21/bc-calc@v0.1.0` in a fresh virtual environment, then `bc-calc --help` and `bc-calc formulas`. Both should print without errors. This checks that `src/bc_calc/formulas.json` is packaged.
11. With a real bc-dataset release (once published): run `BC_DATASET_RELEASE_ZIP=<zip> make test`; the `dev_zip` test must pass (every table matches its `_versions` hash, every form and enemy loads). Then rerun `python tools/readings_scan.py <zip>` for each region, `python tools/wiki_cycle_cases.py --dataset <en zip> --write` and `make claims`, and compare the counts in docs/ACCURACY.md with the ones from the dev-only build (docs/RECON.md section 13). A large change means bc-dataset's tables changed; read its CHANGELOG before committing.
12. If the dataset's table schema moved past 1.x, bc-calc stops with exit code 3 and says so. Do not edit the loader to accept it without reading bc-dataset's DATA_DICTIONARY and logging the differences in docs/DECISIONS.md.
