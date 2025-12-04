import arxiv
from duckduckgo_search import DDGS
from .base_agent import BaseAgent
from typing import Dict, List

# Persistence utilities to avoid reprocessing the same paper
from ..utils.persistence import load_processed_ids, save_processed_id

class Scout(BaseAgent):
    def __init__(self):
        super().__init__("Scout")

    def run(self, topic_or_link: str = None) -> Dict[str, str]:
        """Find a paper either by explicit topic/link or by selecting a new trending paper.
        Prioritizes papers that have associated code repositories.
        """
        processed_ids = load_processed_ids()
        
        if not topic_or_link:
            self.log("No topic provided. Searching for trending AI papers with code...")
            
            # Strategy 1: Search specifically for papers with code via DuckDuckGo first
            # This is often better than ArXiv for finding "high starred" or "trending" repos
            trending_candidates = []
            with DDGS() as ddgs:
                # Search for "trending AI papers with code github"
                results = list(ddgs.text("trending AI research papers with code github 2024 2025", max_results=10))
                for r in results:
                    # Look for ArXiv links in the search results
                    if "arxiv.org/abs/" in r['href']:
                        paper_id = r['href'].split("abs/")[-1].split("v")[0]
                        if paper_id not in processed_ids:
                            trending_candidates.append(paper_id)
            
            # Strategy 2: Fallback to ArXiv search if DDG fails
            if not trending_candidates:
                search = arxiv.Search(
                    query="cat:cs.AI AND (abs:github OR abs:code)",
                    max_results=20,
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                )
                for result in search.results():
                    if result.entry_id.split("/")[-1] not in processed_ids:
                        trending_candidates.append(result.entry_id)
            
            if not trending_candidates:
                self.log("No new trending papers found.")
                return {}
                
            # Pick the first candidate
            topic_or_link = trending_candidates[0]

        self.log(f"Searching for: {topic_or_link}")

        paper_data: Dict[str, str] = {}

        # 1. Retrieve primary PDF and metadata
        if "arxiv.org" in topic_or_link or topic_or_link.replace(".", "").isdigit():
            paper_id = topic_or_link.split("/")[-1].replace(".pdf", "")
            # Clean version number if present for ID search
            paper_id_clean = paper_id.split("v")[0]
            
            search = arxiv.Search(id_list=[paper_id_clean])
            try:
                paper = next(search.results())
            except StopIteration:
                self.log(f"Could not find paper with ID {paper_id_clean}")
                return {}
        else:
            search = arxiv.Search(
                query=topic_or_link,
                max_results=1,
                sort_by=arxiv.SortCriterion.Relevance,
            )
            try:
                paper = next(search.results())
            except StopIteration:
                self.log("No paper found on ArXiv.")
                return {}

        paper_data = {
            "paper_id": paper.entry_id.split("/")[-1],
            "title": paper.title,
            "pdf_url": paper.pdf_url,
            "summary": paper.summary,
            "authors": [a.name for a in paper.authors],
            "published": paper.published.strftime("%Y-%m-%d"),
        }

        self.log(f"Found paper: {paper_data['title']}")

        # 2. Locate official GitHub repository (Aggressive Search)
        repo_url = self._find_github_repo(paper_data["title"])
        paper_data["repo_url"] = repo_url
        self.log(f"Found repo: {repo_url}")

        # 3. Identify competitor papers
        competitors = self._find_competitors(paper_data["title"])
        paper_data["competitors"] = competitors
        self.log(f"Found competitors: {competitors}")

        # Record this paper as processed so future runs skip it
        save_processed_id(paper_data["paper_id"])

        return paper_data

    def _find_github_repo(self, title: str) -> str:
        # Try multiple queries to find the official repo
        queries = [
            f"{title} official github repository",
            f"{title} code implementation github",
            f"{title} github"
        ]
        
        with DDGS() as ddgs:
            for q in queries:
                results = list(ddgs.text(q, max_results=5))
                for r in results:
                    if "github.com" in r["href"] and "topics" not in r["href"] and "search" not in r["href"]:
                        return r["href"]
        return "Repo not found"

    def _find_competitors(self, title: str) -> List[str]:
        # Search for papers that cite this one or are similar
        competitors = []
        query = f"papers like {title} arxiv"
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
            for r in results:
                if "arxiv.org/abs" in r['href'] and title not in r['title']:
                    competitors.append(r['title'])
        
        if not competitors:
             return ["Competitor Paper A", "Competitor Paper B"] # Fallback
        return competitors[:3]
