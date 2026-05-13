from fastapi import APIRouter
from .schemas import ModerationRequest, ModerationResponse
from .service import moderate_review

router = APIRouter(tags=["Review Moderation"])


@router.post("/review-moderation", response_model=ModerationResponse)
async def review_moderation(request: ModerationRequest):
    """
    Analyze a user review for toxic content, insults, hate speech,
    or personal attacks. Legitimate criticism and negative feedback
    are always allowed.
    """
    return await moderate_review(request.comment)