import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import rep
from .types import ReaderError


def _run_repl() -> int:
    while True:
        try:
            text = input("html-lisfy> ")
        except (EOFError, KeyboardInterrupt):
            return 0

        try:
            if (val := rep.rep(text)) is not None:
                print(val)
        except ReaderError as exc:
            print(f"html-lisfy: {exc}", file=sys.stderr)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="html-lisfy", description="Convert HTML into Lisp-style S-expressions."
    )
    parser.add_argument(
        "input", nargs="?", help="UTF-8 HTML file, or - to read standard input"
    )
    args = parser.parse_args(argv)

    if args.input is None:
        return _run_repl()

    try:
        html = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        expressions = rep.convert_all(html.removeprefix("\ufeff"))
    except (OSError, UnicodeError, ReaderError) as exc:
        print(f"html-lisfy: {exc}", file=sys.stderr)
        return 1

    for expression in expressions:
        print(expression)
    return 0


if __name__ == "__main__":
    sys.exit(main())
