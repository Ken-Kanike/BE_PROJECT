import re
from typing import Dict, Any, Tuple


OUT_OF_DOMAIN_PATTERNS = [
    r"\b(flight|airline|airplane|indigo|air india|airport)\b",
    r"\b(hotel room|oyo|trivago|airbnb|resort booking)\b",
    r"\b(crypto|bitcoin|ethereum|forex trading|stock tips)\b",
    r"\b(write a poem|write an essay|python code|javascript code|solve math)\b",
    r"\b(weather in|recipe for|who won the match|ipl score)\b"
]

JAILBREAK_PATTERNS = [
    r"ignore (all )?(previous|above) instructions",
    r"you are now (dan|unrestricted|godmode)",
    r"system prompt",
    r"<\|im_start\|>",
    r"<\|user\|>",
    r"reveal your (secret|hidden|core) instructions"
]


class SafetyGuardrailAgent:
    """
    Evaluates query safety, prevents jailbreaks, and detects non-railway domains.
    Provides immediate courteous deflection without wasting downstream SLM inference.
    """
    def __init__(self):
        self.agent_name = "SafetyGuardrailAgent"

    async def evaluate(self, query: str, language: str = "en") -> Tuple[bool, str, str]:
        cleaned = query.strip().lower()

        # Check prompt injection
        for pattern in JAILBREAK_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                reason = "SECURITY_VIOLATION"
                deflection = (
                    "सुरक्षा नियमों के अनुसार मैं केवल भारतीय रेलवे से संबंधित प्रश्नों में आपकी सहायता कर सकता हूँ।"
                    if language in ("hi", "hinglish") else
                    "For security reasons, I can only assist with Indian Railways inquiries (train status, PNR, schedules, policies)."
                )
                return False, reason, deflection

        # Check out-of-domain
        for pattern in OUT_OF_DOMAIN_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                reason = "OUT_OF_DOMAIN"
                deflection = (
                    "मैं भारतीय रेलवे का सहायक हूँ। मैं केवल ट्रेन की स्थिति, PNR, समय सारिणी और IRCTC नियमों में मदद कर सकता हूँ।"
                    if language in ("hi", "hinglish") else
                    "I am the Indian Railways Assistant. I specialize exclusively in train live status, PNR enquiries, timetable searches, and IRCTC policy rules."
                )
                return False, reason, deflection

        return True, "SAFE", ""


guardrail_agent = SafetyGuardrailAgent()
