from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from ..utils.json_utils import extract_json
from typing import Dict, Any

class EditorAgent(BaseAgent):
    def __init__(self):
        super().__init__("EditorAgent")
        self.llm = LLMClient()

    def run(self, item: Dict[str, Any]) -> Dict[str, Any]:
        self.log(f"Creating content plan for: {item.get('title')}")
        
        prompt = f"""
        You are the Editor-in-Chief of a world-class AI Engineering Blog.
        Your goal is to plan a "Deep Dissection" article for the following topic:
        
        Title: {item.get('title')}
        Description: {item.get('description')}
        Source: {item.get('source')}
        
        Create a Content Plan in JSON format with the following fields:
        1. "layman_hook": A 3-5 sentence "Cover Story" introduction that explains WHY this matters to a non-expert.
        2. "technical_angle": What specific technical details should we focus on? (e.g., "The attention mechanism optimization", "The new loss function").
        3. "target_audience": Who is this for? (e.g., "ML Engineers", "Data Scientists").
        4. "comparison_strategy": Which famous models/papers should we compare this to? (e.g., "Compare with Llama 3", "Contrast with BERT").
        5. "structure": A list of section titles for the blog post.
        
        Output ONLY valid JSON.
        """
        
        response = self.llm.generate_content(prompt)
        try:
            plan = extract_json(response)
            self.log("Content plan created.")
            return plan
        except Exception as e:
            self.log(f"Error creating content plan: {e}")
            return {}
