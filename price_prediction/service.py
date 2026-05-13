import json
import re
from pathlib import Path
from gemini_client import call_gemini
from .schemas import PricePredictionRequest, PricePredictionResponse

# Load the price guide once at startup
_GUIDE_PATH = Path(__file__).parent / "price_guide.json"
with open(_GUIDE_PATH, encoding="utf-8") as f:
    PRICE_GUIDE = json.load(f)

PRICE_PROMPT = """
You are a smart service price estimator for HandyTN, a home-services platform in Tunisia.

---
YOU HAVE ACCESS TO A REAL PRICE GUIDE FOR TUNISIA:
This guide contains regional price factors, profession base ranges, urgency factors,
travel costs, and complexity factors based on Tunisian market knowledge.
Use it as your primary reference for the prediction.

PRICE GUIDE:
{price_guide}

---
INSTRUCTIONS:
You receive a service request with:
- artisanAddress: informal Tunisian address of the artisan
- clientAddress: informal Tunisian address of the client
- basePrice: the artisan's own declared base price (TND)
- profession: type of service
- description: the client's problem description
- isUrgent: whether the request is urgent

YOUR LOGIC:
1. Match both addresses to the closest region in the price guide
2. Use the client region price_factor (where the service happens)
3. If the artisan is far from the client, add the appropriate travel_cost from the guide
4. Apply urgency_factor from the guide based on isUrgent
5. Analyze the description to determine complexity (simple / moderate / complex)
   and apply the matching complexity_factor from the guide
6. Use the profession base_range from the guide as a sanity check on the basePrice

FORMULA:
estimatedPrice = round(
    (basePrice x locationFactor x urgencyFactor x complexityFactor) + travelCost
, 2)

confidence:
- 0.85-0.95 if addresses match well-known regions in the guide
- 0.70-0.84 if addresses are vague or partially matched
- 0.55-0.69 if addresses are unrecognizable

---
RESPOND ONLY with a valid JSON object, no markdown, no extra text:
{{
  "estimatedPrice": <float>,
  "locationFactor": <float>,
  "urgencyFactor": <float>,
  "complexityFactor": <float>,
  "confidence": <float 0-1>,
  "explanation": "<1-2 sentence explanation mentioning the region, urgency, and complexity>"
}}

---
REQUEST:
{request}
"""


async def predict_price(request: PricePredictionRequest) -> PricePredictionResponse:
    payload = {
        "artisanAddress": request.artisanAddress,
        "clientAddress": request.clientAddress,
        "basePrice": request.basePrice,
        "profession": request.profession,
        "description": request.description,
        "isUrgent": request.isUrgent,
    }

    prompt = PRICE_PROMPT.format(
        price_guide=json.dumps(PRICE_GUIDE, ensure_ascii=False, indent=2),
        request=json.dumps(payload, ensure_ascii=False, indent=2),
    )

    raw = call_gemini(prompt)
    raw = re.sub(r"```json|```", "", raw).strip()

    data = json.loads(raw)

    return PricePredictionResponse(
        estimatedPrice=float(data.get("estimatedPrice", request.basePrice)),
        locationFactor=float(data.get("locationFactor", 1.0)),
        urgencyFactor=float(data.get("urgencyFactor", 1.0)),
        complexityFactor=float(data.get("complexityFactor", 1.0)),
        confidence=float(data.get("confidence", 0.7)),
        explanation=data.get("explanation"),
    )