# MultiLingual Emotion Analyzer

An end-to-end Flask application that analyzes emotions in original English text, translates the text into one or more selected languages, and stores each result in MySQL.

## Features
- Responsive HTML/CSS interface for text submission and target-language selection.
- Emotion classification on the **original source text** using the Hugging Face model `j-hartmann/emotion-english-distilroberta-base` (anger, disgust, fear, joy, neutral, sadness, surprise).
- Multilingual translation using GoogleTranslator via `deep-translator`.
- MySQL persistence with parameterized queries and timestamps.
- Recent analysis history, validation, and graceful handling of translation/model/database errors.
- Automated tests that run without downloading the model or requiring a live MySQL server.

## Architecture
Browser → Flask route → input validation → emotion inference on source text → translation per target language → MySQL persistence → rendered result/history.

## Requirements
- Python 3.10+
- MySQL 8.0+ (or Docker Compose)
- Internet access for first-time model download and online translation

## Run locally (Windows PowerShell)
1. Clone the repository:
   ```powershell
   git clone https://github.com/Syedhanifpasha/MultiLingual-Emotion-Analyzer.git
   cd MultiLingual-Emotion-Analyzer
   ```
2. Create and activate a virtual environment:
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Create a MySQL database and user. Run the SQL in `database/schema.sql` using MySQL Workbench, or start the included database container:
   ```powershell
   docker compose up -d db
   ```
5. Copy `.env.example` to `.env` and set your database credentials and a strong Flask secret key. For Docker Compose defaults, the example values work locally.
6. Start the application:
   ```powershell
   python app.py
   ```
7. Open http://127.0.0.1:5000

The first emotion-analysis request downloads the pretrained model (several hundred MB); allow time and keep internet access available. Translation also requires internet access. The application reports service errors instead of silently presenting a fabricated translation or prediction.

## Run tests
```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
Tests use fakes/mocks for external services, so they do not need MySQL, model downloads, or translation API access.

## MySQL configuration
Set these in `.env`:
- `MYSQL_HOST` (default: localhost)
- `MYSQL_PORT` (default: 3306)
- `MYSQL_DATABASE` (default: emotion_analyzer)
- `MYSQL_USER` (default: emotion_app)
- `MYSQL_PASSWORD` (change this before deployment)

The app creates its table if it does not exist. Never commit your real `.env` file or production credentials.

## Supported target languages
The interface offers commonly used languages including Spanish, French, German, Hindi, Tamil, Telugu, Malayalam, Japanese, Chinese, Arabic, and more. Translation availability depends on the upstream translation provider and network availability.

## Important limitations
- The selected emotion model is trained for English text. Emotion is therefore inferred from the original English input before translation; non-English source text may be unreliable.
- Emotion labels are model predictions, not facts about a person's mental state. Sarcasm, context, slang, and short messages can reduce accuracy.
- Translation uses an online third-party service and may be unavailable or rate-limited. Do not submit confidential or sensitive text.
- This is an educational portfolio project, not a production system for high-stakes decisions. Add authentication, rate limiting, CSRF protection, monitoring, and managed secrets before public deployment.

## Project structure
```
app.py
config.py
database.py
services/
  emotion.py
  translation.py
templates/
  index.html
static/
  style.css
database/
  schema.sql
tests/
  test_services.py
requirements.txt
requirements-dev.txt
.env.example
Dockerfile
docker-compose.yml
```

## License
MIT
