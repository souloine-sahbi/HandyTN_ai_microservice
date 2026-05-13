from fastapi import APIRouter
from .schemas import PricePredictionRequest, PricePredictionResponse
from .service import predict_price

router = APIRouter(tags=["Price Prediction"])


@router.post("/price-prediction", response_model=PricePredictionResponse)
async def price_prediction(request: PricePredictionRequest):
    """
    Estimate the price of a service in Tunisia based on artisan and client
    addresses, base price, profession, problem description, and urgency.
    The distance is estimated internally from the addresses.
    """
    return await predict_price(request)