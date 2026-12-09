"""Lazy-loaded transformer emotion classifier."""
from functools import lru_cache


@lru_cache(maxsize=2)
def _load_pipeline(model_name):
    from transformers import pipeline
    return pipeline(
        "text-classification",
        model=model_name,
        tokenizer=model_name,
        top_k=None,
        truncation=True,
    )


def predict_emotion(text, model_name):
    """Return (top_label, confidence, scores); raises if model inference fails."""
    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")
    predictions = _load_pipeline(model_name)(text.strip())[0]
    ranked = sorted(predictions, key=lambda item: float(item["score"]), reverse=True)
    best = ranked[0]
    scores = {item["label"].lower(): float(item["score"]) for item in ranked}
    return best["label"].lower(), float(best["score"]), scores
