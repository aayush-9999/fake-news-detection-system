# backend/main.py

from fastapi import FastAPI, HTTPException
from backend.schemas import TextRequest, URLRequest
from backend.services.predictor import predict
from backend.services.article_extractor import extract_article_text
from fastapi.middleware.cors import CORSMiddleware
from backend.services.twitter_extractor import extract_twitter_text
from backend.schemas import TwitterRequest

app = FastAPI(
    title="Fake News Detection API",
    description="Detects fake news from text or URL",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Fake News Detection API is running 🚀"}


# 1️⃣ TEXT ENDPOINT
@app.post("/predict-text")
def predict_text(req: TextRequest):
    if not req.text or len(req.text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Text too short to analyze")
    
    result = predict(req.text)
    return {
        "text_preview": req.text[:100] + "..." if len(req.text) > 100 else req.text,
        "prediction": result["prediction"],
        "confidence": result["confidence"]
    }


# 2️⃣ URL ENDPOINT
@app.post("/predict-url")
def predict_url(req: URLRequest):
    # Validate URL format
    if not req.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Invalid URL — must start with http:// or https://")

    # Extract article text
    text = extract_article_text(req.url)

    if not text:
        raise HTTPException(
            status_code=422,
            detail="Could not extract article — invalid URL, blocked site, or unsupported structure"
        )

    # Too little content to analyze
    if len(text.strip()) < 100:
        raise HTTPException(
            status_code=422,
            detail=f"Extracted text too short ({len(text)} chars) — may be a login wall or listing page"
        )

    result = predict(text)

    return {
        "url": req.url,
        "extracted_length": len(text),
        "text_preview": text[:150] + "...",
        "prediction": result["prediction"],
        "confidence": result["confidence"]
    }



# 3️⃣ TWITTER ENDPOINT
@app.post("/predict-twitter")
def predict_twitter(req: TwitterRequest):
    text = extract_twitter_text(req.input)

    if not text:
        raise HTTPException(
            status_code=422,
            detail="Could not fetch tweet — check URL, username, or keyword"
        )

    result = predict(text)

    return {
        "input": req.input,
        "text_preview": text[:150] + "...",
        "prediction": result["prediction"],
        "confidence": result["confidence"]
    }

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)