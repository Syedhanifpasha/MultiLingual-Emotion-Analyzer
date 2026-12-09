"""Online multilingual translation adapter."""
from deep_translator import GoogleTranslator

LANGUAGES = {
    "ar": "Arabic",
    "bn": "Bengali",
    "zh-CN": "Chinese (Simplified)",
    "fr": "French",
    "de": "German",
    "hi": "Hindi",
    "it": "Italian",
    "ja": "Japanese",
    "kn": "Kannada",
    "ko": "Korean",
    "ml": "Malayalam",
    "mr": "Marathi",
    "pt": "Portuguese",
    "ru": "Russian",
    "es": "Spanish",
    "ta": "Tamil",
    "te": "Telugu",
    "th": "Thai",
    "tr": "Turkish",
    "ur": "Urdu",
}


def translate_text(text, target_language):
    if target_language not in LANGUAGES:
        raise ValueError("Unsupported target language.")
    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")
    translated = GoogleTranslator(source="auto", target=target_language).translate(text)
    if not translated:
        raise RuntimeError("The translation provider returned an empty result.")
    return translated
