# Call Transcription & Analysis

Upload a phone call recording and get an automatic transcript, sentiment score, and risk analysis — powered by OpenAI Whisper and Claude.

## Prerequisites

**ffmpeg** is required for audio processing (especially files >24 MB):

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

## Setup

1. **Copy the example env file and add your API keys:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:
   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   ```

2. **Install dependencies with uv:**

   ```bash
   uv sync
   ```

## Run

```bash
uv run streamlit run app.py
```

The app will open at `http://localhost:8501`.

## Usage

1. Upload an `.mp3`, `.wav`, or `.m4a` file (up to 200 MB).
2. Click **Transcribe & Analyze**.
3. View the transcript, sentiment, key topics, and any identified risks.
4. Download a JSON or plain-text report.

## Notes

- Audio files larger than 24 MB are automatically split into overlapping 10-minute chunks for transcription.
- Risk categories: Legal, Financial, Operational, Reputational, Compliance, Other.
- Risk severities: low, medium, high, critical.
