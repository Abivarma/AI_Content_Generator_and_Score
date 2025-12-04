import os
import requests
import arxiv
from typing import List, Dict, Any
from duckduckgo_search import DDGS
from .base_agent import BaseAgent
import datetime
import time

class BaseScout(BaseAgent):
    """Base class for all Scout agents."""
    def __init__(self, name: str):
        super().__init__(name=name)

    def run(self) -> List[Dict[str, Any]]:
        raise NotImplementedError

class GitHubScout(BaseScout):
    """Scout for finding recent AI repositories on GitHub (last 30 days)."""
    def __init__(self):
        super().__init__(name="GitHubScout")

    def run(self) -> List[Dict[str, Any]]:
        print(f"[{self.name}] Searching GitHub for recent AI repositories (last 30 days)...")
        results = []
        thirty_days_ago = (datetime.datetime.utcnow() - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
        query = f"topic:ai created:>{thirty_days_ago}"
        url = f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=10"
        try:
            resp = requests.get(url, headers={"Accept": "application/vnd.github.v3+json"})
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get('items', []):
                    results.append({
                        "title": item.get('full_name'),
                        "url": item.get('html_url'),
                        "source": "GitHub",
                        "type": "repository",
                        "description": item.get('description', ''),
                        "created_at": item.get('created_at')
                    })
            else:
                print(f"[{self.name}] GitHub API error: {resp.status_code}")
        except Exception as e:
            print(f"[{self.name}] Error querying GitHub: {e}")
        return results

class ArxivScout(BaseScout):
    """Scout for finding recent AI papers on ArXiv (last 10 days)."""
    def __init__(self):
        super().__init__(name="ArxivScout")

    def run(self) -> List[Dict[str, Any]]:
        print(f"[{self.name}] Searching ArXiv for AI papers from last 10 days...")
        results = []
        ten_days_ago = datetime.datetime.utcnow() - datetime.timedelta(days=10)
        try:
            search = arxiv.Search(
                query="cat:cs.AI OR cat:cs.LG",
                max_results=20,
                sort_by=arxiv.SortCriterion.SubmittedDate
            )
            for result in search.results():
                if result.published >= ten_days_ago:
                    results.append({
                        "title": result.title,
                        "url": result.pdf_url,
                        "source": "ArXiv",
                        "type": "paper",
                        "description": result.summary,
                        "date": result.published.strftime("%Y-%m-%d")
                    })
        except Exception as e:
            print(f"[{self.name}] Error searching ArXiv: {e}")
        return results

class NewsScout(BaseScout):
    """Scout for finding recent AI news via HackerNews (last 10 days)."""
    def __init__(self):
        super().__init__(name="NewsScout")

    def run(self) -> List[Dict[str, Any]]:
        print(f"[{self.name}] Searching HackerNews for AI news from last 10 days...")
        results = []
        ten_days_ago_ts = int(time.time() - 10 * 24 * 60 * 60)
        try:
            top_stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = requests.get(top_stories_url)
            story_ids = response.json()[:100]
            for sid in story_ids:
                item_url = f"https://hacker-news.firebaseio.com/v0/item/{sid}.json"
                item_resp = requests.get(item_url)
                item = item_resp.json()
                if not item:
                    continue
                if item.get('time', 0) < ten_days_ago_ts:
                    continue
                title = item.get('title', '')
                url = item.get('url', '')
                keywords = ['AI', 'LLM', 'GPT', 'Machine Learning', 'Neural', 'Diffusion', 'Transformer', 'DeepMind', 'OpenAI']
                if any(k.lower() in title.lower() for k in keywords):
                    results.append({
                        "title": title,
                        "url": url if url else f"https://news.ycombinator.com/item?id={sid}",
                        "source": "HackerNews",
                        "type": "news",
                        "description": f"HackerNews discussion: {item.get('score', 0)} points",
                        "timestamp": item.get('time')
                    })
                    if len(results) >= 5:
                        break
        except Exception as e:
            print(f"[{self.name}] Error searching HackerNews: {e}")
        return results

class XScout(BaseScout):
    """Scout for AI news from X.com (formerly Twitter)."""
    def __init__(self):
        super().__init__(name="XScout")

    def run(self) -> List[Dict[str, Any]]:
        print(f"[{self.name}] Searching X.com for recent AI news (last 10 days)...")
        results = []
        # Use DuckDuckGo limited to x.com
        query = "site:x.com AI"
        try:
            with DDGS() as ddgs:
                ddg_results = list(ddgs.text(query, max_results=10))
                for r in ddg_results:
                    url = r.get('href', '')
                    if "x.com" in url:
                        results.append({
                            "title": r.get('title', 'X.com post'),
                            "url": url,
                            "source": "X.com",
                            "type": "news",
                            "description": r.get('body', '')
                        })
        except Exception as e:
            print(f"[{self.name}] Error searching X.com: {e}")
        return results
