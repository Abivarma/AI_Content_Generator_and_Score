import re
from pathlib import Path

import arxiv
import fitz  # PyMuPDF
import requests

from . import SourceDoc, Figure
from .router import extract_arxiv_id

MAX_BODY_CHARS = 40_000          # keep prompt within budget
MIN_FIGURE_BYTES = 8_000          # skip tiny logos/icons
UA = "story-explainer/1.0 (research; contact via repo)"


def fetch(url: str, assets_dir: Path) -> SourceDoc:
    arxiv_id = extract_arxiv_id(url)
    if not arxiv_id:
        raise ValueError(f"Could not parse an arXiv id from: {url}")

    result = next(arxiv.Client().results(arxiv.Search(id_list=[arxiv_id])))
    title = result.title.strip()
    authors = [a.name for a in result.authors]
    abstract = result.summary.strip()

    assets_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = assets_dir / f"{arxiv_id.replace('/', '_')}.pdf"
    resp = requests.get(result.pdf_url, headers={"User-Agent": UA}, timeout=60)
    resp.raise_for_status()
    pdf_path.write_bytes(resp.content)

    body_text, figures = _parse_pdf(pdf_path, assets_dir)

    markdown = f"# {title}\n\n## Abstract\n{abstract}\n\n## Body\n{body_text}"
    return SourceDoc(
        title=title,
        url=url,
        source_type="arxiv",
        text_markdown=markdown[:MAX_BODY_CHARS],
        authors=authors,
        figures=figures,
        arxiv_id=arxiv_id,
        abstract=abstract,
    )


def _parse_pdf(pdf_path: Path, assets_dir: Path) -> tuple[str, list[Figure]]:
    doc = fitz.open(pdf_path)
    text_parts: list[str] = []
    figures: list[Figure] = []
    seen_xrefs: set[int] = set()
    fig_dir = assets_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    for page_num, page in enumerate(doc, start=1):
        text_parts.append(page.get_text("text"))
        for img in page.get_images(full=True):
            xref = img[0]
            if xref in seen_xrefs:
                continue
            seen_xrefs.add(xref)
            try:
                base = doc.extract_image(xref)
            except Exception:  # noqa: BLE001
                continue
            data = base.get("image", b"")
            if len(data) < MIN_FIGURE_BYTES:
                continue
            ext = base.get("ext", "png")
            out = fig_dir / f"fig_{len(figures) + 1}.{ext}"
            out.write_bytes(data)
            figures.append(Figure(path=str(out), caption=_nearby_caption(page), page=page_num))

    doc.close()
    return "\n".join(text_parts), figures


def _nearby_caption(page) -> str:
    # Best-effort: grab the first "Figure N: ..." line on the page.
    text = page.get_text("text")
    m = re.search(r"(Figure\s+\d+[:.][^\n]{0,160})", text)
    return m.group(1).strip() if m else ""
