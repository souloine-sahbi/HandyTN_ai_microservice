from pydantic import BaseModel, Field
from typing import Optional


class ModerationRequest(BaseModel):
    comment: str

    class Config:
        json_schema_extra = {
            "example": {"comment": "The artisan arrived 2 hours late and the work quality was poor."}
        }


class ModerationResponse(BaseModel):
    isToxic: bool
    reason: Optional[str] = None
    score: float = Field(..., ge=0.0, le=1.0, description="Toxicity confidence score 0-1")
    category: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "isToxic": False,
                "reason": None,
                "score": 0.04,
                "category": None,
            }
        }