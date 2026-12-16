"""Offline tests for automatic, local-only analysis after publication."""
import copy
import json
import threading
from unittest.mock import Mock

import pytest

from ai_core import analyzer
from ai_core.providers.local_qwen import LocalQwenAnalyzer, local_advertisement_payload
from application.wifi_evidence import workflow
from application.wifi_evidence.library import AssessmentLibrary
from application.wifi_evidence.storage import AssessmentStorage
from tests.test_assessment_storage import create_saved


@pytest.fixture
def local(tmp_path,monkeypatch):
    model=LocalQwenAnalyzer(tmp_path,tmp_path)
    monkeypatch.setattr(analyzer,"_analyzer",model)
    return model


def test_projection_never_sends_connection_data(tmp_path):
    data=create_saved(tmp_path/"test")
    evidence=data["compact"]
    evidence["assessment_context"].update(scope="management_metadata",capture_profile="advanced_passive")
    evidence["observations"]["connection_events"]=[{"private":"event-example"}]
    evidence["connected"]={"private":"connected-example"}
    before=copy.deepcopy(evidence)
    out=local_advertisement_payload(evidence,data["knowledge"])
    assert evidence==before
    assert out["evidence"]["scope"]=="advertised_wifi"
    assert out["evidence"]["advertised_security"]
    assert "event-example" not in json.dumps(out) and "connected-example" not in json.dumps(out)
    evidence["advertised_security"]=[]
    with pytest.raises(ValueError,match="Beacon"):
        local_advertisement_payload(evidence,data["knowledge"])


@pytest.mark.parametrize("mode",["ok","cancel","error","api"])
def test_local_only_after_save(mode,tmp_path,monkeypatch,local):
    folder=tmp_path/"test"
    data=create_saved(folder)
    data["folder"]=folder
    event=threading.Event()
    saved_input=(folder/"ai_input.json").read_bytes()
    local.analyze=Mock(return_value=dict(schema_version="1.1.0",assessment_id=data["compact"]["assessment_id"],
        analysis_status="completed",model="mock",overall_risk="INSUFFICIENT_EVIDENCE",evidence_state="INSUFFICIENT",
        summary="Offline fixture",findings=[],positive_findings=[],unknown_information=[],limitations=[],rule_disagreements=[]))
    if mode=="cancel":
        event.set()
    if mode=="error":
        local.analyze.side_effect=RuntimeError("test failure")
    if mode=="api":
        provider=Mock()
        monkeypatch.setattr(analyzer,"_analyzer",provider)
    result=workflow.analyze_local_result(data,event,lambda _:None)
    assert (folder/"ai_input.json").read_bytes()==saved_input
    assert (folder/"ai_output.json").exists()==(mode=="ok")
    if mode=="api":
        provider.analyze.assert_not_called()
    elif mode=="cancel":
        local.analyze.assert_not_called()
        assert result["ai_status"]=="AI cancelled"
    elif mode=="error":
        assert "test failure" in result["ai_status"]
    else:
        assert AssessmentLibrary(AssessmentStorage(tmp_path/"config")).assessment(folder)["ai_output"]
        assert result["ai_status"]=="AI analysis completed"
