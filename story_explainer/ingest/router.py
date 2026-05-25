import re
from urllib.parse import urlparse


def detect_source(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if "arxiv.org" in host:
        return "arxiv"
    if "medium.com" in host:
        return "medium"
    # Medium custom domains are common; treat unknown hosts as medium-style blogs.
    return "medium"


def extract_arxiv_id(url: str) -> str | None:
    # Handles /abs/2401.12345, /pdf/2401.12345v2, and old-style cs.AI/0601001 ids.
    m = re.search(r"arxiv\.org/(?:abs|pdf)/([^\s?#]+)", url)
    if not m:
        return None
    raw = m.group(1)
    raw = raw.replace(".pdf", "")
    raw = re.sub(r"v\d+$", "", raw)
    return raw
