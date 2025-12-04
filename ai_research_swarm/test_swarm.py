import unittest
from unittest.mock import MagicMock, patch
import sys

# Mock external dependencies before importing agents
sys.modules['arxiv'] = MagicMock()
sys.modules['duckduckgo_search'] = MagicMock()
sys.modules['google.generativeai'] = MagicMock()
sys.modules['pypdf'] = MagicMock()

from ai_research_swarm.agents.scout import Scout
from ai_research_swarm.agents.analyst import Analyst
from ai_research_swarm.agents.asset_manager import AssetManager
from ai_research_swarm.agents.author import Author
from ai_research_swarm.agents.supervisor import Supervisor
from ai_research_swarm.agents.publisher import Publisher
from ai_research_swarm.config import Config
import os

class TestSwarm(unittest.TestCase):
    def setUp(self):
        Config.ensure_output_dir()

    @patch('ai_research_swarm.agents.scout.arxiv')
    def test_scout(self, mock_arxiv):
        # Setup mock return values
        mock_result = MagicMock()
        mock_result.title = "Test Paper"
        mock_result.pdf_url = "http://example.com/test.pdf"
        mock_result.summary = "Summary"
        mock_result.authors = [MagicMock(name="Author A")]
        
        mock_search = MagicMock()
        mock_search.results.return_value = iter([mock_result])
        mock_arxiv.Search.return_value = mock_search
        
        scout = Scout()
        # Mock the internal helper methods to avoid DDGS issues
        scout._find_github_repo = MagicMock(return_value="http://github.com/test")
        scout._find_competitors = MagicMock(return_value=["Comp A"])
        
        data = scout.run("Test Topic")
        self.assertEqual(data['title'], "Test Paper")
        self.assertEqual(data['pdf_url'], "http://example.com/test.pdf")

    def test_analyst(self):
        analyst = Analyst()
        # Mock LLM
        analyst.llm.generate_content = MagicMock(return_value='{"ELI5_Analogy": "Like a pizza", "Technical_Novelty": "New sauce", "SOTA_Comparison": "Better", "Code_Context": []}')
        
        data = {"title": "Test Paper", "summary": "This is a summary."}
        analysis = analyst.run(data)
        self.assertIn("ELI5_Analogy", analysis)

    def test_asset_manager(self):
        am = AssetManager()
        data = {"pdf_url": "http://example.com/test.pdf", "repo_url": "http://github.com/test/repo"}
        
        # Mock PDF and Web utils
        am.pdf_processor.download_pdf = MagicMock(return_value="dummy.pdf")
        am.pdf_processor.extract_images = MagicMock(return_value=["path/to/img1.png", "path/to/img2.png"])
        am.web_utils.fetch_code_snippet = MagicMock(return_value="print('code')")
        
        assets = am.run(data)
        self.assertIn("architecture_image", assets)

    def test_author(self):
        author = Author()
        author.llm.generate_content = MagicMock(return_value="# Blog Post\n\nContent...")
        
        data = {
            "paper_data": {"title": "Test Paper", "authors": ["A", "B"]},
            "analysis": {"ELI5_Analogy": "Like a pizza.", "Technical_Novelty": "New sauce.", "SOTA_Comparison": "Better."},
            "assets": {"code_snippet": "print('hello')"}
        }
        post = author.run(data)
        self.assertTrue(len(post) > 0)

if __name__ == '__main__':
    unittest.main()
