"""Phase A orchestrator: URL -> story + references, saved to disk."""
import json
import re
from dataclasses import asdict
from pathlib import Path

from . import config
from .ingest import router, arxiv_source, medium_source
from .llm import LLMClient
from .prompts import render_story_prompt
from .references import fetch_references
from .schema import validate_storyboard, SchemaError


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "untitled"


def ingest(url: str, assets_dir: Path):
    source_type = router.detect_source(url)
    print(f"[INGEST] detected source: {source_type}")
    module = arxiv_source if source_type == "arxiv" else medium_source
    doc = module.fetch(url, assets_dir)
    print(f"[PARSE SUCCESS] '{doc.title}' -> {len(doc.text_markdown)} chars, "
          f"{len(doc.figures)} figure(s)")
    return doc


def run(url: str, language: str = config.DEFAULT_LANGUAGE) -> Path:
    out_dir = config.OUTPUT_ROOT / _slugify(url.split("/")[-1] or "story")
    assets_dir = out_dir / "assets"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Ingest
    doc = ingest(url, assets_dir)

    # 2. References (real, auto-fetched)
    references = fetch_references(doc)
    print(f"[REF] {len(references)} reference(s) attached")

    # 3. Story generation
    llm = LLMClient()
    prompt = render_story_prompt(
        doc.title, doc.source_type, doc.text_markdown, doc.figures, references
    )
    storyboard = llm.complete_json(prompt)

    # 4. Validate against schema
    try:
        validate_storyboard(storyboard, num_references=len(references))
        print(f"[SCHEMA OK] {len(storyboard['storyboard_nodes'])} node(s) across 3 acts")
    except SchemaError as e:
        print(f"[SCHEMA FAIL] {e}")
        (out_dir / "storyboard_invalid.json").write_text(json.dumps(storyboard, indent=2))
        raise

    # 5. Persist everything
    storyboard["language"] = language
    storyboard["source_url"] = url
    storyboard["references"] = references

    (out_dir / "source.md").write_text(doc.text_markdown, encoding="utf-8")
    (out_dir / "references.json").write_text(json.dumps(references, indent=2), encoding="utf-8")
    (out_dir / "storyboard.json").write_text(
        json.dumps(storyboard, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (out_dir / "source_meta.json").write_text(
        json.dumps({**asdict(doc), "text_markdown": f"<{len(doc.text_markdown)} chars in source.md>"},
                   indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[DONE] artifacts written to {out_dir}/")
    return out_dir
