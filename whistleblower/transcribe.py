"""Runs faster-whisper, a fast reimplementation of OpenAI's Whisper."""

from pathlib import Path
from typing import Any, Optional

from whistleblower.formats import Segment, Transcript


def load_model(size: str = "small", device: str = "auto") -> Any:
    """Loads a Whisper model, downloading it on first use (tiny is 75 MB, small 480 MB)."""
    from faster_whisper import WhisperModel  # Imported here because it loads slowly.

    compute_type = "int8" if device == "cpu" else "default"
    return WhisperModel(size, device=device, compute_type=compute_type)


def transcribe(path: Path, model: Any, language: Optional[str] = None, translate: bool = False) -> Transcript:
    """Transcribes a file that FFmpeg can read. Without a language, Whisper detects it."""
    if not Path(path).is_file():
        raise FileNotFoundError(f"No such file: {path}")
    segments, info = model.transcribe(
        str(path),
        language=language,
        task="translate" if translate else "transcribe",
        vad_filter=True,  # skips silence, which reduces invented text
    )
    duration = float(info.duration)
    result = []
    for segment in segments:
        text = segment.text.strip()
        if text:
            # Whisper sometimes reports times past the end of the audio.
            start = min(float(segment.start), duration)
            result.append(Segment(start, min(max(float(segment.end), start), duration), text))
    return Transcript(info.language, duration, result)
