from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.config_loader import ConfigLoader

class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.config = ConfigLoader()

    def perform_login(self, mobile: str = None, password: str = None, timeout_ms: int = 10000) -> bool:
        if not mobile:
            mobile = self.config.get("login", "username", default="9441705488")
        if not password:
            password = self.config.get("login", "password", default="guest")

        username_sel = self.config.get("selectors", "login_username_input", default="input[name='user_name']")
        password_sel = self.config.get("selectors", "login_password_input", default="input[name='password']")
        login_btn_sel = self.config.get("selectors", "login_button", default="button[type='submit']")

        # 1. Fill Username/Mobile
        filled_user = self._fill_flexible(username_sel, str(mobile).strip())
        if not filled_user:
            # Direct fallback attempt on known name attribute
            try:
                self.page.fill("input[name='user_name']", str(mobile).strip())
            except Exception:
                pass

        # 2. Fill Password
        filled_pass = self._fill_flexible(password_sel, str(password).strip())
        if not filled_pass:
            try:
                self.page.fill("input[name='password']", str(password).strip())
            except Exception:
                pass

        # 3. Click Login
        self._click_flexible(login_btn_sel)

        # 4. Wait for Dashboard load
        try:
            self.page.wait_for_url("**/dashboard**", timeout=timeout_ms)
            return True
        except PlaywrightTimeoutError:
            current_url = self.page.url
            if "dashboard" in current_url or "entry_form" in current_url:
                return True
            # Fallback wait for network idle
            try:
                self.page.wait_for_load_state("domcontentloaded", timeout=3000)
                return "dashboard" in self.page.url or "entry_form" in self.page.url
            except Exception:
                return False

    def _fill_flexible(self, comma_selectors: str, value: str) -> bool:
        for sel in comma_selectors.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    loc.fill(value)
                    return True
            except Exception:
                continue
        return False

    def _click_flexible(self, comma_selectors: str) -> bool:
        for sel in comma_selectors.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    loc.click()
                    return True
            except Exception:
                continue
        return False
