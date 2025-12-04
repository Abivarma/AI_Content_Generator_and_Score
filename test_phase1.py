import os
from ai_research_swarm.agents.scouts import GitHubScout, ArxivScout, NewsScout
from ai_research_swarm.agents.scoring_agent import ScoringAgent

def test_phase1():
    print("=== Testing Phase 1: Scouts & Selection ===")
    
    # 1. Initialize Scouts
    github_scout = GitHubScout()
    arxiv_scout = ArxivScout()
    news_scout = NewsScout()
    
    # 2. Run Scouts
    print("\n--- Running Scouts ---")
    github_results = github_scout.run()
    print(f"GitHub found: {len(github_results)} items")
    
    arxiv_results = arxiv_scout.run()
    print(f"ArXiv found: {len(arxiv_results)} items")
    
    news_results = news_scout.run()
    print(f"News found: {len(news_results)} items")
    
    # 3. Aggregate
    all_candidates = github_results + arxiv_results + news_results
    print(f"\nTotal Candidates: {len(all_candidates)}")
    
    if not all_candidates:
        print("No candidates found. Check internet connection or APIs.")
        return

    # 4. Score & Select
    print("\n--- Scoring Candidates ---")
    scorer = ScoringAgent()
    top_picks = scorer.run(all_candidates)
    
    print("\n=== Top Picks ===")
    for i, pick in enumerate(top_picks):
        print(f"\nRank {i+1}: {pick.get('title')}")
        print(f"Score: {pick.get('score')}")
        print(f"Reason: {pick.get('selection_reason')}")
        print(f"URL: {pick.get('url')}")

if __name__ == "__main__":
    test_phase1()
