from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from ..utils.json_utils import extract_json
from typing import List, Dict, Any

class ScoringAgent(BaseAgent):
    def __init__(self):
        super().__init__("ScoringAgent")
        self.llm = LLMClient()

    def run(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.log(f"Scoring {len(candidates)} candidates...")
        
        if not candidates:
            return []

        # Prepare candidates for LLM
        candidates_str = ""
        for i, c in enumerate(candidates):
            candidates_str += f"Item {i}:\nTitle: {c.get('title')}\nURL: {c.get('url')}\nDescription: {c.get('description')}\nSource: {c.get('source')}\n\n"

        prompt = f"""
        You are an Expert AI Editor. Your job is to select the Top 2 most impactful AI topics for a technical blog from the list below.
        
        Rubric (0-100):
        - Impact/Novelty (30): Is this a breakthrough?
        - Technical Depth (30): Is there enough substance for a deep dissection?
        - Viral Potential (20): Will people click?
        - Relevance (20): Is it about AI Engineering/LLMs/Agents?

        Candidates:
        {candidates_str}

        Output ONLY valid JSON in this format:
        {{
            "scores": [
                {{
                    "index": 0,
                    "score": 85,
                    "reason": "..."
                }},
                ...
            ],
            "top_2_indices": [0, 3]
        }}
        """
        
        response_text = self.llm.generate_content(prompt)
        
        try:
            result = extract_json(response_text)
            top_indices = result.get("top_2_indices", [])
            
            selected_items = []
            for idx in top_indices:
                if 0 <= idx < len(candidates):
                    item = candidates[idx]
                    # Attach the score and reason for context
                    score_data = next((s for s in result.get("scores", []) if s["index"] == idx), {})
                    item["score"] = score_data.get("score", 0)
                    item["selection_reason"] = score_data.get("reason", "Selected by ScoringAgent")
                    selected_items.append(item)
            
            self.log(f"Selected {len(selected_items)} items.")
            return selected_items
            
        except Exception as e:
            self.log(f"Error scoring candidates: {e}")
            # Fallback: Return top 2 from original list
            return candidates[:2]
