import json
import re

def extract_json(text: str) -> dict:
    """
    Extracts the first valid JSON object from a string.
    """
    try:
        # First try to parse the whole string
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON block enclosed in ```json ... ```
    match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    # Try to find any block enclosed in { ... }
    match = re.search(r'(\{.*\})', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
            
    raise ValueError("No valid JSON found in text.")
