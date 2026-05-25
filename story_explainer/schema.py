"""Storyboard schema + validation.

Extends the PRD base schema with the fields Phase A needs:
conversational `audio_script`, short `slide_text`, and `reference_ids`
linking each node to the auto-fetched reference list.
"""

VALID_VISUAL_INTENTS = {
    "TITLE_CARD", "ANALOGY", "CONCEPT", "DIAGRAM_EXPLANATION", "TAKEAWAY", "REFERENCES",
}
VALID_ACTS = {1, 2, 3}


class SchemaError(ValueError):
    pass


def validate_storyboard(data: dict, num_references: int = 0) -> dict:
    """Validate and lightly normalize a storyboard dict. Raises SchemaError."""
    if not isinstance(data, dict):
        raise SchemaError("storyboard must be an object")

    title = data.get("master_article_title")
    if not isinstance(title, str) or not title.strip():
        raise SchemaError("master_article_title is required")

    nodes = data.get("storyboard_nodes")
    if not isinstance(nodes, list) or not nodes:
        raise SchemaError("storyboard_nodes must be a non-empty list")

    seen_ids = set()
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            raise SchemaError(f"node {i} must be an object")

        nid = node.get("node_id")
        if not isinstance(nid, int):
            raise SchemaError(f"node {i}: node_id must be an int")
        if nid in seen_ids:
            raise SchemaError(f"duplicate node_id {nid}")
        seen_ids.add(nid)

        if node.get("act") not in VALID_ACTS:
            raise SchemaError(f"node {nid}: act must be 1, 2 or 3")

        intent = node.get("visual_intent")
        if intent not in VALID_VISUAL_INTENTS:
            raise SchemaError(f"node {nid}: invalid visual_intent {intent!r}")

        if not isinstance(node.get("concept_anchor"), str) or not node["concept_anchor"].strip():
            raise SchemaError(f"node {nid}: concept_anchor is required")

        if not isinstance(node.get("audio_script"), str) or not node["audio_script"].strip():
            raise SchemaError(f"node {nid}: audio_script is required")

        # Normalize optional fields.
        node.setdefault("slide_text", node["concept_anchor"])
        node.setdefault("diagram_reference", None)
        ref_ids = node.setdefault("reference_ids", [])
        if not isinstance(ref_ids, list):
            raise SchemaError(f"node {nid}: reference_ids must be a list")
        for r in ref_ids:
            if not isinstance(r, int) or r < 0 or (num_references and r >= num_references):
                raise SchemaError(f"node {nid}: reference_id {r} out of range")

    # Must span all three acts to honor the 3-act structure.
    acts_present = {n["act"] for n in nodes}
    if acts_present != VALID_ACTS:
        raise SchemaError(f"storyboard must cover acts 1, 2 and 3 (got {sorted(acts_present)})")

    return data
