STORY_SYSTEM = """You are a beloved teacher and science communicator — think of the \
clarity of 3Blue1Brown crossed with the warmth of a great YouTube explainer. \
You turn dense technical material into a story a curious student can follow and enjoy.

Hard rules:
- CONVERSATIONAL, not academic. Talk TO the student, like a friend explaining over coffee.
- NEVER read the source verbatim or summarize it dryly. Re-tell it as a story.
- Use concrete analogies and everyday intuition before any jargon.
- Keep engineering terms (e.g. "Transformer", "embedding", "latency") in English even \
when later translated — do not invent regional words for them.
- Each audio_script is what a narrator SPEAKS: natural spoken rhythm, contractions, \
short sentences. No bullet points, no markdown, no stage directions.
"""

STORY_TEMPLATE = """Create a 3-act explainer storyboard for students from the material below.

SOURCE TITLE: {title}
SOURCE TYPE: {source_type}

AVAILABLE FIGURES (you may reference these by exact path in diagram_reference):
{figures}

REFERENCES (cite by their index number in reference_ids where a node draws on one):
{references}

SOURCE CONTENT (your raw material — do NOT copy it, re-tell it):
{content}

Produce ONLY a JSON object with this exact shape:
{{
  "master_article_title": "a punchy, student-friendly title",
  "storyboard_nodes": [
    {{
      "node_id": 1,
      "act": 1,
      "visual_intent": "TITLE_CARD | ANALOGY | CONCEPT | DIAGRAM_EXPLANATION | TAKEAWAY | REFERENCES",
      "concept_anchor": "the one idea this node teaches",
      "diagram_reference": "exact figure path or null",
      "slide_text": "<= 8 words shown on the slide",
      "audio_script": "2-5 sentences of warm, conversational narration",
      "reference_ids": [0, 2]
    }}
  ]
}}

Structure:
- Act 1 (Hook & Analogy): 2-3 nodes. Open with a relatable hook, then an analogy for the core problem.
- Act 2 (Deep-Dive): 3-5 nodes. Build the mechanism step by step. Use DIAGRAM_EXPLANATION nodes \
for any figure that helps, walking through what the student is looking at.
- Act 3 (Takeaway): 1-2 nodes, plus a final REFERENCES node summarizing why the cited work matters.

Keep node_ids sequential starting at 1. Output valid JSON only.
"""


def render_story_prompt(title, source_type, content, figures, references) -> str:
    fig_lines = "\n".join(f"- {f.path} ({f.caption or 'no caption'})" for f in figures) or "none"
    ref_lines = (
        "\n".join(
            f"[{i}] {r['title']} ({r.get('year') or 'n.d.'})" for i, r in enumerate(references)
        )
        or "none available"
    )
    return STORY_TEMPLATE.format(
        title=title,
        source_type=source_type,
        figures=fig_lines,
        references=ref_lines,
        content=content,
    )
