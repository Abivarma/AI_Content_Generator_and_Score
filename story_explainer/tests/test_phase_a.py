"""Lightweight, network-free checks for Phase A logic."""
import json

from story_explainer.ingest.router import detect_source, extract_arxiv_id
from story_explainer.llm import _extract_json
from story_explainer.schema import validate_storyboard, SchemaError


def test_router_detects_sources():
    assert detect_source("https://arxiv.org/abs/1706.03762") == "arxiv"
    assert detect_source("https://arxiv.org/pdf/2401.00001v2") == "arxiv"
    assert detect_source("https://medium.com/@user/post-abc") == "medium"
    assert detect_source("https://customblog.dev/post") == "medium"


def test_extract_arxiv_id_strips_version_and_ext():
    assert extract_arxiv_id("https://arxiv.org/abs/1706.03762") == "1706.03762"
    assert extract_arxiv_id("https://arxiv.org/pdf/2401.12345v3.pdf") == "2401.12345"
    assert extract_arxiv_id("https://medium.com/x") is None


def test_extract_json_from_fenced_block():
    raw = "```json\n{\"a\": 1}\n```"
    assert _extract_json(raw) == {"a": 1}


def _valid_storyboard():
    return {
        "master_article_title": "T",
        "storyboard_nodes": [
            {"node_id": 1, "act": 1, "visual_intent": "TITLE_CARD",
             "concept_anchor": "hook", "audio_script": "Hi there."},
            {"node_id": 2, "act": 2, "visual_intent": "CONCEPT",
             "concept_anchor": "core", "audio_script": "Here's how.", "reference_ids": [0]},
            {"node_id": 3, "act": 3, "visual_intent": "TAKEAWAY",
             "concept_anchor": "end", "audio_script": "Remember this."},
        ],
    }


def test_valid_storyboard_passes():
    validate_storyboard(_valid_storyboard(), num_references=1)


def test_missing_act_fails():
    sb = _valid_storyboard()
    sb["storyboard_nodes"] = sb["storyboard_nodes"][:2]  # drops act 3
    try:
        validate_storyboard(sb)
        assert False, "expected SchemaError"
    except SchemaError:
        pass


def test_reference_id_out_of_range_fails():
    sb = _valid_storyboard()
    sb["storyboard_nodes"][1]["reference_ids"] = [5]
    try:
        validate_storyboard(sb, num_references=1)
        assert False, "expected SchemaError"
    except SchemaError:
        pass


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("all tests passed")
