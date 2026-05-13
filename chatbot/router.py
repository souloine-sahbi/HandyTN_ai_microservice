from fastapi import APIRouter
from .schemas import ChatbotRequest, ChatbotResponse
from .service import analyze_problem

router = APIRouter(tags=["Chatbot"])


@router.post("/chatbot", response_model=ChatbotResponse)
async def chatbot(request: ChatbotRequest):
    """
    Analyze a home/maintenance problem described in any language
    (French, English, Tunisian Arabic, Arabizi, or mixed).
    Returns the suggested artisan profession, urgency level,
    a temporary solution, and safety advice.
    """
    return await analyze_problem(request.message)