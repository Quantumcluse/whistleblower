"""Command line: whistleblower recording.mp3 --format srt"""

import argparse
import sys
from pathlib import Path

from whistleblower import __version__
from whistleblower.formats import WRITERS
from whistleblower.transcribe import load_model, transcribe

MODELS = ["tiny", "base", "small", "medium", "large-v3", "turbo",
          "tiny.en", "base.en", "small.en", "medium.en"]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="whistleblower", description="Transcribe speech in audio or video files with Whisper."
    )
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("-f", "--format", choices=WRITERS, default="txt")
    parser.add_argument("-o", "--output-dir", type=Path,
                        help="write <name>.<format> files here instead of printing")
    parser.add_argument("-m", "--model", default="small", choices=MODELS)
    parser.add_argument("-l", "--language", help="language code such as en or ur; detected if left out")
    parser.add_argument("--translate", action="store_true", help="translate the speech into English")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"])
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    missing = [str(f) for f in args.files if not f.is_file()]
    if missing:
        print(f"Not found: {', '.join(missing)}", file=sys.stderr)
        return 1

    model = load_model(args.model, args.device)
    failed = 0
    for path in args.files:
        try:
            transcript = transcribe(path, model, args.language, args.translate)
        except Exception as error:  # A broken file should not stop the others.
            print(f"{path}: {error}", file=sys.stderr)
            failed += 1
            continue
        text = WRITERS[args.format](transcript)
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            target = args.output_dir / f"{path.stem}.{args.format}"
            target.write_text(text, encoding="utf-8")
            print(f"{path} -> {target} ({transcript.language}, {transcript.duration:.1f} s)", file=sys.stderr)
        else:
            sys.stdout.write(text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
