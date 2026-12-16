"""Constrain local advertisement generation. The full validator still runs afterwards."""
from copy import deepcopy
import json

from ai_core.input import schema
from processing.technical_rules import FAMILIES, KNOWLEDGE, known, profiles


def advertisement_schema(payload):
    evidence = payload["evidence"]
    variants = evidence["advertised_security"]
    spec = deepcopy(schema("ai_output.schema.json")["oneOf"][0])
    # Resolve the 1.1 branch explicitly for the grammar compiler.
    spec.pop("allOf")
    fields = spec["properties"]
    fields["schema_version"] = {"const": "1.1.0"}
    fields["assessment_id"] = {"const": evidence["assessment_id"]}
    fields["model"] = {"const": "Qwen3-1.7B-LoRA"}
    fields["unknown_information"]["items"] = {"type": "string"}
    # The local projection does not include rule IDs.
    fields["rule_disagreements"] = {"const": []}
    order = list(fields)
    order.remove("evidence_state")
    order.insert(order.index("summary"), "evidence_state")
    spec["properties"] = {key: fields[key] for key in order}
    spec["required"] = order
    references = {
        "evidence_refs": [item["evidence_id"] for item in variants],
        "knowledge_refs": [item["knowledge_id"] for item in payload["knowledge"]],
    }
    claims = []
    for variant in variants:
        features = variant["features"]
        for key in features:
            value = known(features, key)
            if value is not None:
                claim = {"const": {"field": key, "value": value}}
                if claim not in claims:
                    claims.append(claim)
    for name in ("findings", "positive_findings"):
        if not claims:
            fields[name] = {"const": []}
            continue
        item = fields[name]["items"]
        props = item["properties"]
        item["required"] = list(props)
        categories = list(FAMILIES)
        if name == "findings":
            categories.remove("wps")
            props["severity"] = {"enum": ["LOW", "MEDIUM", "HIGH"]}
        props["category"] = {"enum": categories}
        for key, ids in references.items():
            props[key] = {"type": "array", "minItems": 1, "maxItems": len(ids),
                          "items": {"enum": ids}}
        props["claim"] = {"anyOf": claims}
    return spec


def generation_schema(payload, evidence_quality=None):
    """Pair abstention with INSUFFICIENT and bind each supported finding to a real field."""
    base = advertisement_schema(payload)
    abstain = deepcopy(base)
    fields = abstain["properties"]
    fields["overall_risk"] = {"const": "INSUFFICIENT_EVIDENCE"}
    fields["evidence_state"] = {"const": "INSUFFICIENT"}
    fields["findings"] = {"const": []}
    if evidence_quality == "NO_EVIDENCE":
        return abstain

    # Constrain attribution, not the choice of rating. Only match each claim to
    # fields and knowledge available for the same variant, including mixed modes.
    topics = {topic["knowledge_id"] for topic in payload["knowledge"]}
    choices = []
    if "items" not in base["properties"]["findings"]:
        return abstain
    for variant in payload["evidence"]["advertised_security"]:
        features = variant["features"]
        applicable = topics - (KNOWLEDGE["protocol"] - {"wifi.rsn", "wifi.protocol"} - set(profiles(features)))
        for category, keys in FAMILIES.items():
            if category == "wps":  # advertisement alone cannot establish PIN state
                continue
            claims = [{"const": {"field": key, "value": known(features, key)}}
                      for key in keys if known(features, key) is not None]
            refs = sorted(KNOWLEDGE[category] & applicable)
            if not claims or not refs:
                continue
            choice = deepcopy(base["properties"]["findings"]["items"])
            props = choice["properties"]
            props["category"] = {"const": category}
            props["knowledge_refs"] = {"type": "array", "minItems": 1, "maxItems": 1,
                                      "items": {"enum": refs}}
            props["evidence_refs"] = {"const": [variant["evidence_id"]]}
            props["claim"] = {"anyOf": claims}
            choices.append(choice)
    if not choices:
        return abstain
    fields = base["properties"]
    fields["overall_risk"] = {"enum": ["LOW", "MEDIUM", "HIGH"]}
    fields["evidence_state"] = ({"const": "PARTIAL"} if evidence_quality == "PARTIAL_EVIDENCE"
                                else {"enum": ["PARTIAL", "SUFFICIENT_FOR_FINDINGS"]})
    fields["findings"] = {"type": "array", "minItems": 1, "items": {"anyOf": choices}}
    return {"anyOf": [abstain, base]}


def output_processor(tokenizer, vocab_size, payload, evidence_quality=None):
    return decision_processor(tokenizer, vocab_size, generation_schema(payload, evidence_quality))


def decision_processor(tokenizer, vocab_size, spec):
    import xgrammar as xgr
    from xgrammar.contrib.hf import LogitsProcessor

    info = xgr.TokenizerInfo.from_huggingface(
        tokenizer, vocab_size=vocab_size, stop_token_ids=[tokenizer.eos_token_id])
    compiler = xgr.GrammarCompiler(info, max_threads=4)
    grammar = compiler.compile_json_schema(
        json.dumps(spec, ensure_ascii=False),
        any_whitespace=False, separators=(",", ":"))
    return LogitsProcessor(grammar)


def validation_detail(exc, result):
    """Report the failure in the attempted branch, never the alternate error envelope."""
    if getattr(exc, "validator", None) == "oneOf" and exc.context and isinstance(result, dict):
        branch = 1 if result.get("analysis_status") == "error" else 0
        exc = next((error for error in exc.context if list(error.schema_path)[:1] == [branch]), exc)
    if hasattr(exc, "validator"):
        path = ".".join(map(str, exc.absolute_path)) or "JSON"
        return f"{path} ({exc.validator}) · {exc.message[:180]}"
    return str(exc).replace("\n", " ")[:240]
