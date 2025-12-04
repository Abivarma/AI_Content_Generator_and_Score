import google.generativeai as genai
import ollama
import os
from ..config import Config

class LLMClient:
    def __init__(self):
        self.provider = Config.LLM_PROVIDER
        self.model_name = Config.OLLAMA_MODEL
        
        if self.provider == "gemini":
            if Config.GEMINI_API_KEY:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-1.5-pro')
            else:
                self.model = None
                print("Warning: GEMINI_API_KEY not set. LLM features will be mocked.")
        elif self.provider == "ollama":
            # Ollama client is stateless/http based usually, but we can check connection if needed
            print(f"Using Ollama with model: {self.model_name}")
        else:
            print(f"Unknown provider {self.provider}. Defaulting to Mock.")

    def generate_content(self, prompt: str) -> str:
        if self.provider == "gemini" and self.model:
            try:
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                print(f"Error calling Gemini: {e}")
                return self._get_mock_response(prompt)
        
        elif self.provider == "ollama":
            try:
                response = ollama.chat(model=self.model_name, messages=[
                    {'role': 'user', 'content': prompt},
                ])
                return response['message']['content']
            except Exception as e:
                print(f"Error calling Ollama: {e}")
                return self._get_mock_response(prompt)
        
        return self._get_mock_response(prompt)

    def _get_mock_response(self, prompt: str) -> str:
        if "JSON" in prompt:
            return '''{
                "approved": true, 
                "feedback": "LGTM (Mock)", 
                "ELI5_Analogy": "Mock Analogy", 
                "Technical_Novelty": "Mock Novelty", 
                "SOTA_Comparison": "Mock SOTA", 
                "Code_Context": []
            }'''
        return "Mock LLM Response: Analysis of the paper... (LLM unavailable)"
