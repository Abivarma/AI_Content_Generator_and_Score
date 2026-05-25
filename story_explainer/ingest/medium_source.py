from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from markdownify import markdownify

from . import SourceDoc, Figure

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)
MAX_BODY_CHARS = 40_000
MIN_FIGURE_BYTES = 8_000


def fetch(url: str, assets_dir: Path) -> SourceDoc:
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    title = _meta(soup, "og:title") or (soup.title.string.strip() if soup.title else "Untitled")
    author = _meta(soup, "author")

    article = soup.find("article") or soup.body
    if article is None:
        raise ValueError("Could not locate article content in the page.")

    figures = _download_images(article, url, assets_dir)

    markdown = markdownify(str(article), heading_style="ATX").strip()
    if len(markdown) < 200:
        raise ValueError(
            "Extracted very little text — the post may be paywalled or JS-rendered. "
            "Try a public/friend-link URL."
        )

    return SourceDoc(
        title=title,
        url=url,
        source_type="medium",
        text_markdown=markdown[:MAX_BODY_CHARS],
        authors=[author] if author else [],
        figures=figures,
        abstract="",
    )


def _download_images(article, base_url: str, assets_dir: Path) -> list[Figure]:
    fig_dir = assets_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    figures: list[Figure] = []
    for img in article.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue
        src = urljoin(base_url, src)
        try:
            data = requests.get(src, headers={"User-Agent": UA}, timeout=30).content
        except Exception:  # noqa: BLE001
            continue
        if len(data) < MIN_FIGURE_BYTES:
            continue
        out = fig_dir / f"fig_{len(figures) + 1}.jpg"
        out.write_bytes(data)
        caption = (img.get("alt") or "").strip()
        figures.append(Figure(path=str(out), caption=caption))
    return figures


def _meta(soup: BeautifulSoup, key: str) -> str | None:
    tag = soup.find("meta", property=key) or soup.find("meta", attrs={"name": key})
    return tag.get("content", "").strip() if tag and tag.get("content") else None
