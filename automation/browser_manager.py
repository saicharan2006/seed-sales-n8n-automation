import os
from typing import Tuple
from playwright.sync_api import sync_playwright, Playwright, Browser, BrowserContext, Page
from config.config_loader import ConfigLoader

class BrowserManager:
    def __init__(self):
        self.config = ConfigLoader()
        self.playwright: Playwright = None
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None

    def start(self) -> Tuple[BrowserContext, Page]:
        headless = self.config.get("app", "headless", default=False)
        browser_type = self.config.get("app", "browser", default="chromium")
        viewport = self.config.get("app", "viewport", default={"width": 1280, "height": 800})
        slow_mo = self.config.get("app", "slow_mo_ms", default=100)

        self.playwright = sync_playwright().start()
        
        if browser_type == "firefox":
            self.browser = self.playwright.firefox.launch(headless=headless, slow_mo=slow_mo)
        elif browser_type == "webkit":
            self.browser = self.playwright.webkit.launch(headless=headless, slow_mo=slow_mo)
        else:
            self.browser = self.playwright.chromium.launch(headless=headless, slow_mo=slow_mo)

        self.context = self.browser.new_context(viewport=viewport)
        self.page = self.context.new_page()
        return self.context, self.page

    def stop(self):
        if self.page:
            try:
                self.page.close()
            except Exception:
                pass
        if self.context:
            try:
                self.context.close()
            except Exception:
                pass
        if self.browser:
            try:
                self.browser.close()
            except Exception:
                pass
        if self.playwright:
            try:
                self.playwright.stop()
            except Exception:
                pass
