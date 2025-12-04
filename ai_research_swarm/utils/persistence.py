import os
import json
from typing import List, Dict, Any

# File to store content database
DB_FILE = os.path.join(os.path.dirname(__file__), "content_db.json")

class ContentDatabase:
    def __init__(self):
        self.db_file = DB_FILE
        self._load_db()

    def _load_db(self):
        if not os.path.exists(self.db_file):
            self.data = {"items": []}
            self._save_db()
        else:
            try:
                with open(self.db_file, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except json.JSONDecodeError:
                self.data = {"items": []}

    def _save_db(self):
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    def add_item(self, item: Dict[str, Any]) -> bool:
        """Add a new item if it doesn't exist. Returns True if added."""
        # Check for duplicates by URL or Title
        for existing in self.data["items"]:
            if existing.get("url") == item.get("url") or existing.get("title") == item.get("title"):
                return False
        
        # Add default fields
        item["status"] = "NEW" # NEW, CONFIRMED, REJECTED, PUBLISHED
        item["added_at"] = str(os.times().elapsed) # Simple timestamp proxy
        
        self.data["items"].append(item)
        self._save_db()
        return True

    def get_items(self, status: str = None) -> List[Dict[str, Any]]:
        """Get items, optionally filtered by status."""
        if status:
            return [i for i in self.data["items"] if i.get("status") == status]
        return self.data["items"]

    def update_status(self, title: str, new_status: str):
        """Update the status of an item by title."""
        for item in self.data["items"]:
            if item.get("title") == title:
                item["status"] = new_status
                self._save_db()
                return True
        return False

    def is_processed(self, url: str) -> bool:
        """Check if a URL has already been processed (any status)."""
        for item in self.data["items"]:
            if item.get("url") == url:
                return True
        return False
