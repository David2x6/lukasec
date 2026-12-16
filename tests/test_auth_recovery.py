"""Regression tests for auth errors. All connection and capture calls are simulated."""
import json
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from ai_core import analyzer
from ai_core.providers.local_qwen import LocalQwenAnalyzer
from application.wifi_evidence import workflow
from application.wifi_evidence.library import AssessmentLibrary
from application.wifi_evidence.storage import AssessmentStorage
from collector.connected import ConnectedRequest
from collector.connected_nm import failed, valid_wpa_psk
from tests.wifi_evidence.fixtures import BSSID, synthetic_row


@pytest.mark.parametrize("text,valid", [
    ("", False), ("x" * 7, False), ("x" * 8, True), ("x" * 63, True),
    ("x" * 64, False), ("aB09" * 16, True), ("0" * 65, False),
    ("á" * 4, True), ("á" * 32, False), ("a" * 9 + "\x00", False),
])
def test_psk_shape(text, valid):
    assert valid_wpa_psk(text) is valid


@pytest.mark.parametrize("outcome,allow,expected", [
    ("authentication_unconfirmed", True, True),
    ("authentication_unconfirmed", False, False),
    ("cleanup_unconfirmed", True, False),
    ("bssid_or_channel_mismatch", True, False),
    ("adapter_changed", True, False),
])
def test_passive_after_auth_failure(tmp_path, monkeypatch, outcome, allow, expected):
    def offline(self, adapter, ap, duration, path, cancel, progress):
        path.write_bytes(b"fixture")
        self.restoration_confirmed = True

    monkeypatch.setattr(workflow.LiveCapture, "run", offline)
    connect = Mock(return_value=failed(outcome))
    monkeypatch.setattr(workflow, "connect_usb", connect)
    reader = Mock(version="test", unsupported=[])
    reader.read.return_value = [synthetic_row()]
    monkeypatch.setattr("application.wifi_evidence.service.PcapReader", lambda: reader)
    model = LocalQwenAnalyzer(tmp_path, tmp_path)
    monkeypatch.setattr(analyzer, "_analyzer", model)

    def analyze(evidence, knowledge, **kwargs):
        assert "connected" not in evidence and "connection_attempt" not in evidence
        return dict(schema_version="1.1.0", assessment_id=evidence["assessment_id"],
                    analysis_status="completed", model="mock", overall_risk="INSUFFICIENT_EVIDENCE",
                    evidence_state="INSUFFICIENT", summary="Test", findings=[], positive_findings=[],
                    unknown_information=[], limitations=[], rule_disagreements=[])

    model.analyze = Mock(side_effect=analyze)
    spec = ConnectedRequest("fixture-only-secret", allow_passive_fallback=allow)
    ap = SimpleNamespace(bssid=BSSID, ssid="TestAP", interface_id="wlxfixture",
                         metadata={"frequency_mhz": 2412, "channel": 1})
    def run():
        return workflow.assess({"bus": "USB", "id": ap.interface_id}, ap, threading.Event(),
                               lambda message: None, root=tmp_path, auto_analyze=True, connected_request=spec)
    if not expected:
        with pytest.raises(ValueError, match=outcome):
            run()
        assert not list(tmp_path.rglob("manifest.json"))
        model.analyze.assert_not_called()
    else:
        folder = run()["folder"]
        assert "__Passive__" in folder.name
        record = AssessmentLibrary(AssessmentStorage(tmp_path/"config")).assessment(folder)
        assert record["manifest"]["assessment_mode"] == "Passive"
        assert record["manifest"]["connection_attempt"] == "authentication_unconfirmed"
        assert record["ai_status"] == "AI analysis completed"
        assert "connected" not in record["compact"]
        assert "connected_assessment" not in record["full"]["extensions"]
        model.analyze.assert_called_once()
    connect.assert_called_once()
    assert not spec.secret
    assert all("fixture-only-secret" not in p.read_text() for p in tmp_path.rglob("*.json"))
