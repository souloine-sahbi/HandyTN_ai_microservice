import json
import re
from gemini_client import call_gemini
from .schemas import ModerationResponse

# ─────────────────────────────────────────────────────────────────────────────
# Tunisian / Arabic / French offensive keyword pre-filter (hard blocklist).
# This layer catches obvious insults instantly without an API call.
# Words are stored as regex patterns (case-insensitive, word-boundary aware).
# Add more as needed — keep this list PRIVATE / server-side only.
# ─────────────────────────────────────────────────────────────────────────────
HARD_BLOCKLIST = [
    # Tunisian Arabic insults (transliterated)
    r"\bzer\b", r"\bzobbi\b", r"\byemchi\b", r"\bkahba\b", r"\bqahba\b",
    r"\bweld el kahba\b", r"\bweld el 9a7ba\b", r"\bha9aret\b",
    r"\bchin\b", r"\bsharmouta\b", r"\bcharmouta\b",
    # Arabic letters — common Tunisian insults
    r"قحبة", r"زبّ", r"شرموطة", r"كلب", r"حقرة",
    # French insults
    r"\bencule\b", r"\bconnard\b", r"\bsalope\b", r"\bputain\b",
    r"\bva te faire\b", r"\bfdp\b",
    # English insults
    r"\bf+u+c+k\b", r"\bshit\b", r"\bass+hole\b", r"\bbitch\b",
    r"\bkill yourself\b", r"\bdie\b",
]

COMPILED_BLOCKLIST = [
    re.compile(pattern, re.IGNORECASE | re.UNICODE)
    for pattern in HARD_BLOCKLIST
]


def hard_blocklist_check(text: str) -> tuple[bool, str | None]:
    """
    Returns (is_toxic, matched_pattern_description) if a hard-blocked word
    is detected, otherwise (False, None).
    """
    for pattern in COMPILED_BLOCKLIST:
        if pattern.search(text):
            return True, f"Offensive keyword detected: '{pattern.pattern}'"
    return False, None


# ─────────────────────────────────────────────────────────────────────────────
# Gemini-based deep moderation prompt
# ─────────────────────────────────────────────────────────────────────────────
MODERATION_PROMPT = """
You are a content moderation AI for HandyTN, a home-services platform in Tunisia.

---
YOUR ROLE:
Analyze the user review below and determine whether it contains TOXIC content.

TOXIC content includes:
- Personal insults or attacks directed at a person
- Hate speech (targeting religion, ethnicity, gender, etc.)
- Offensive or vulgar language
- Threats or aggressive language
- Dangerous Tunisian slang insults
- Sexually explicit language

NOT TOXIC (always allow):
- Negative service reviews ("He was late", "Bad quality work")
- Complaints about delays, prices, or professionalism
- Constructive criticism
- Expressing disappointment without insults

---
LANGUAGES TO UNDERSTAND:
- Tunisian Arabic (Arabic letters or Arabizi / Latin letters with number substitutions: 3=ع, 7=ح, 9=ق, 5=خ)
- French
- English
- Mixed / code-switched

---
RESPOND ONLY with a valid JSON object (no markdown, no extra text):
{
  "isToxic": true or false,
  "score": <float between 0.0 (clean) and 1.0 (definitely toxic)>,
  "reason": "<brief reason if toxic, null if not toxic>",
  "category": "<one of: insult, hate_speech, threat, vulgar, personal_attack, null>"
}

---
EXAMPLES:

Input: "The artisan arrived late and the work quality was very bad."
Output: {"isToxic": false, "score": 0.02, "reason": null, "category": null}

Input: "3andi mochkel b had el kahba ta3 artisan"
Output: {"isToxic": true, "score": 0.97, "reason": "Tunisian offensive slur detected", "category": "insult"}

Input: "Service horrible, je ne recommande pas du tout."
Output: {"isToxic": false, "score": 0.05, "reason": null, "category": null}

Input: "weld el kahba maanach yaaref ykhdem"
Output: {"isToxic": true, "score": 0.99, "reason": "Severe personal insult in Tunisian Arabic", "category": "personal_attack"}

---
Review to analyze:
"""


async def moderate_review(comment: str) -> ModerationResponse:
    # Layer 1: Fast keyword pre-filter (no API call needed)
    is_toxic, reason = hard_blocklist_check(comment)
    if is_toxic:
        return ModerationResponse(
            isToxic=True,
            reason=reason,
            score=0.99,
            category="insult",
        )

    # Layer 2: Deep AI moderation via Gemini
    prompt = f"{MODERATION_PROMPT}{comment}"
    raw = call_gemini(prompt)
    raw = re.sub(r"```json|```", "", raw).strip()

    data = json.loads(raw)

    return ModerationResponse(
        isToxic=bool(data.get("isToxic", False)),
        score=float(data.get("score", 0.0)),
        reason=data.get("reason"),
        category=data.get("category"),
    )