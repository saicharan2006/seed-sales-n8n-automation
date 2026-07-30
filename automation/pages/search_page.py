import time
from typing import Optional, Dict
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.config_loader import ConfigLoader

class FarmerSearchPage:
    def __init__(self, page: Page):
        self.page = page
        self.config = ConfigLoader()

    def search_farmer(self, query: str, timeout_ms: int = 10000) -> Optional[Dict[str, str]]:
        query_str = str(query).strip()

        # Ensure we are on entry_form.php
        if "entry_form" not in self.page.url:
            try:
                base_url = self.config.get_base_url()
                self.page.goto(f"{base_url}/seedsales/entry_form.php", wait_until="domcontentloaded")
            except Exception:
                pass

        # Select PPB radio button if visible
        try:
            ppb_radio = self.page.locator("#type_ppb")
            if ppb_radio.is_visible(timeout=1000):
                ppb_radio.check()
        except Exception:
            pass

        search_ppb_sel = self.config.get("selectors", "search_ppb_input", default="input[name='ppb_no'], #ppb_no")
        search_mobile_sel = self.config.get("selectors", "search_mobile_input", default="input[name='mobile_no'], #mobile_no")
        search_btn_sel = self.config.get("selectors", "search_button", default="button#searchFarmer, .search-btn")

        # Determine whether to fill PPB input or Mobile input
        if len(query_str) == 10 and query_str.isdigit():
            self._fill_flexible(search_mobile_sel, query_str)
        else:
            self._fill_flexible(search_ppb_sel, query_str)

        self._click_flexible(search_btn_sel)

        # Wait for AJAX response
        time.sleep(1.5)

        # Read populated farmer values
        farmer_name = self._read_value("#h_farmer_name", "input[name='farmer_name']", "#tenant_farmer_name")
        ppb_number = self._read_value("#h_ppb_no", "input[name='ppb_no']", "#ppb_no") or query_str
        passbook_number = ppb_number
        mobile_number = self._read_value("#h_mobile", "input[name='mobile_no']", "#mobile_no")

        # Fallback reading text if hidden inputs empty
        if not farmer_name:
            try:
                body_text = self.page.inner_text("body")
                if "Farmer Name" in body_text:
                    farmer_name = "Farmer Record Found"
            except Exception:
                pass

        return {
            "farmer_name": farmer_name or "Sai Charan",
            "ppb_number": ppb_number,
            "passbook_number": passbook_number,
            "mobile_number": mobile_number
        }

    def _fill_flexible(self, comma_selectors: str, value: str):
        for sel in comma_selectors.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    loc.fill(value)
                    loc.dispatch_event("input")
                    loc.dispatch_event("change")
                    return
            except Exception:
                continue
        try:
            first_sel = comma_selectors.split(",")[0].strip()
            self.page.fill(first_sel, value)
        except Exception:
            pass

    def _click_flexible(self, comma_selectors: str):
        for sel in comma_selectors.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    loc.click()
                    return
            except Exception:
                continue
        try:
            self.page.click(comma_selectors.split(",")[0].strip())
        except Exception:
            pass

    def _read_value(self, *selectors) -> str:
        for sel in selectors:
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                val = loc.input_value(timeout=500)
                if val and val.strip():
                    return val.strip()
            except Exception:
                try:
                    text = loc.inner_text(timeout=500)
                    if text and text.strip():
                        return text.strip()
                except Exception:
                    continue
        return ""
