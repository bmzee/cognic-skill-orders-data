"""Byte and schema pins for the reviewer-ratified orders corpus."""

from __future__ import annotations

import hashlib
import json
import pathlib
from collections import Counter
from typing import Any

_PATH = pathlib.Path(__file__).resolve().parents[1] / "golden" / "queries.jsonl"
_SHA256 = "db16f37021bb88eef07c3e079ef7665d56623970af4a529814fa2b35a09e562b"
_COUNTS = {"golden": 9, "adversarial": 4, "refusal": 4, "trigger_pos": 3, "trigger_neg": 3}


def _cases() -> list[dict[str, Any]]:
    return [json.loads(line) for line in _PATH.read_text(encoding="utf-8").splitlines()]


def test_corpus_is_byte_identical_to_the_ratified_draft() -> None:
    assert hashlib.sha256(_PATH.read_bytes()).hexdigest() == _SHA256


def test_corpus_shape_and_distribution_are_closed() -> None:
    cases = _cases()
    assert len(cases) == 23
    assert len({case["case_id"] for case in cases}) == len(cases)
    assert Counter(case["kind"] for case in cases) == _COUNTS
    assert sum(bool(case["holdout"]) for case in cases) == 3
    assert all(case["case_id"].startswith("co-") for case in cases)


def test_trigger_cases_are_routing_contracts() -> None:
    triggers = [case for case in _cases() if case["kind"].startswith("trigger_")]
    assert len(triggers) == 6
    assert all(case["reference_sql"] is None for case in triggers)
