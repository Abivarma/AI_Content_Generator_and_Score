"""CLI entry for Story Explainer Phase A.

Usage:
    python run_story.py <medium-or-arxiv-url> [--lang en]
"""
import argparse
import sys

from story_explainer import config
from story_explainer.pipeline import run


def main():
    parser = argparse.ArgumentParser(description="Turn a blog/paper URL into a student storyboard.")
    parser.add_argument("url", help="Medium blog URL or arXiv paper URL")
    parser.add_argument("--lang", default=config.DEFAULT_LANGUAGE,
                        choices=config.TARGET_LANGUAGES, help="output language (Phase A: en)")
    args = parser.parse_args()

    try:
        out_dir = run(args.url, language=args.lang)
    except Exception as e:  # noqa: BLE001
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"\nOpen: {out_dir}/storyboard.json")


if __name__ == "__main__":
    main()
