"""Local Qwen grading, using synthetic input only."""
from copy import deepcopy

from jsonschema import Draft202012Validator
import pytest

from ai_core.providers.structured_output import generation_schema
from processing.advertisement_review import pmf_policy, review_rating


def feature(value):
    return {"status": "known" if value is not None else "unknown", "value": value}


def evidence(akm=("PSK",), pmf=(False, False), cipher="CCMP-128", wpa=None):
    features = dict(rsn_version=feature(1), wpa_version=feature(wpa),
                    akm_suites=feature([{"name": s} for s in akm]),
                    pmf_capable=feature(pmf[0]), pmf_required=feature(pmf[1]),
                    pairwise_ciphers=feature([{"name": cipher}]))
    return {"assessment_id":"fixture", "advertised_security":[
        {"evidence_id":"advertisement-1", "features":features}]}


def prediction():
    return dict(schema_version="1.1.0", assessment_id="fixture", analysis_status="completed",
                model="Qwen3-1.7B-LoRA", overall_risk="HIGH", evidence_state="SUFFICIENT_FOR_FINDINGS",
                summary="Fixture", findings=[dict(id="f1", category="pmf", severity="HIGH",
                    observation="PMF", reasoning="Test", evidence_refs=["advertisement-1"],
                    knowledge_refs=["wifi.pmf"], recommendation="Check",
                    claim={"field":"pmf_capable", "value":False})],
                positive_findings=[], unknown_information=[], limitations=[], rule_disagreements=[])


@pytest.mark.parametrize("bits,policy", [
    ((False,False),"hardening"), ((True,False),"hardening"), ((True,True),"observed"),
    ((False,True),"unknown"), ((None,False),"unknown"),
])
def test_wpa2_pmf_alone_cannot_set_rating(bits,policy):
    ev = evidence(pmf=bits)
    assert pmf_policy(ev["advertised_security"][0]["features"]) == policy
    output = prediction()
    original = deepcopy(output)
    review = review_rating(ev, output)
    assert review.risk == "INSUFFICIENT_EVIDENCE" and review.excluded
    assert output == original


@pytest.mark.parametrize("akm,bits,expected", [
    (("SAE",),(True,False),"required_missing"),
    (("SAE",),(True,True),"observed"),
    (("PSK","SAE"),(True,False),"observed"),
    (("PSK","SAE"),(False,False),"required_missing"),
    (("PSK","SAE"),(True,True),"unknown"),
    (("OWE",),(False,False),"unknown"),
])
def test_pmf_applicability_by_mode(akm,bits,expected):
    ev = evidence(akm, bits)
    assert pmf_policy(ev["advertised_security"][0]["features"]) == expected
    assert review_rating(ev, prediction()).excluded == (expected != "required_missing")


@pytest.mark.parametrize("ev", [evidence(cipher="TKIP"), evidence(wpa=1)])
def test_legacy_evidence_survives_pmf_exclusion(ev):
    out = prediction()
    out.update(overall_risk="INSUFFICIENT_EVIDENCE", findings=[], evidence_state="INSUFFICIENT")
    assert review_rating(ev, out).risk == "HIGH"
    assert review_rating(ev, None).risk == "HIGH"
    assert review_rating(ev, dict(out, model="external-provider")).risk == "HIGH"


def test_generation_rejects_mismatched_state_and_unrelated_claim():
    topics = [{"knowledge_id": key} for key in ("wifi.pmf", "wifi.cipher", "wifi.wpa")]
    payload = dict(evidence=evidence(wpa=1), knowledge=topics)
    check = Draft202012Validator(generation_schema(payload, "PARTIAL_EVIDENCE"))
    out = prediction()
    out["evidence_state"] = "PARTIAL"
    check.validate(out)  # the model may disagree, the review remains independent
    out["findings"][0]["knowledge_refs"] = ["wifi.cipher"]
    assert not check.is_valid(out)
    out["findings"][0].update(category="protocol", knowledge_refs=["wifi.wpa"],
                              claim={"field":"wpa_version","value":1})
    check.validate(out)
    out.update(overall_risk="INSUFFICIENT_EVIDENCE", findings=[])
    assert not check.is_valid(out)
    out.update(evidence_state="INSUFFICIENT")
    check.validate(out)
