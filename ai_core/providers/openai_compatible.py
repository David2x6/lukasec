"""Capture assessment adapter using the existing configurable HTTP transport."""
import json

from ai_core.egress import validate_capture_egress
from ai_core.input import validate_ai_input
from ai_core.interface import AIAnalyzer
from ai_core.prompt import ASSESSMENT_SYSTEM
from ai_core.decision import task, assemble
from knowledge_base.retriever import retrieve_knowledge
from processing.validate_ai_output import validate_ai_output
from secure_wave.ai.provider import OpenAICompatible


class CaptureOpenAIAnalyzer(AIAnalyzer):
    def __init__(self, settings, key, *, transport=None, custom_headers=None):
        self.client = OpenAICompatible(settings, key, transport=transport, custom_headers=custom_headers)

    def analyze(self, evidence: dict, knowledge: list[dict]) -> dict:
        payload = {"evidence": evidence, "knowledge": knowledge}
        validate_ai_input(payload, require_context=True)
        validate_capture_egress(evidence)
        if knowledge != retrieve_knowledge(evidence):
            raise ValueError("Review and refresh trusted Knowledge before submitting")
        if not evidence.get("advertised_security"):
            raise ValueError("No advertisement evidence. Review the connected session separately.")
        projection, expected = task(evidence, knowledge)
        response = self.client.infer(ASSESSMENT_SYSTEM, json.dumps(projection, ensure_ascii=False), expected)
        result = assemble(evidence, knowledge, json.loads(response["text"]), self.client.settings.model)
        validate_ai_output(result, evidence, knowledge)
        return result
