from fastapi import FastAPI
from models import ReviewRequest
from services import get_sentiment_from_llm
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {
        "status":"success",
        "message":"欢迎来到我的网站！"
    }

@app.post("/analyze")
async def analyze_sentiment(request: ReviewRequest):
    review_text = request.text

    real_sentiment = await get_sentiment_from_llm(review_text)

    return {
        "original_text": review_text,
        "sentiment": real_sentiment
    }
