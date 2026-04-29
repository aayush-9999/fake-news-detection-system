# backend/services/predictor.py

import torch
import torch.nn.functional as F
from backend.model import tokenizer, model, device

def predict(text):

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=256
    )

    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

    probs = F.softmax(outputs.logits, dim=1)

    real_prob = probs[0][0].item()
    fake_prob = probs[0][1].item()

    if fake_prob > real_prob:
        return {
            "prediction": "Fake News",
            "confidence": fake_prob
        }
    else:
        return {
            "prediction": "Real News",
            "confidence": real_prob
        }