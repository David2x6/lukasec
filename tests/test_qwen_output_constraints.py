"""Offline regressions for the local 1.1 output format and device indicator."""
from types import SimpleNamespace

import pytest
from jsonschema import Draft202012Validator, ValidationError

from ai_core.input import schema
from ai_core.providers.local_qwen import LocalQwenAnalyzer
from ai_core.providers.structured_output import advertisement_schema, validation_detail


def example():
    payload = {"evidence": {"assessment_id": "fixture-1", "advertised_security": [
        {"evidence_id": "advertisement-1", "features": {
            "pmf_capable": {"status": "known", "value": False},
            "pmf_required": {"status": "unknown", "value": None},
        }}]}, "knowledge": [{"knowledge_id": "wifi.pmf"}]}
    finding = dict(id="example", category="pmf", severity="LOW", observation="Observed bit.",
                   reasoning="Limited scope.", recommendation="Check configuration.",
                   evidence_refs=["advertisement-1"], knowledge_refs=["wifi.pmf"],
                   claim={"field": "pmf_capable", "value": False})
    result = dict(schema_version="1.1.0", assessment_id="fixture-1", analysis_status="completed",
                  model="Qwen3-1.7B-LoRA", overall_risk="LOW", evidence_state="PARTIAL",
                  summary="Test", findings=[finding], positive_findings=[], unknown_information=[],
                  limitations=[], rule_disagreements=[])
    return payload, result


def test_category_error_points_to_finding():
    payload, result = example()
    validator = Draft202012Validator(advertisement_schema(payload))
    validator.validate(result)
    result["findings"][0]["category"] = "wifi.pmf"
    assert not validator.is_valid(result)
    with pytest.raises(ValidationError) as caught:
        Draft202012Validator(schema("ai_output.schema.json")).validate(result)
    detail = validation_detail(caught.value, result)
    assert "findings.0.category" in detail and "additionalProperties" not in detail


@pytest.mark.parametrize("field,value", [
    ("knowledge_refs", ["missing"]), ("evidence_refs", ["missing"]),
    ("claim", {"field": "pmf_capable", "value": True}),
    ("claim", {"field": "pmf_required", "value": False}),
    ("category", "wps"), ("severity", "INSUFFICIENT_EVIDENCE"),
])
def test_block_invalid_local_finding(field, value):
    payload, result = example()
    result["findings"][0][field] = value
    assert not Draft202012Validator(advertisement_schema(payload)).is_valid(result)


def test_use_actual_device_after_load(tmp_path, monkeypatch):
    monkeypatch.setenv("SECURE_WAVE_RUNTIME", "cuda")
    provider = LocalQwenAnalyzer(tmp_path, tmp_path)
    assert provider.device_label == "GPU"
    provider._model = SimpleNamespace(device=SimpleNamespace(type="cpu"))
    assert provider.device_label == "CPU"
