"""Flask web application for multilingual emotion analysis."""
from flask import Flask, flash, redirect, render_template, request, url_for
from config import Config
import database
from services.emotion import predict_emotion
from services.translation import LANGUAGES, translate_text


def create_app(test_config=None, emotion_fn=None, translation_fn=None, db_module=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    emotion_service = emotion_fn or predict_emotion
    translation_service = translation_fn or translate_text
    persistence = db_module or database

    @app.get("/")
    def index():
        history = []
        db_error = None
        try:
            history = persistence.get_recent_history(app.config, limit=10)
        except Exception:
            db_error = "Database is not connected. Configure MySQL to save and view history."
        return render_template("index.html", languages=LANGUAGES,
                               history=history, db_error=db_error, result=None)

    @app.post("/analyze")
    def analyze():
        source_text = request.form.get("source_text", "").strip()
        targets = request.form.getlist("target_languages")
        if not source_text:
            flash("Please enter text before analyzing.", "error")
            return redirect(url_for("index"))
        if len(source_text) > 5000:
            flash("Please keep your text under 5,000 characters.", "error")
            return redirect(url_for("index"))
        targets = list(dict.fromkeys(targets))
        if not targets or any(code not in LANGUAGES for code in targets):
            flash("Choose at least one supported target language.", "error")
            return redirect(url_for("index"))

        try:
            emotion, confidence, scores = emotion_service(
                source_text, app.config["EMOTION_MODEL"]
            )
        except Exception:
            app.logger.exception("Emotion inference failed")
            flash("Emotion analysis failed. Check the model download and try again.", "error")
            return redirect(url_for("index"))

        translations = []
        for code in targets:
            try:
                translated = translation_service(source_text, code)
                translations.append({
                    "code": code,
                    "language": LANGUAGES[code],
                    "text": translated,
                    "saved": False,
                })
                try:
                    persistence.save_analysis(
                        app.config, source_text, code, translated, emotion, confidence
                    )
                    translations[-1]["saved"] = True
                except Exception:
                    app.logger.exception("Could not save analysis to MySQL")
            except Exception:
                app.logger.exception("Translation failed for %s", code)
                translations.append({
                    "code": code,
                    "language": LANGUAGES[code],
                    "error": "Translation is temporarily unavailable. Please try again.",
                    "saved": False,
                })

        history = []
        db_error = None
        try:
            history = persistence.get_recent_history(app.config, limit=10)
        except Exception:
            db_error = "MySQL is unavailable; results are shown but history could not be loaded."

        result = {
            "source_text": source_text,
            "emotion": emotion,
            "confidence": confidence,
            "scores": scores,
            "translations": translations,
        }
        return render_template("index.html", languages=LANGUAGES,
                               history=history, db_error=db_error, result=result)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "multilingual-emotion-analyzer"}, 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=Config.HOST if hasattr(Config, "HOST") else "127.0.0.1",
        port=Config.PORT if hasattr(Config, "PORT") else 5000,
        debug=Config.DEBUG,
    )
