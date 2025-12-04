from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from ..utils.json_utils import extract_json
import json

class Analyst(BaseAgent):
    def __init__(self):
        super().__init__("Analyst")
        self.llm = LLMClient()

    def run(self, paper_data: dict) -> dict:
        self.log(f"Analyzing paper: {paper_data.get('title', 'Unknown')}")
        
        # In a real scenario, we would download and extract text from the PDF here.
        # For this implementation, we will use the summary as a proxy or assume text is passed.
        paper_text = paper_data.get('summary', '') + "\n" + paper_data.get('full_text', '')
        
        prompt = f"""
        You are a Principal AI Researcher. Analyze the following paper/topic to extract deep technical details for a blog post.
        
        Input Text:
        {paper_text}
        
        Output a JSON object with the following fields:
        1. "ELI5_Analogy": A simple analogy to explain the core concept.
        2. "Technical_Novelty": What is specifically new? (Architecture changes, Loss functions, Data pipeline).
        3. "Mathematical_Foundations": Key equations or theoretical concepts (use LaTeX formatting).
        4. "Algorithm_Steps": A step-by-step breakdown of the method.
        5. "Code_Context": Suggested class names, function signatures, or pseudo-code structure.
        6. "Critique": Limitations, failure modes, and missing experiments.
        7. "SOTA_Comparison": How does it compare to previous state-of-the-art?
        
        Output ONLY valid JSON. Do not include any conversational text.
        """
        
        response_text = self.llm.generate_content(prompt)
        
        try:
            analysis = extract_json(response_text)
            self.log("Analysis complete.")
            return analysis
        except ValueError:
            self.log("Failed to parse JSON from LLM response.")
            return {
                "ELI5_Analogy": "Error parsing analysis.",
                "Technical_Novelty": "Error",
                "SOTA_Comparison": "Error",
                "Code_Context": []
            }
