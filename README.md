# WhistleBlower

[![CI](https://github.com/Quantumcluse/whistleblower/actions/workflows/ci.yml/badge.svg)](https://github.com/Quantumcluse/whistleblower/actions/workflows/ci.yml)

A command-line tool that turns speech in audio and video files into text or subtitles, using
[faster-whisper](https://github.com/SYSTRAN/faster-whisper), a fast reimplementation of OpenAI's Whisper.
It runs on your own computer; no audio is uploaded.

## Install

Python 3.9 or newer:

```bash
pip install git+https://github.com/Quantumcluse/whistleblower.git
```

## Use

```bash
whistleblower lecture.mp3                          # print the text
whistleblower interview.m4a -f srt -o subtitles    # write subtitles/interview.srt
whistleblower *.wav -f json -o transcripts -m tiny # several files, smallest model
whistleblower urdu.mp3 --translate                 # English translation of the speech
```

| Option | Meaning |
|---|---|
| `-f`, `--format` | `txt`, `srt`, `vtt` or `json` (segments with start and end in seconds) |
| `-o`, `--output-dir` | Write one file per input instead of printing |
| `-m`, `--model` | `tiny`, `base`, `small` (default), `medium`, `large-v3`, `turbo`, or an English-only `.en` model |
| `-l`, `--language` | Language code such as `en` or `ur`; detected if left out |
| `--device` | `auto`, `cpu` or `cuda` |

The model is downloaded on first use: `tiny` is about 75 MB, `small` about 480 MB. Larger models
are more accurate and slower. Silence is skipped, which reduces text that Whisper sometimes
invents during pauses. Any format FFmpeg reads works, including video files.

## Accuracy

Whisper's accuracy depends on the language, the recording and the model size, and it can still
mishear names and numbers. This project has not measured it. The tests check one clear,
synthesized English sentence with the `tiny.en` model.

## Test

```bash
pip install ".[test]"
python -m pytest
```

The unit tests use a stand-in for the model. To also run a real transcription, point
`WHISTLEBLOWER_SAMPLE` at an English WAV file and list words it must contain in
`WHISTLEBLOWER_EXPECT`. CI does this with a sentence spoken by espeak-ng.
