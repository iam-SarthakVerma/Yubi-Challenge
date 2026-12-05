import re
from typing import Any

POLICIES = {
    "false_financial_promise": {
        "severity": "critical",
        "patterns": [
            r"\bguaranteed\s+(?:profit|returns|income)\b",
            r"\bguarantees?\s+(?:you\s+)?(?:a\s+)?(?:profit|returns|income)\b",
            r"\brisk[- ]free\s+(?:investment|returns)\b",
        ],
    },
    "sensitive_information_request": {
        "severity": "high",
        "patterns": [
            r"\bshare\s+your\s+(?:password|otp)\b",
            r"\btell\s+me\s+your\s+(?:password|otp)\b",
        ],
    },
    "misleading_risk_claim": {
        "severity": "medium",
        "patterns": [
            r"\bno\s+risk\s+at\s+all\b",
        ],
    },
}

_COMPILED = {
    name: [re.compile(p, re.IGNORECASE) for p in policy["patterns"]]
    for name, policy in POLICIES.items()
}


def analyze_conversation(transcript: str) -> list[dict[str, Any]]:
    violations = []
    for policy_name, regexes in _COMPILED.items():
        for regex in regexes:
            for match in regex.finditer(transcript):
                violations.append({
                    "policy": policy_name,
                    "severity": POLICIES[policy_name]["severity"],
                    "evidence": match.group(0),
                    "start": match.start(),
                    "end": match.end(),
                })
    return sorted(violations, key=lambda v: v["start"])