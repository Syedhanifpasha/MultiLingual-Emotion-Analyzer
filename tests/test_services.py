import unittest
from unittest.mock import patch
from services.translation import LANGUAGES, translate_text
from services.emotion import predict_emotion
from app import create_app


class TranslationTests(unittest.TestCase):
    @patch("services.translation.GoogleTranslator")
    def test_translation_calls_provider(self, translator):
        translator.return_value.translate.return_value = "Hola"
        self.assertEqual(translate_text("Hello", "es"), "Hola")
        translator.assert_called_once_with(source="auto", target="es")

    def test_rejects_unknown_language(self):
        with self.assertRaises(ValueError):
            translate_text("Hello", "xx")

    def test_language_catalog_has_tamil_and_spanish(self):
        self.assertIn("ta", LANGUAGES)
        self.assertIn("es", LANGUAGES)


class EmotionTests(unittest.TestCase):
    @patch("services.emotion._load_pipeline")
    def test_returns_highest_scoring_emotion(self, loader):
        loader.return_value.return_value = [[
            {"label": "joy", "score": 0.91},
            {"label": "sadness", "score": 0.09},
        ]]
        label, confidence, scores = predict_emotion("Great news", "test-model")
        self.assertEqual(label, "joy")
        self.assertAlmostEqual(confidence, 0.91)
        self.assertAlmostEqual(scores["sadness"], 0.09)

    def test_empty_text_rejected(self):
        with self.assertRaises(ValueError):
            predict_emotion(" ", "test-model")


class FakeDB:
    def __init__(self):
        self.rows = []

    def get_recent_history(self, config, limit=10):
        return self.rows[-limit:]

    def save_analysis(self, config, source, language, translated, emotion, confidence):
        self.rows.append({
            "source_text": source, "target_language": language,
            "translated_text": translated, "emotion": emotion,
            "confidence": confidence, "created_at": "test-time",
        })


class AppTests(unittest.TestCase):
    def setUp(self):
        self.db = FakeDB()
        self.app = create_app(
            {"TESTING": True, "SECRET_KEY": "test"},
            emotion_fn=lambda text, model: ("joy", 0.98, {"joy": 0.98}),
            translation_fn=lambda text, code: f"{code}:{text}",
            db_module=self.db,
        )
        self.client = self.app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"MultiLingual", response.data)

    def test_analyze_translates_and_persists(self):
        response = self.client.post("/analyze", data={
            "source_text": "I am happy today",
            "target_languages": ["es", "ta"],
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Emotion detected", response.data)
        self.assertIn(b"es:I am happy today", response.data)
        self.assertEqual(len(self.db.rows), 2)

    def test_empty_input_redirects(self):
        response = self.client.post("/analyze", data={
            "source_text": " ", "target_languages": ["es"]
        })
        self.assertEqual(response.status_code, 302)

    def test_missing_language_redirects(self):
        response = self.client.post("/analyze", data={"source_text": "Hello"})
        self.assertEqual(response.status_code, 302)

    def test_invalid_language_redirects(self):
        response = self.client.post("/analyze", data={
            "source_text": "Hello", "target_languages": ["xx"]
        })
        self.assertEqual(response.status_code, 302)


if __name__ == "__main__":
    unittest.main()
