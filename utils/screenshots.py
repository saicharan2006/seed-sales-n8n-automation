import os
from datetime import datetime
from playwright.sync_api import Page

class ScreenshotManager:
    def __init__(self, base_dir: str = None):
        if not base_dir:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            base_dir = os.path.join(project_root, "screenshots")
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def capture(self, page: Page, name_prefix: str, category: str = "general") -> str:
        cat_dir = os.path.join(self.base_dir, category)
        os.makedirs(cat_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
        filename = f"{name_prefix}_{timestamp}.png"
        filepath = os.path.join(cat_dir, filename)
        try:
            page.screenshot(path=filepath, full_page=True)
            return filepath
        except Exception as e:
            return ""
