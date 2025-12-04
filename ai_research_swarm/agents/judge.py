from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from typing import Dict, Any

class JudgeAgent(BaseAgent):
    def __init__(self, persona: str = "Academic"):
        super().__init__(f"JudgeAgent_{persona}")
        self.persona = persona
        self.llm = LLMClient()

    def run(self, content: Dict[str, Any]) -> str:
        self.log(f"Critiquing content as {self.persona}...")
        
        blog_text = content.get("blog_content", "")
        
        if self.persona == "Academic":
            prompt = f"""
            You are a Strict Academic Reviewer. Critique the following blog post for technical accuracy, citation quality, and logical flow.
            
            Blog Post:
            {blog_text[:4000]}... (truncated)
            
            Identify 3 critical issues or confirm it is "PASS".
            """
        else: # Viral
            prompt = f"""
            You are a Viral Content Strategist. Critique the following blog post for engagement, hook quality, and readability.
            
            Blog Post:
            {blog_text[:4000]}... (truncated)
            
            Identify 3 areas to improve engagement or confirm it is "PASS".
            """
            
        return self.llm.generate_content(prompt)
