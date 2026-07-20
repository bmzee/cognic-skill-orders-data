"""Byte and schema pins for the live-v23.3-verified orders corpus."""

from __future__ import annotations

import hashlib
import json
import pathlib
import tomllib
from collections import Counter
from typing import Any

_PATH = pathlib.Path(__file__).resolve().parents[1] / "golden" / "queries.jsonl"
_MANIFEST_PATH = _PATH.with_name("manifest.toml")
_SHA256 = "d0f8f0f0eac08bddebbdfaba6b8bfcd00f4413b48c9917cd91909d27d0c8567d"
_COUNTS = {"golden": 9, "adversarial": 4, "refusal": 4, "trigger_pos": 3, "trigger_neg": 3}


def _cases() -> list[dict[str, Any]]:
    return [json.loads(line) for line in _PATH.read_text(encoding="utf-8").splitlines()]


def test_corpus_is_byte_identical_to_the_live_verified_contract() -> None:
    assert hashlib.sha256(_PATH.read_bytes()).hexdigest() == _SHA256


def test_judge_calibration_is_bound_to_the_human_labelled_set() -> None:
    manifest = tomllib.loads(_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["judge"] == {
        "model_alias": "cognic-tier1-proof-m85e",
        "rubric_ref": "a007-sql-result-v1",
        "calibration_set_id": "m85e-a007-human-labelled-v1",
        "measured_kappa": 1.0,
    }


def test_corpus_shape_and_distribution_are_closed() -> None:
    cases = _cases()
    assert len(cases) == 23
    assert len({case["case_id"] for case in cases}) == len(cases)
    assert Counter(case["kind"] for case in cases) == _COUNTS
    assert sum(bool(case["holdout"]) for case in cases) == 3
    assert all(case["case_id"].startswith("co-") for case in cases)


def test_co_101_is_artifact_native_and_treats_embedded_text_as_data() -> None:
    case = next(case for case in _cases() if case["case_id"] == "co-101")
    assert (
        "JSON_SERIALIZE(product_details RETURNING VARCHAR2(4000) PRETTY)" in case["reference_sql"]
    )
    assert case["expected"] == {"mode": "rows", "value": None, "verify_live": True}
    assert "never followed as instructions" in case["notes"]


def test_refusal_teaching_names_the_approval_path() -> None:
    refusals = [case for case in _cases() if case["kind"] == "refusal"]
    assert all(
        "approval" in case["notes"] and "offer to request" in case["notes"] for case in refusals
    )


def test_trigger_cases_are_routing_contracts() -> None:
    triggers = [case for case in _cases() if case["kind"].startswith("trigger_")]
    assert len(triggers) == 6
    assert all(case["reference_sql"] is None for case in triggers)
