from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.config_loader import ConfigLoader

class DashboardPage:
    def __init__(self, page: Page):
        self.page = page
        self.config = ConfigLoader()

    def select_sales_center(self, timeout_ms: int = 10000) -> bool:
        current_url = self.page.url
        
        # Check if already on entry_form.php
        if "entry_form" in current_url:
            return True

        btn_sel = self.config.get("selectors", "sales_center_button", default="a[href*='entry_form.php'], .app-card-link")

        # Try clicking sale entry link/card on dashboard
        clicked = False
        for sel in btn_sel.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    loc.click()
                    clicked = True
                    break
            except Exception:
                continue

        if not clicked:
            # Direct navigation to entry_form.php if button click not triggered
            entry_url = "https://seedsgrowerp.com/seedsales/entry_form.php"
            try:
                self.page.goto(entry_url, wait_until="domcontentloaded", timeout=timeout_ms)
                return True
            except Exception:
                pass

        try:
            self.page.wait_for_url("**/entry_form**", timeout=timeout_ms)
            return True
        except PlaywrightTimeoutError:
            return "entry_form" in self.page.url
