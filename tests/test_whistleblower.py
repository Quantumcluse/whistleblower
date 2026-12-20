import json
from types import SimpleNamespace

import pytest

from whistleblower import __main__ as cli
from whistleblower.formats import Segment, Transcript, timestamp, to_json, to_srt, to_txt, to_vtt
from whistleblower.transcribe import transcribe

TRANSCRIPT = Transcript("en", 75.5, [Segment(0.0, 2.5, "Hello."), Segment(61.25, 75.5, "Goodbye.")])


class FakeModel:
    """Stands in for faster-whisper, which would need a model download."""

    def __init__(self, segments, duration=5.0):
        self.segments, self.duration, self.calls = segments, duration, []

    def transcribe(self, path, **options):
        self.calls.append(options)
        segments = (SimpleNamespace(start=s, end=e, text=t) for s, e, t in self.segments)
        return segments, SimpleNamespace(language="en", duration=self.duration)


@pytest.mark.parametrize("seconds, expected", [
    (0, "00:00:00,000"), (61.25, "00:01:01,250"), (3725.0004, "01:02:05,000"), (-1, "00:00:00,000"),
])
def test_timestamp(seconds, expected):
    assert timestamp(seconds) == expected


def test_formats():
    assert to_txt(TRANSCRIPT) == "Hello.\nGoodbye.\n"
    assert to_srt(TRANSCRIPT) == (
        "1\n00:00:00,000 --> 00:00:02,500\nHello.\n\n"
        "2\n00:01:01,250 --> 00:01:15,500\nGoodbye.\n"
    )
    assert to_vtt(TRANSCRIPT).startswith("WEBVTT\n\n00:00:00.000 --> 00:00:02.500\nHello.\n")
    assert json.loads(to_json(TRANSCRIPT))["segments"][1] == {"start": 61.25, "end": 75.5, "text": "Goodbye."}


def test_times_stay_inside_the_audio_and_empty_segments_are_dropped(tmp_path):
    audio = tmp_path / "a.wav"
    audio.write_bytes(b"")
    model = FakeModel([(0.0, 10.0, " Hi there. "), (4.0, 4.5, "  ")], duration=5.85)
    result = transcribe(audio, model, language="en", translate=True)
    assert result.segments == [Segment(0.0, 5.85, "Hi there.")]
    assert model.calls[0]["language"] == "en" and model.calls[0]["task"] == "translate"


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        transcribe(tmp_path / "none.wav", FakeModel([]))


def test_command_line(tmp_path, monkeypatch, capsys):
    good, bad = tmp_path / "talk.mp3", tmp_path / "broken.mp3"
    good.write_bytes(b"x")
    bad.write_bytes(b"x")
    model = FakeModel([(0.0, 1.0, "Hello.")])
    original = model.transcribe

    def transcribe_or_fail(path, **options):
        if path.endswith("broken.mp3"):
            raise ValueError("cannot decode")
        return original(path, **options)

    model.transcribe = transcribe_or_fail
    monkeypatch.setattr(cli, "load_model", lambda size, device: model)

    assert cli.main([str(good), "-f", "srt", "-o", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "talk.srt").read_text(encoding="utf-8").startswith("1\n00:00:00,000")

    assert cli.main([str(good), str(bad)]) == 1
    captured = capsys.readouterr()
    assert captured.out == "Hello.\n" and "cannot decode" in captured.err

    assert cli.main([str(tmp_path / "none.wav")]) == 1
    assert "Not found" in capsys.readouterr().err
