import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

load_dotenv()

SYSTEM_PROMPT = """You are a call analysis assistant. Your job is to analyze phone call transcripts \
and return a structured JSON object. You MUST return ONLY valid JSON — no markdown fences, \
no explanation, no prose before or after the JSON.

The JSON object must follow this exact schema:
{
  "summary": "<2-4 sentence plain-English summary of the call>",
  "sentiment": {
    "label": "<positive|neutral|negative>",
    "score": <float between -1.0 (most negative) and 1.0 (most positive)>,
    "reasoning": "<one sentence explaining the score>"
  },
  "risks": [
    {
      "category": "<Legal|Financial|Operational|Reputational|Compliance|Other>",
      "severity": "<low|medium|high|critical>",
      "description": "<one or two sentences describing the risk>",
      "quote": "<verbatim or near-verbatim quote from the transcript that surfaces this risk>"
    }
  ],
  "key_topics": ["<topic1>", "<topic2>"]
}

If no risks are identified, return an empty array for "risks".
Use only the exact label values specified (positive/neutral/negative for sentiment label; \
low/medium/high/critical for severity; Legal/Financial/Operational/Reputational/Compliance/Other \
for category)."""


class Sentiment(BaseModel):
    label: str
    score: float
    reasoning: str


class RiskItem(BaseModel):
    category: str
    severity: str
    description: str
    quote: str


class CallAnalysis(BaseModel):
    summary: str
    sentiment: Sentiment
    risks: list[RiskItem]
    key_topics: list[str]


def analyze_transcript(transcript: str) -> tuple[CallAnalysis | None, str]:
    """Analyze a call transcript with Claude.

    Returns (CallAnalysis, raw_json) on success.
    Returns (None, raw_text) if JSON parsing or Pydantic validation fails.
    """
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Transcript:\n{transcript}",
            }
        ],
    )

    raw = message.content[0].text.strip()

    try:
        data = json.loads(raw)
        analysis = CallAnalysis.model_validate(data)
        return analysis, raw
    except (json.JSONDecodeError, ValidationError):
        return None, raw
