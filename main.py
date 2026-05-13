from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from chatbot.router import router as chatbot_router
from review_moderation.router import router as moderation_router
from price_prediction.router import router as price_router

app = FastAPI(
    title="HandyTN AI Service",
    description="AI microservice for chatbot, review moderation, and price prediction.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chatbot_router, prefix="/ai")
app.include_router(moderation_router, prefix="/ai")
app.include_router(price_router, prefix="/ai")


@app.get("/")
def root():
    return {"status": "HandyTN AI Service is running", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}