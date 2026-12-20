"""Transcribes a real recording with the tiny model. Set WHISTLEBLOWER_SAMPLE to a WAV file to run it."""

import os
from pathlib import Path

import pytest

SAMPLE = os.environ.get("WHISTLEBLOWER_SAMPLE")


@pytest.mark.skipif(not SAMPLE, reason="set WHISTLEBLOWER_SAMPLE to an English recording")
def test_real_transcription():
    from whistleblower.transcribe import load_model, transcribe

    expected = os.environ.get("WHISTLEBLOWER_EXPECT", "").lower()
    result = transcribe(Path(SAMPLE), load_model("tiny.en", "cpu"))
    text = " ".join(s.text for s in result.segments).lower()
    assert result.segments and result.segments[-1].end <= result.duration
    assert all(word in text for word in expected.split())
