from .base_agent import BaseAgent
import os
from typing import Dict, Any

class StatusAgent(BaseAgent):
    def __init__(self):
        super().__init__("StatusAgent")

    def run(self, output_dir: str) -> Dict[str, bool]:
        self.log(f"Verifying outputs in {output_dir}...")
        
        expected_files = [
            "DRAFT_MEDIUM.md",
            "DRAFT_SUBSTACK.md",
            "DRAFT_LINKEDIN.md",
            "deep_dissection.md",
            "metadata.json"
        ]
        
        status = {}
        all_passed = True
        
        if not os.path.exists(output_dir):
            self.log(f"ERROR: Output directory {output_dir} does not exist.")
            return {"all_passed": False}

        for f in expected_files:
            path = os.path.join(output_dir, f)
            exists = os.path.exists(path)
            status[f] = exists
            if not exists:
                self.log(f"Missing file: {f}")
                all_passed = False
        
        status["all_passed"] = all_passed
        self.log(f"Verification complete. All passed: {all_passed}")
        return status
