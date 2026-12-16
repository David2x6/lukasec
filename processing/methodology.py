"""Versioned assessment policy included in the model input."""

VERSION = "1.1.0"
RUBRIC = {
    "version": VERSION,
    "dimensions": ["advertised protocol and profile", "advertised AKM and cipher suites",
                   "management-frame protection", "legacy compatibility", "WPS evidence",
                   "risk scenario and applicability", "evidence coverage and uncertainty",
                   "conditional improvements"],
    "risk_levels": {
        "LOW": "Evidence supports a bounded minor configuration concern in the assessed scope. "
               "A modern protocol or absence of observed faults alone never establishes LOW.",
        "MEDIUM": "An observed configuration weakness materially reduces an applicable protection "
                  "under a plausible, stated scenario with bounded impact.",
        "HIGH": "Direct evidence establishes a serious applicable protection gap with a plausible, "
                "stated exposure and substantial impact within scope.",
    },
    "abstention": "Use INSUFFICIENT_EVIDENCE if no risk level is supported. Report coverage separately. "
                  "Never infer credential quality, firmware, PIN enrolment or client negotiation from Beacon.",
    "risk_basis": "Project policy informed by NIST SP 800-30 Rev. 1 tasks 2-4 through 2-6. "
                  "State likelihood and impact assumptions; these labels do not quantify risk.",
}

# Input envelope versions describe acquisition. Policy versions evolve independently.
ARCHIVED_RUBRIC = RUBRIC
POLICY = "2.0.0"
RUBRIC = {
    "version": POLICY,
    "dimensions": ["configuration by mechanism", "bounded scenario likelihood and impact",
                   "scope-specific evidence coverage", "unverified controls and limitations"],
    "risk_levels": {
        "LOW": "A consistent authenticated profile, modern data ciphers and applicable PMF checks support limited residual link exposure under stated assumptions. No weakness is required.",
        "MEDIUM": "A confirmed compatibility or profile gap permits a plausible conditional loss of protection with a bounded effect.",
        "HIGH": "Direct evidence of absent or obsolete data protection and plausible use with substantial link impact. State the exposure condition.",
    },
    "abstention": "Use INSUFFICIENT_EVIDENCE for contradictions, incomplete prerequisites or an unsupported scenario. Missing facts are unknown, never a severity.",
    "risk_basis": "Project qualitative policy informed by NIST SP 800-30 Rev.1 tasks 2-4 to 2-6. Assess only the sampled link offer. No whole-network assurance.",
}
