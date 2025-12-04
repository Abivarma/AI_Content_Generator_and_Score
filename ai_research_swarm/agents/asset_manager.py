from .base_agent import BaseAgent
from ..utils.pdf_utils import PDFProcessor
from ..utils.web_utils import WebUtils
import os

class AssetManager(BaseAgent):
    def __init__(self):
        super().__init__("Asset Manager")
        self.pdf_processor = PDFProcessor()
        self.web_utils = WebUtils()

    def run(self, data: dict) -> dict:
        pdf_url = data.get('pdf_url')
        repo_url = data.get('repo_url')
        analysis = data.get('analysis', {})
        
        self.log(f"Processing assets for PDF: {pdf_url}")
        
        # 1. Download PDF and Extract Images (Mocked for now, but structure is there)
        filename = "paper.pdf"
        pdf_path = self.pdf_processor.download_pdf(pdf_url, filename)
        images = self.pdf_processor.extract_images(pdf_path)
        
        # 2. Fetch Code Snippets
        code_snippet = "No code available."
        if repo_url and "github.com" in repo_url:
            self.log(f"Fetching code from: {repo_url}")
            # Try to find core model files
            target_files = ["model.py", "modeling_llama.py", "diffusion.py", "train.py", "main.py"]
            
            # Convert github.com URL to raw.githubusercontent.com for fetching
            # Example: https://github.com/user/repo -> https://raw.githubusercontent.com/user/repo/main/
            # This is a simplification; real logic needs to handle branches (main/master)
            
            base_raw_url = repo_url.replace("github.com", "raw.githubusercontent.com")
            if not base_raw_url.endswith("/"):
                base_raw_url += "/"
            
            # Try main and master branches
            branches = ["main", "master"]
            found_code = False
            
            for branch in branches:
                if found_code: break
                for filename in target_files:
                    raw_url = f"{base_raw_url}{branch}/{filename}"
                    try:
                        code = WebUtils.fetch_code_snippet(raw_url)
                        if "404: Not Found" not in code:
                            code_snippet = f"File: {filename}\n\n{code[:2000]}..." # Truncate
                            found_code = True
                            self.log(f"Fetched code from {filename}")
                            break
                    except Exception:
                        continue
            
            if not found_code:
                self.log("Could not fetch specific code files. Using repo README or description if available.")
                # Fallback to fetching README
                for branch in branches:
                    try:
                        readme = WebUtils.fetch_code_snippet(f"{base_raw_url}{branch}/README.md")
                        if "404: Not Found" not in readme:
                             code_snippet = f"README Summary:\n{readme[:1000]}..."
                             break
                    except: pass

        return {
            "architecture_image": images[0] if images else "output/placeholder_arch.png",
            "performance_table": images[1] if len(images) > 1 else "output/placeholder_table.png",
            "code_snippet": code_snippet
        }
