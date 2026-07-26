"""
CLI entry point.

    promptlint prompt.txt
    promptlint --text "Write me a blog post about dogs"
    echo "some prompt" | promptlint -
"""
import argparse
import sys
from .linter import lint


def main() -> None:
    parser = argparse.ArgumentParser(prog="promptlint", description="Lint a prompt for common weaknesses.")
    parser.add_argument("path", nargs="?", help="Path to a prompt text file, or '-' for stdin.")
    parser.add_argument("--text", help="Inline prompt text instead of a file.")
    args = parser.parse_args()

    if args.text:
        prompt_text = args.text
    elif args.path == "-" or (args.path is None and not sys.stdin.isatty()):
        prompt_text = sys.stdin.read()
    elif args.path:
        with open(args.path, "r", encoding="utf-8") as f:
            prompt_text = f.read()
    else:
        parser.print_help()
        sys.exit(1)

    report = lint(prompt_text)
    print(report.to_text())
    sys.exit(0 if report.score >= 70 else 1)


if __name__ == "__main__":
    main()
