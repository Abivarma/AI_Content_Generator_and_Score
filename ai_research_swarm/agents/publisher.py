from .base_agent import BaseAgent
from ..utils.llm_utils import LLMClient
import os
from ..config import Config

class Publisher(BaseAgent):
    def __init__(self):
        super().__init__("Publisher")
        self.llm = LLMClient()

    def run(self, blog_post: str) -> dict:
        self.log("Generating social media content...")
        
        prompt = f"""
        You are a Social Media Manager. Create a LinkedIn post and a Twitter thread based on this blog post.
        
        Blog Post:
        {blog_post[:5000]}
        
        Requirements:
        1. LinkedIn Post: Professional tone, bullet points, focus on business impact.
        2. X/Twitter Thread: 5 tweets, focus on the "Whoa" moment.
        
        Output Format:
        LinkedIn: [Post Content]
        Twitter: [Thread Content]
        """
        
        social_content = self.llm.generate_content(prompt)
        
        # Package Artifacts
        filename = "final_artifact.md"
        path = os.path.join(Config.OUTPUT_DIR, filename)
        
        with open(path, "w") as f:
            f.write(blog_post)
            f.write("\n\n---\n\n# Social Media Content\n\n")
            f.write(social_content)
            
        self.log(f"Published artifact to {path}")
        
        return {
            "artifact_path": path,
            "social_content": social_content
        }
