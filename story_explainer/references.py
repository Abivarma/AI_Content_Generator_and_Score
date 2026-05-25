"""Auto-fetch real references from Semantic Scholar (free API).

For arXiv papers we pull the paper's own cited references; for blog posts we
search by title. Falls back gracefully (empty list) if the API is unavailable.
"""
import time

import requests

from . import config
from .ingest import SourceDoc

FIELDS = "title,year,authors,externalIds,url,abstract"
MAX_REFS = 8


def fetch_references(doc: SourceDoc) -> list[dict]:
    try:
        if doc.source_type == "arxiv" and doc.arxiv_id:
            refs = _arxiv_references(doc.arxiv_id)
        else:
            refs = _search_references(doc.title)
    except Exception as e:  # noqa: BLE001
        print(f"[REF] Semantic Scholar unavailable ({e}); continuing without references.")
        return []
    return refs[:MAX_REFS]


def _get(url: str, params: dict) -> dict:
    # Light retry for the unauthenticated rate limit (HTTP 429).
    for attempt in range(3):
        r = requests.get(url, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(2 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("rate limited")


def _arxiv_references(arxiv_id: str) -> list[dict]:
    data = _get(
        f"{config.SEMANTIC_SCHOLAR_BASE}/paper/arXiv:{arxiv_id}/references",
        {"fields": FIELDS, "limit": 50},
    )
    items = [d.get("citedPaper") for d in data.get("data", []) if d.get("citedPaper")]
    # Prefer references that actually have an abstract (more useful to cite).
    items.sort(key=lambda p: (p.get("abstract") is None, -(p.get("year") or 0)))
    return [_normalize(p) for p in items if p.get("title")]


def _search_references(title: str) -> list[dict]:
    data = _get(
        f"{config.SEMANTIC_SCHOLAR_BASE}/paper/search",
        {"query": title, "fields": FIELDS, "limit": MAX_REFS},
    )
    return [_normalize(p) for p in data.get("data", []) if p.get("title")]


def _normalize(p: dict) -> dict:
    authors = [a.get("name") for a in (p.get("authors") or []) if a.get("name")]
    ext = p.get("externalIds") or {}
    url = p.get("url")
    if not url and ext.get("ArXiv"):
        url = f"https://arxiv.org/abs/{ext['ArXiv']}"
    if not url and ext.get("DOI"):
        url = f"https://doi.org/{ext['DOI']}"
    return {
        "title": p.get("title"),
        "authors": authors[:4],
        "year": p.get("year"),
        "url": url,
    }
