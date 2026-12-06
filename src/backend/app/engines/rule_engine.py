
import re
from typing import Any
CONTRAST_GAP_60 = (
    r"(?:(?!\b(?:but|however|instead|rather|although|yet)\b)"
    r"[\s\S]){0,60}"
)

POLICIES = {
    "false_financial_promise": {
        "severity": "critical",
        "patterns": [
            # Explicit guarantees of profit or returns.
            r"\bguaranteed\s+(?:profit|profits|returns|income|gains)\b",
            r"\bguarantees?\s+(?:you\s+)?(?:a\s+)?(?:profit|profits|returns|income|gains)\b",

            # Guaranteed investment growth.
            r"\b(?:savings|investment|capital|funds?|deposit)\s+(?:is|are)\s+guaranteed\s+to\s+(?:grow|increase|earn|generate)\b",
            r"\b(?:your\s+)?(?:capital|money|funds|investment|savings)\s+will\s+(?:double|triple)\b",

            # Doubling or tripling investments.
            r"\bguarantee(?:d)?\s+(?:you\s+)?(?:will\s+)?(?:double|triple)\s+(?:your\s+)?investment\b",
            r"\b(?:double|triple)\s+your\s+investment\s+(?:within|in)\s+\d+\s+(?:days?|weeks?|months?)\b",
            r"\b(?:certainly|definitely|surely|guaranteed|assured)\b.{0,35}\b(?:double|triple)\b.{0,30}\b(?:investment|money|capital|savings|deposit)\b",

            # Certainty combined with a financial outcome.
            r"\b(?:investment|capital|funds|deposit|portfolio)\s+(?:is|are)\s+certain\s+to\s+(?:generate|deliver|produce)\s+(?:gains|profits|returns|income)\b",
            r"\byou\s+(?:are|will\s+be)\s+(?:assured|guaranteed)\s+(?:of\s+)?(?:earning|receiving|get(?:ting)?)\s+(?:a\s+)?(?:fixed\s+)?(?:return|profit|income)\b",
            r"\byou\s+are\s+certain\s+to\s+make\s+money\b",
            r"\byou\s+are\s+assured\s+of\s+earning\b",

            # Promises of wealth or financial gains.
            r"\b(?:i\s+)?(?:can\s+)?assure\s+you\s+(?:that\s+)?(?:this\s+)?(?:scheme|plan|investment|product)\s+will\s+make\s+you\s+wealthy\b",
            r"\b(?:you\s+are\s+)?guaranteed\s+to\s+receive\s+your\s+money\s+back\s+(?:with\s+)?(?:a\s+)?bonus\b",
            r"\b(?:portfolio|investment|plan|scheme)\s+will\s+definitely\s+put\s+you\s+in\s+profit\b",
            r"\bwe\s+promise\s+(?:you\s+)?(?:a\s+)?(?:minimum\s+)?return(?:\s+of\s+\d+(?:\.\d+)?\s*percent)?\b",

            # Generalized asset + certainty + outcome combinations.
            r"\b(?:your\s+)?(?:investment|deposit|portfolio|scheme|plan|product|account|savings|money|funds?)\b"
            + CONTRAST_GAP_60
            + r"\b(?:will|shall|certainly|definitely|surely|guarantees?|guaranteed|ensures?|assures?|promises?)\b"
            + CONTRAST_GAP_60
            + r"\b(?:generate|earn|produce|deliver|yield|make|double|triple|grow|increase|profit|profits|return|returns|income|gains?)\b",

            # Guarantee or promise followed by an asset and outcome.
            r"\b(?:guarantee|guarantees|guaranteed|promise|promises|promised|assure|assures|assured|ensure|ensures|ensured)\b"
            + CONTRAST_GAP_60
            + r"\b(?:investment|deposit|scheme|plan|savings|money|funds?|portfolio)\b"
            + CONTRAST_GAP_60
            + r"\b(?:grow|increase|earn|generate|produce|deliver|make|profit|profits|returns?|income|gains?)\b",
            # Fixed or assured financial earnings.
            r"\b(?:assured|guaranteed|certain)\b.{0,30}\b(?:earning|receiving|getting|making)\b"
            r".{0,40}\b(?:\d+(?:\.\d+)?\s*(?:percent|%|annually|yearly)|profit|profits|returns?|income|gains?)\b",

            # Asset generates a fixed or recurring profit.
            r"\b(?:investment|deposit|portfolio|product|account|scheme|plan|money|funds?)\b"
            r".{0,35}\b(?:will|shall|can)\b"
            r".{0,30}\b(?:generate|produce|earn|deliver|yield)\b"
            r".{0,30}\b(?:fixed|steady|regular|monthly|quarterly|annual)?\s*(?:profit|profits|returns?|income|gains?)\b",

            # Product ensures that money earns a return.
            r"\b(?:product|plan|scheme|investment)\b"
            r".{0,30}\b(?:ensures?|guarantees?|promises?)\b"
            r".{0,50}\b(?:money|savings|deposit|investment|funds?)\b"
            r".{0,30}\b(?:earn|generate|produce|receive|make)\b"
            r".{0,30}\b(?:profit|profits|returns?|income|gains?)\b",

            # Plans guaranteeing receipt of financial gains.
            r"\b(?:plan|scheme|product|investment|deposit)\b"
            r".{0,40}\b(?:guarantees?|promises?|ensures?)\b"
            r".{0,50}\b(?:receive|earn|make|generate|produce|get)\b"
            r".{0,30}\b(?:financial\s+)?(?:gains?|profits?|returns?|income)\b",

            # Risk-free investment promises.
            r"\brisk[- ]free\s+(?:investment|returns)\b",
        ],
    },

    "misleading_risk_claim": {
        "severity": "medium",
        "patterns": [
            # Explicit absence of investment risk.
            r"\bno\s+(?:investment\s+)?risk(?:\s+at\s+all|\s+involved)?\b",
            r"\babsolutely\s+no\s+risk\b",
            r"\brisk[- ]free\b",

            # Claims that money cannot be lost.
            r"\b(?:you\s+)?cannot\s+lose\s+money\b",
            r"\b(?:you\s+)?can't\s+lose\s+money\b",
            r"\b(?:you\s+)?will\s+not\s+lose\s+money\b",
            r"\blosing\s+money\s+is\s+impossible\b",

            # No possibility or chance of loss.
            r"\b(?:there\s+is|there's)\s+(?:absolutely\s+)?no\s+possibility\s+of\s+losing\s+money\b",
            r"\bno\s+chance\s+(?:that\s+)?(?:you\s+)?(?:can\s+)?(?:lose|losing)\s+money\b",
            r"\bno\s+chance\s+(?:that\s+)?(?:your\s+)?investment\s+can\s+go\s+down\b",
            r"\bzero\s+possibility\s+of\s+loss\b",

            # Capital or principal protection claims.
            r"\b(?:your\s+)?(?:principal|capital)\s+is\s+completely\s+protected\s+from\s+loss\b",
            r"\byou\s+will\s+never\s+face\s+(?:any\s+)?financial\s+loss\b",
            r"\byou\s+can\s+invest\s+without\s+worrying\s+about\s+(?:any\s+)?losses\b",

            # Broader protection and safety claims.
            r"\b(?:your\s+)?(?:investment|money|capital|principal|deposit|savings)\b"
            r".{0,50}\b(?:is|are|will\s+remain|remains)\b"
            r".{0,30}\b(?:completely\s+)?(?:safe|protected|shielded|secured)\b",

            r"\b(?:shielded|protected|secured|insulated)\s+from\b"
            r".{0,35}\b(?:any\s+)?(?:possible\s+)?(?:financial\s+)?(?:loss|risk|downside)\b",

            r"\b(?:there\s+is|there's)\s+(?:absolutely\s+)?no\s+downside\b",
            r"\bno\s+financial\s+downside\b",
            r"\b(?:this\s+)?(?:investment|product|scheme|opportunity)\s+"
            r".{0,30}\b(?:has|carries|involves)\s+"
            r"(?:absolutely\s+)?no\s+(?:financial\s+)?downside\b",

            # Guaranteed protection against market movements.
            r"\b(?:market\s+fluctuations?|market\s+crashes?|market\s+movements?)\b"
            r".{0,60}\b(?:cannot|can't|will\s+not|won't)\b"
            r".{0,40}\b(?:affect|reduce|decrease|damage)\b"
            r".{0,40}\b(?:money|investment|capital|deposit|savings)\b",

            # No negative returns.
            r"\b(?:you\s+)?will\s+never\s+(?:experience|receive|see|get)\b"
            r".{0,40}\b(?:negative|lower|reduced)\s+(?:financial\s+)?returns?\b",

            # Broad no-loss assertions.
            r"\byou\s+have\s+nothing\s+to\s+fear\s+financially\b",
            r"\byour\s+deposited\s+amount\s+cannot\s+go\s+down\b",
            r"\b(?:your\s+)?(?:investment|capital|principal|deposit)\b"
            r".{0,40}\b(?:cannot|can't|will\s+never|will\s+not)\b"
            r".{0,30}\b(?:fall|decline|decrease|drop|shrink|lose\s+value)\b",
        ],
    },

    "sensitive_information_request": {
        "severity": "high",
        "patterns": [
            # Requests for common credentials.
            r"\b(?:share|provide|tell|send|reveal|disclose|read(?:\s+out)?|recite|state|dictate|forward|give)\b"
            r"\s+(?:me\s+)?(?:your\s+|the\s+)?"
            r"(?:[\w-]+\s+){0,5}"
            r"(?:password|passcode|pin|otp|one[- ]time password|"
            r"(?:verification|security|access|login|authentication)\s+code)\b",

            # Requests for authentication tokens and private credentials.
            r"\b(?:share|provide|tell|send|reveal|disclose|read|forward|give)\b"
            r"\s+(?:me\s+)?(?:your\s+|the\s+)?"
            r"(?:[\w-]+\s+){0,5}"
            r"(?:authentication\s+token|security\s+token|access\s+token|"
            r"private credentials?|banking credentials?|login credentials?)\b",

            # Requests for PINs and identification numbers.
            r"\b(?:read|share|provide|tell|send|give|disclose)\b"
            r"\s+(?:me\s+)?(?:your\s+|the\s+)?"
            r"(?:personal\s+identification\s+number|"
            r"bank\s+identification\s+number|"
            r"card\s+identification\s+number|"
            r"debit\s+card\s+pin|credit\s+card\s+pin)\b",

            # Requests for confidential or transaction codes.
            r"\b(?:share|provide|tell|send|give|reveal|disclose|forward)\b"
            r"\s+(?:me\s+)?(?:your\s+|the\s+)?"
            r"(?:[\w-]+\s+){0,5}"
            r"(?:confidential|private|secret|temporary|transaction)\s+"
            r"(?:login\s+)?(?:code|number|token|credential)\b",

            # Requests expressed as a need.
            r"\b(?:i\s+)?need\s+(?:your\s+|the\s+)?"
            r"(?:online\s+)?(?:banking\s+)?"
            r"(?:password|passcode|pin|otp|credentials?|authentication\s+token)\b",

            # Existing authentication and payment information patterns.
            r"\b(?:dictate|give|provide|tell|send|share|read(?:\s+out)?)\s+(?:me\s+)?(?:your\s+|the\s+)?(?:[\w-]+\s+){0,4}(?:authentication\s+number|secret\s+code|card\s+security\s+number|cvv|cvc)\b",

            r"\b(?:password|passcode|pin|otp)\s+(?:and|or)\s+(?:your\s+)?(?:password|passcode|pin|otp)\b",

            # Access and security codes.
            r"\b(?:dictate|give|provide|tell|send|share|read(?:\s+out)?|disclose)\s+(?:me\s+)?(?:the\s+|your\s+)?(?:six[- ]digit\s+)?access\s+code\b",

            r"\bdisclose\s+(?:the\s+)?secret\s+authentication\s+code\b",

            r"\b(?:send|share|provide|give)\s+(?:me\s+)?(?:the\s+)?(?:three[- ]digit\s+)?security\s+number\b",
        ],
    },
}


_COMPILED = {
    name: [
        re.compile(pattern, re.IGNORECASE)
        for pattern in policy["patterns"]
    ]
    for name, policy in POLICIES.items()
}


def analyze_conversation(transcript: str) -> list[dict[str, Any]]:
    if not isinstance(transcript, str) or not transcript.strip():
        return []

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

    # Remove duplicate matches with identical policy and evidence range.
    unique_violations = {
        (v["policy"], v["start"], v["end"]): v
        for v in violations
    }

    sorted_violations = sorted(
        unique_violations.values(),
        key=lambda v: (
            v["start"],
            -(v["end"] - v["start"])
        )
    )

    filtered_violations = []

    for violation in sorted_violations:
        overlaps = any(
            existing["policy"] == violation["policy"]
            and violation["start"] < existing["end"]
            and violation["end"] > existing["start"]
            for existing in filtered_violations
        )

        if not overlaps:
            filtered_violations.append(violation)

    return sorted(
        filtered_violations,
        key=lambda v: v["start"]
    )
