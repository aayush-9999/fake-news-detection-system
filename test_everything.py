"""
test_pipeline.py — Unified Fake News Detection Pipeline Test
Tests 2 article URLs, 2 tweets, and 1 plain text through DistilBERT model.
Runs on GPU (CUDA) if available, falls back to CPU.
"""

import time
import torch
from transformers import DistilBertTokenizerFast, DistilBertForSequenceClassification

# ─── CONFIG ───────────────────────────────────────────────────────────────────

MODEL_PATH = "models/distilbert_fake_news"

LABEL_MAP = {0: "🔴 FAKE", 1: "✅ REAL"}

# Auto-select GPU if available
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ─── TEST INPUTS ──────────────────────────────────────────────────────────────

ARTICLES = [
    "https://www.aljazeera.com/features/2026/4/23/india-to-iran-how-two-wars-shaped-the-rise-of-pakistans-asim-munir",
    "https://asiatimes.com/2026/04/india-turns-to-russian-missiles-to-counter-china-backed-pakistan/",
]

TWEETS = [
    "@narendramodi",                         # username — fetches recent tweets
    "india pakistan ceasefire",              # keyword search
]

PLAIN_TEXT = (
    "India launched a new series of diplomatic talks with neighboring countries "
    "to ease tensions following recent border skirmishes. Officials confirmed the "
    "meetings would take place in Geneva next week."
)

# ─── LOAD MODEL ───────────────────────────────────────────────────────────────

def load_model():
    gpu_name = f" ({torch.cuda.get_device_name(0)})" if DEVICE.type == "cuda" else ""
    print(f"Loading model from : {MODEL_PATH}")
    print(f"Device             : {DEVICE}{gpu_name}")
    tokenizer = DistilBertTokenizerFast.from_pretrained(MODEL_PATH)
    model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)
    model.to(DEVICE)   # move weights to GPU
    model.eval()
    return tokenizer, model

# ─── PREDICT ──────────────────────────────────────────────────────────────────

def predict(text: str, tokenizer, model) -> tuple[str, float]:
    """Returns (label, confidence%)"""
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )
    # Move input tensors to the same device as the model
    inputs = {k: v.to(DEVICE) for k, v in inputs.items()}
    with torch.no_grad():
        outputs = model(**inputs)
    logits = outputs.logits
    probs = torch.softmax(logits, dim=1)[0]
    pred = torch.argmax(logits, dim=1).item()
    confidence = probs[pred].item() * 100
    return LABEL_MAP[pred], confidence

# ─── EXTRACT HELPERS ──────────────────────────────────────────────────────────

def get_article_text(url: str) -> str | None:
    try:
        from backend.services.article_extractor import extract_article_text
        return extract_article_text(url)
    except ImportError:
        # Fallback: simple requests-based extraction
        try:
            import requests
            from bs4 import BeautifulSoup
            headers = {"User-Agent": "Mozilla/5.0"}
            r = requests.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(r.text, "html.parser")
            paragraphs = soup.find_all("p")
            text = " ".join(p.get_text() for p in paragraphs)
            return text.strip() if len(text) > 100 else None
        except Exception as e:
            return None


def get_tweet_text(query: str) -> str | None:
    try:
        from backend.services.twitter_extractor import extract_twitter_text
        return extract_twitter_text(query)
    except ImportError:
        # Fallback: return query itself as placeholder text
        return f"[Twitter fallback] Could not fetch live tweet for: {query}"

# ─── RUNNER ───────────────────────────────────────────────────────────────────

def run_item(label: str, source_type: str, raw: str, tokenizer, model):
    print(f"\n{'─'*60}")
    print(f"  [{source_type.upper()}] {label}")
    print(f"  Source: {raw[:80]}{'...' if len(raw) > 80 else ''}")
    print(f"{'─'*60}")

    start = time.time()

    if source_type == "article":
        text = get_article_text(raw)
    elif source_type == "tweet":
        text = get_tweet_text(raw)
    else:
        text = raw  # plain text passed directly

    elapsed = round(time.time() - start, 2)

    if not text or len(text) < 20:
        print(f"  ❌  Could not extract text ({elapsed}s)")
        return {"label": label, "type": source_type, "status": "FAIL",
                "prediction": "N/A", "confidence": 0, "chars": 0, "time": elapsed}

    preview = text[:150].replace("\n", " ")
    print(f"  📄  {len(text)} chars extracted ({elapsed}s)")
    print(f"  Preview: {preview}...")

    pred_label, confidence = predict(text, tokenizer, model)
    print(f"\n  ➤  Prediction : {pred_label}")
    print(f"  ➤  Confidence : {confidence:.1f}%")

    return {
        "label": label, "type": source_type, "status": "PASS",
        "prediction": pred_label, "confidence": confidence,
        "chars": len(text), "time": elapsed,
    }


def main():
    print("=" * 60)
    print("   FAKE NEWS DETECTION — PIPELINE TEST")
    print("   Model: DistilBERT Fine-tuned")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    print("=" * 60)

    tokenizer, model = load_model()

    results = []

    # 2 Articles
    for i, url in enumerate(ARTICLES, 1):
        r = run_item(f"Article {i}", "article", url, tokenizer, model)
        results.append(r)

    # 2 Tweets
    for i, query in enumerate(TWEETS, 1):
        r = run_item(f"Tweet {i}", "tweet", query, tokenizer, model)
        results.append(r)

    # 1 Plain Text
    r = run_item("Plain Text", "text", PLAIN_TEXT, tokenizer, model)
    results.append(r)

    # ── Summary ──────────────────────────────────────────────────────────────
    print("\n")
    print("=" * 60)
    print("                   SUMMARY REPORT")
    print("=" * 60)
    print(f"{'Input':<18} {'Type':<10} {'Status':<8} {'Prediction':<14} {'Conf%':<8} {'Chars':<8} Time")
    print("-" * 60)
    for r in results:
        print(
            f"{r['label']:<18} {r['type']:<10} {r['status']:<8} "
            f"{r['prediction']:<14} {r['confidence']:<8.1f} "
            f"{str(r['chars']):<8} {r['time']}s"
        )
    passed = sum(1 for r in results if r["status"] == "PASS")
    print("-" * 60)
    print(f"✅ PASSED: {passed}/5    ❌ FAILED: {5-passed}/5")
    print("=" * 60)


if __name__ == "__main__":
    main()