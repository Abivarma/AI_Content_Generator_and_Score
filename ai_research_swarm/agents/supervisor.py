from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from ..utils.json_utils import extract_json
import json

class Supervisor(BaseAgent):
    def __init__(self):
        super().__init__("Supervisor")
        self.llm = LLMClient()

    def run(self, blog_post: str) -> dict:
        self.log("Reviewing blog post...")
        
        prompt = f"""
        You are a strict Senior Technical Editor. Review the following blog post against the Rubric.
        
        Blog Post:
        {blog_post[:10000]}
        
        Rubric:
        1. No Fluff: If intro contains "In the ever-evolving landscape," REJECT.
        2. Visuals: If the blog says "[Insert Image Here]" instead of embedding the actual asset, REJECT.
        3. Code: If code is generic (e.g., print("hello")), REJECT. It must be specific PyTorch/JAX code.
        4. Benchmarking: If it claims "better accuracy" without citing a specific percentage or benchmark, REJECT.
        
        Output JSON:
        {{
            "approved": true/false,
            "feedback": "Specific feedback if rejected, or 'LGTM' if approved."
        }}
        
        Output ONLY valid JSON. Do not include any conversational text.
        """
        
        response_text = self.llm.generate_content(prompt)
        
        try:
            review = extract_json(response_text)
            self.log(f"Review complete. Approved: {review.get('approved')}")
            return review
        except ValueError:
            self.log("Failed to parse JSON from LLM response.")
            return {"approved": False, "feedback": "Error parsing review."}
