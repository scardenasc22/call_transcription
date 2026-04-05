# Call Transcription & Analysis

> Upload a phone call recording and instantly get a full transcript, sentiment score, and AI-powered risk analysis.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B?logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI_Whisper-API-412991?logo=openai&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude_Sonnet-API-D4A017)
![uv](https://img.shields.io/badge/uv-package_manager-DE5FE9)

---

## What It Does

This tool processes phone call recordings and surfaces two things that are hard to do manually at scale: **accurate transcription** and **structured risk identification**. It uses OpenAI's Whisper model for speech-to-text and Anthropic's Claude for analysis, wrapped in a clean Streamlit web interface.

## Features

- **Automatic transcription** of `.mp3`, `.wav`, and `.m4a` files via OpenAI Whisper
- **Large file support** — files over 24 MB are automatically split into overlapping chunks
- **Risk extraction** — identifies Legal, Financial, Operational, Reputational, and Compliance risks with severity ratings (low / medium / high / critical)
- **Sentiment analysis** — overall call sentiment with a numeric score (-1.0 to +1.0) and reasoning
- **Call summary** and key topics extracted automatically
- **Downloadable reports** in JSON and plain text formats

## How It Works

```
Audio file upload
      │
      ▼
OpenAI Whisper API  ──►  Transcript text
                                │
                                ▼
                    Anthropic Claude API  ──►  Structured JSON
                                                    │
                                         ┌──────────┼──────────┐
                                         ▼          ▼          ▼
                                      Summary  Sentiment   Risk Items
```

## Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io) |
| Transcription | [OpenAI Whisper](https://platform.openai.com/docs/guides/speech-to-text) (`whisper-1`) |
| Analysis | [Anthropic Claude](https://www.anthropic.com) (`claude-sonnet-4-6`) |
| Audio processing | [pydub](https://github.com/jiaaro/pydub) + ffmpeg |
| Data validation | [Pydantic v2](https://docs.pydantic.dev) |
| Package management | [uv](https://docs.astral.sh/uv/) |

## Project Structure

```
call_transcription/
├── app.py                          # Streamlit entry point
├── pyproject.toml                  # Project config & dependencies (uv)
├── src/
│   └── call_transcription/
│       ├── transcription.py        # Whisper API + chunking logic
│       ├── analysis.py             # Claude API + Pydantic models
│       └── report.py               # JSON/text report generation
└── .env.example                    # Environment variable template
```

## Setup

### Prerequisites

**ffmpeg** is required for audio processing:

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg
```

### Installation

1. **Clone the repo:**

   ```bash
   git clone https://github.com/scardenasc22/call-transcription.git
   cd call-transcription
   ```

2. **Copy the env template and add your API keys:**

   ```bash
   cp .env.example .env
   ```

   Edit `.env`:
   ```
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   ```

   Get your keys at [platform.openai.com](https://platform.openai.com/api-keys) and [console.anthropic.com](https://console.anthropic.com).

3. **Install dependencies with uv:**

   ```bash
   uv sync
   ```

## Running the App

```bash
uv run streamlit run app.py
```

Opens at `http://localhost:8501`.

## Usage

1. Upload an audio file (`.mp3`, `.wav`, or `.m4a`, up to 200 MB)
2. Click **Transcribe & Analyze**
3. View the transcript alongside the sentiment score, key topics, and risk items
4. Download a JSON or plain-text report

## Notes

- Audio files larger than 24 MB are split into 10-minute overlapping chunks automatically
- The app never stores audio or transcripts — everything is processed in-memory
- API keys are loaded from `.env` and never committed to the repository
