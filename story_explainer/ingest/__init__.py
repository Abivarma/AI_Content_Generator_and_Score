from dataclasses import dataclass, field


@dataclass
class Figure:
    path: str
    caption: str = ""
    page: int | None = None


@dataclass
class SourceDoc:
    title: str
    url: str
    source_type: str          # "arxiv" | "medium"
    text_markdown: str
    authors: list[str] = field(default_factory=list)
    figures: list[Figure] = field(default_factory=list)
    arxiv_id: str | None = None
    abstract: str = ""
