"""tools/readings_scan.py: the zip name and SHA-256 recorded in each summary (scan schema 1.1.0).

Added by the delta audit (docs/AUDIT.md): the fields came in after the Stage 3 audit
without a test. Runs on the real 20-row sample, so it is quick.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile

from bc_calc.dataset import Dataset
from tests.corpus import ROOT, validator

SAMPLE = ROOT / "fixtures" / "bc-dataset-sample-en"
VERSION = Dataset.open(SAMPLE).game_version


def _tool():
    path = ROOT / "tools" / "readings_scan.py"
    spec = importlib.util.spec_from_file_location("readings_scan", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_scan_of_a_folder_records_no_zip_hash(tmp_path):
    assert _tool().main([str(SAMPLE), "--out-dir", str(tmp_path)]) == 0
    summary = json.loads((tmp_path / f"readings-en-{VERSION}.json").read_text(encoding="utf-8"))
    assert summary["release_zip"] == SAMPLE.name
    assert summary["release_zip_sha256"] is None
    assert validator("readings_scan.schema.json").is_valid(summary)


def test_scan_of_a_zip_records_its_sha256(tmp_path):
    zpath = tmp_path / f"bc-dataset-en-{VERSION}.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        for p in sorted(SAMPLE.glob("*.csv")):
            zf.write(p, f"csv/{p.name}")
    out = tmp_path / "out"
    assert _tool().main([str(zpath), "--out-dir", str(out)]) == 0
    summary = json.loads((out / f"readings-en-{VERSION}.json").read_text(encoding="utf-8"))
    assert summary["release_zip"] == zpath.name
    assert summary["release_zip_sha256"] == hashlib.sha256(zpath.read_bytes()).hexdigest()
    assert validator("readings_scan.schema.json").is_valid(summary)
