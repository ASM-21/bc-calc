# Shared targets for every Battle Cats suite repo (from bc-template).
# What each target does and why: docs/MAINTAINING.md.
#
# Python runs through uv and the pinned uv.lock. To use another interpreter
# with the same packages installed, run for example: make verify PY=python3

PY ?= uv run --frozen python

.PHONY: help verify lint test schemas schemas-gen schemas-gen-check sample sample-check wiki-cases-check regression regression-check vectors vectors-check formula-docs formula-docs-check dictionary dictionary-check claims claims-check \
	examples site-check social-preview social-check ship-check

help:
	@echo "make verify          lint, tests, schemas, data dictionary, claims, examples, site, preview"
	@echo "make lint            ruff"
	@echo "make test            pytest, then node --test"
	@echo "make claims          rewrite claim markers from outputs, then list loose numbers"
	@echo "make examples        run every console example in README.md and docs/"
	@echo "make schemas-gen     regenerate schemas/*.schema.json from tools/gen_schemas.py"
	@echo "make sample          copy bc-dataset's en sample from docs/inputs/ into fixtures/"
	@echo "make regression      re-record tests/regression/ (drift detection only)"
	@echo "make vectors         re-export tests/vectors/vectors.json"
	@echo "make formula-docs    regenerate the formula pages"
	@echo "make dictionary      regenerate docs/DATA_DICTIONARY.md"
	@echo "make social-preview  regenerate .github/social-preview.png"
	@echo "make ship-check      final gate before shipping (fails on the untouched template)"

verify: lint test schemas schemas-gen-check sample-check wiki-cases-check regression-check vectors-check formula-docs-check dictionary-check claims-check examples site-check social-check
	@echo "verify: all checks passed"

lint:
	$(PY) -m ruff check .

test:
	$(PY) -m pytest
	@if command -v node >/dev/null 2>&1; then \
		node --test; \
	elif git ls-files -co --exclude-standard 2>/dev/null | grep -Eq '(\.test\.[cm]?js$$|(^|/)test/.*\.[cm]?js$$)'; then \
		echo "error: JavaScript tests exist but node is not installed" >&2; exit 1; \
	else \
		echo "note: node not found and no JavaScript tests; skipped node --test"; \
	fi

schemas:
	$(PY) tools/validate_schemas.py

# bc-calc: the schemas are generated from tools/gen_schemas.py.
schemas-gen:
	$(PY) tools/gen_schemas.py

schemas-gen-check:
	$(PY) tools/gen_schemas.py --check

# bc-calc: the vendored bc-dataset sample is a copy of docs/inputs/bc-dataset/samples/en/.
sample:
	$(PY) tools/vendor_sample.py --write

sample-check:
	$(PY) tools/vendor_sample.py

# bc-calc: the 13 attack-cycle wiki cases still match the page values (rebuild them with
# python tools/wiki_cycle_cases.py --dataset ZIP --write).
wiki-cases-check:
	$(PY) tools/wiki_cycle_cases.py

# bc-calc: regression tier (bc-calc's own earlier outputs; proves nothing about the game).
regression:
	$(PY) tools/regression.py --write

regression-check:
	$(PY) tools/regression.py

# bc-calc: language-neutral test vectors for ports (docs/PORTING.md).
vectors:
	$(PY) tools/export_vectors.py --write

vectors-check:
	$(PY) tools/export_vectors.py

# bc-calc: docs/FORMULAS.md, docs/formulas/*.md and the table in docs/ACCURACY.md.
formula-docs:
	$(PY) tools/formula_docs.py --write

formula-docs-check:
	$(PY) tools/formula_docs.py

dictionary:
	$(PY) tools/data_dictionary.py

dictionary-check:
	$(PY) tools/data_dictionary.py --check

claims:
	$(PY) tools/claims.py --write
	$(PY) tools/claims.py --lint-numbers

claims-check:
	$(PY) tools/claims.py

examples:
	$(PY) tools/examples.py

site-check:
	$(PY) tools/site_offline_check.py

social-preview:
	$(PY) tools/social_preview.py

social-check:
	$(PY) tools/social_preview.py --check

ship-check:
	$(PY) tools/ship_check.py
