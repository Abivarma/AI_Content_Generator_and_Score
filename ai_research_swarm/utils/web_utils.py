import requests
import os
from ..config import Config

class WebUtils:
    def fetch_code_snippet(self, repo_url: str, keywords: list) -> str:
        # Simulate fetching code from a repo based on keywords.
        # In reality, this would clone the repo or use GitHub API.
        
        # Mock response
        return f"""
def attention_mechanism(x):
    # Implementation of {keywords[0] if keywords else 'novelty'}
    q = x @ W_q
    k = x @ W_k
    v = x @ W_v
    return softmax(q @ k.T) @ v
"""
