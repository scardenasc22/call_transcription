import io
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pydub import AudioSegment

load_dotenv()

WHISPER_MAX_BYTES = 24 * 1024 * 1024  # 24MB (conservative under the 25MB API limit)
CHUNK_DURATION_MS = 10 * 60 * 1000    # 10 minutes
OVERLAP_MS = 5 * 1000                  # 5 seconds overlap to avoid cutting sentences


def transcribe_audio(file_bytes: bytes, filename: str) -> str:
    """Transcribe audio bytes using OpenAI Whisper API.

    Dispatches to single-shot transcription for files under 24MB,
    or chunked transcription for larger files.
    """
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    if len(file_bytes) <= WHISPER_MAX_BYTES:
        return _transcribe_single(client, file_bytes, filename)
    return _transcribe_chunked(client, file_bytes, filename)


def _transcribe_single(client: OpenAI, file_bytes: bytes, filename: str) -> str:
    file_like = io.BytesIO(file_bytes)
    file_like.name = filename  # SDK uses .name to detect audio format
    response = client.audio.transcriptions.create(
        model="whisper-1",
        file=file_like,
        response_format="text",
    )
    return response


def _transcribe_chunked(client: OpenAI, file_bytes: bytes, filename: str) -> str:
    """Split audio into overlapping 10-minute chunks and transcribe each."""
    ext = Path(filename).suffix.lstrip(".") or "mp3"
    audio = AudioSegment.from_file(io.BytesIO(file_bytes), format=ext)

    chunks = []
    start = 0
    while start < len(audio):
        end = min(start + CHUNK_DURATION_MS, len(audio))
        chunks.append(audio[start:end])
        start += CHUNK_DURATION_MS - OVERLAP_MS

    transcripts = []
    for i, chunk in enumerate(chunks):
        buf = io.BytesIO()
        chunk.export(buf, format="mp3")
        buf.seek(0)
        buf.name = f"chunk_{i}.mp3"
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=buf,
            response_format="text",
        )
        transcripts.append(response.strip())

    return " ".join(transcripts)
