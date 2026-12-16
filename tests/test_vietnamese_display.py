"""Localization must preserve the validated model response and technical identifiers."""
from copy import deepcopy
import json
from pathlib import Path

import pytest
from ai_core.decision import assemble
from gui.vietnamese import SCENARIOS, TOPICS, knowledge_parts, label, localized_scenario, observation
from processing.scoped_assessment import CASES
from tests.test_scoped_assessment import EXPECT, decision, fixture


def test_translation_coverage():
    index = Path(__file__).resolve().parents[1] / "knowledge_base/index.json"
    assert set(TOPICS) == {i["id"] for i in json.loads(index.read_text())["knowledge"]}
    assert set(SCENARIOS) == set(CASES)
    assert label("NOT_ASSESSED") != label("INSUFFICIENT_EVIDENCE")
    assert label("HIGH") == "Cao" and label("Medium") == "Trung bình"
    assert label("UNKNOWN") != label(False)
    assert observation("capable=false, required=unknown") == "Hỗ trợ PMF · không     Bắt buộc dùng PMF · chưa rõ"


@pytest.mark.parametrize("case", EXPECT)
def test_localized_scenario_keeps_original_report(case):
    payload = fixture(case)
    _, key, _ = EXPECT[case]
    report = assemble(**payload, decision=decision(payload, key), model="synthetic-test")
    before = deepcopy(report)
    assert len(localized_scenario(report)) == 4
    assert all(label(v) != v for v in report["recommendations"] + report["limitations"] + report["unknown_information"])
    assert all(label(report[k]) != report[k] for k in ("overall_risk", "configuration", "coverage"))
    assert "assessment.risk_uncertainty" in str(knowledge_parts(payload["knowledge"]))
    assert report == before
