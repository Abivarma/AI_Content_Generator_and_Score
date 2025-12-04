from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient

class Author(BaseAgent):
    def __init__(self):
        super().__init__("Author")
        self.llm = LLMClient()

    def run(self, data: dict) -> str:
        paper_data = data.get('paper_data', {})
        analysis = data.get('analysis', {})
        assets = data.get('assets', {})
        
        self.log(f"Drafting blog post for: {paper_data.get('title')}")
        
        prompt = f"""
        You are a World-Class Technical Content Developer. Your goal is to write a masterpiece technical blog post that takes the reader from "Theory to Hands-on".
        
        Reference Style: Deep, authoritative, yet accessible (like a top-tier Medium or Distill.pub article).
        
        Paper Title: {paper_data['title']}
        Analysis: {analysis}
        Assets: {assets}
        Repo URL: {paper_data.get('repo_url')}

        **CRITICAL INSTRUCTIONS FOR SECTIONS:**
        1. **Code Deep Dive**: Include this section ONLY if `code_snippet` contains actual code (not "No code available" or "Repo not found"). If no code is available, OMIT THIS ENTIRE SECTION. Do not write "Code not available".
        2. **GitHub Repo Reference**: Include the GitHub link in References ONLY if it is a valid URL. If it is "N/A" or "Repo not found", OMIT it.

        **Blog Structure (Use Markdown):**

        # [Engaging Title: e.g., "From Theory to Hands-on: Understanding [Paper Topic]"]

        ### The Hook
        Start with a "Why this matters" hook. Use a concrete example or analogy (ELI5) to explain the problem.

        ### Core Innovation
        Explain the "Technical_Novelty" in depth. What makes this different from previous approaches?

        ### Mathematical Foundations
        Explain the key math or loss functions. Use the "Mathematical_Foundations" from the analysis.

        ### Algorithm Walkthrough
        Describe the "Algorithm_Steps" clearly.

        ### Code Deep Dive (CONDITIONAL)
        *Only include if code is available. Walk through the implementation.*
        *Explain HOW the code implements the math/algorithm above.*

        ### Experiments & Results
        Summarize the "Experiments" and "Results".
        Embed the performance table: ![Performance Table]({assets.get('performance_table')})

        ### Comparison to SOTA
        Compare specifically with: {', '.join(paper_data.get('competitors', []))}.
        Highlight quantitative differences.

        ### Conclusion & Future Work
        Summarize the impact and potential future directions.

        ### References
        [1] {paper_data['title']} (ArXiv: {paper_data['paper_id']})
        [2] GitHub Repo: {paper_data.get('repo_url')} (CONDITIONAL - Omit if N/A)
        """
        
        blog_post = self.llm.generate_content(prompt)
        self.log("Blog post drafted.")
        return blog_post
