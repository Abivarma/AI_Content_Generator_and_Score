from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
from typing import Dict, Any

class ContentCreatorAgent(BaseAgent):
    def __init__(self):
        super().__init__("ContentCreatorAgent")
        self.llm = LLMClient()

    def run(self, plan: Dict[str, Any], analysis: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Drafting content based on plan and analysis...")
        
        # 1. Draft the Blog Post
        blog_content = self._draft_blog(plan, analysis)
        
        # 2. Generate Diagrams
        diagrams = self._generate_diagrams(plan, analysis)
        
        # 3. Generate Code Structure
        code_structure = self._generate_code_structure(analysis)
        
        return {
            "blog_content": blog_content,
            "diagrams": diagrams,
            "code_structure": code_structure
        }

    def _draft_blog(self, plan: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        prompt = f"""
        You are a Senior Technical Writer. Write a comprehensive "Deep Dissection" blog post based on the following plan and analysis.
        
        Content Plan:
        {plan}
        
        Technical Analysis:
        {analysis}
        
        Guidelines:
        - Tone: Professional, authoritative, yet accessible (Theory to Hands-on).
        - Structure: Follow the 'structure' in the Content Plan.
        - Formatting: Use Markdown (headers, bolding, code blocks).
        - Length: Detailed (1500+ words).
        
        Write the full blog post now.
        """
        return self.llm.generate_content(prompt)

    def _generate_diagrams(self, plan: Dict[str, Any], analysis: Dict[str, Any]) -> str:
        prompt = f"""
        Create a Mermaid.js diagram to visualize the architecture or workflow described below.
        
        Context:
        {analysis.get('Algorithm_Steps')}
        {analysis.get('Technical_Novelty')}
        
        Output ONLY the Mermaid code block (starts with ```mermaid).
        """
        return self.llm.generate_content(prompt)

    def _generate_code_structure(self, analysis: Dict[str, Any]) -> str:
        prompt = f"""
        Based on the analysis, suggest a file/folder structure for a Python implementation of this concept.
        Also provide a key code snippet (e.g., the core model class).
        
        Context:
        {analysis.get('Code_Context')}
        
        Output in Markdown.
        """
        return self.llm.generate_content(prompt)
