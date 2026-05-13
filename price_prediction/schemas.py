from pydantic import BaseModel, Field
from typing import Optional


class PricePredictionRequest(BaseModel):
    artisanAddress: str
    clientAddress: str
    basePrice: float = Field(..., gt=0)
    profession: str
    description: str
    isUrgent: bool = False

    class Config:
        json_schema_extra = {
            "example": {
                "artisanAddress": "Ariana près de l'hôpital",
                "clientAddress": "Lac 2 à côté de Tunisia Mall",
                "basePrice": 50,
                "profession": "Plumber",
                "description": "Kitchen pipe leakage with water spreading on the floor",
                "isUrgent": True,
            }
        }


class PricePredictionResponse(BaseModel):
    estimatedPrice: float
    locationFactor: float
    urgencyFactor: float
    complexityFactor: float
    confidence: float = Field(..., ge=0.0, le=1.0)
    explanation: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "estimatedPrice": 85.0,
                "locationFactor": 1.3,
                "urgencyFactor": 1.2,
                "complexityFactor": 1.1,
                "confidence": 0.88,
                "explanation": "Distance ~8km; Lac 2 area commands a premium; urgent request adds 20%.",
            }
        }