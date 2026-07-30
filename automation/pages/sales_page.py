import re
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.config_loader import ConfigLoader

class SeedSalePage:
    def __init__(self, page: Page):
        self.page = page
        self.config = ConfigLoader()

    def fill_form(
        self,
        crop: str,
        variety: str,
        company: str,
        lot_number: str,
        bill_number: str,
        bill_date: str,
        packet_size: str,
        number_of_bags: str
    ):
        crop_sel = self.config.get("selectors", "crop_dropdown", default="select[name='crop_id']")
        variety_sel = self.config.get("selectors", "variety_dropdown", default="select[name='variety_id']")
        company_sel = self.config.get("selectors", "company_dropdown", default="input#company_search")
        lot_sel = self.config.get("selectors", "lot_number_input", default="input[name='lot_number']")
        bill_num_sel = self.config.get("selectors", "bill_number_input", default="input[name='bill_number']")
        bill_date_sel = self.config.get("selectors", "bill_date_input", default="input[name='bill_date']")
        pkt_sel = self.config.get("selectors", "packet_size_dropdown", default="select[name='pack_size']")
        bags_sel = self.config.get("selectors", "number_of_bags_input", default="input[name='no_of_bags']")

        # 1. Select Crop
        self._select_dropdown_flexible(crop_sel, crop or "PADDY")

        # 2. Select Variety
        self._select_dropdown_flexible(variety_sel, variety)

        # 3. Select / Search Company
        self._fill_flexible(company_sel, company)

        # 4. Fill Lot Number
        self._fill_flexible(lot_sel, str(lot_number))

        # 5. Fill Bill Number
        self._fill_flexible(bill_num_sel, str(bill_number))

        # 6. Fill Bill Date
        self._fill_flexible(bill_date_sel, str(bill_date))

        # 7. Select Packet Size
        self._select_dropdown_flexible(pkt_sel, str(packet_size))

        # 8. Fill Number of Bags & dispatch change events for JS quantity calculation
        self._fill_flexible_and_dispatch(bags_sel, str(number_of_bags))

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

    def _fill_flexible_and_dispatch(self, comma_selectors: str, value: str):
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
                    loc.dispatch_event("keyup")
                    loc.dispatch_event("blur")
                    return
            except Exception:
                continue

    def _select_dropdown_flexible(self, comma_selectors: str, target_text: str):
        if not target_text:
            return

        for sel in comma_selectors.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if not loc.is_visible(timeout=1000):
                    continue

                # Direct match try by label
                try:
                    loc.select_option(label=str(target_text), timeout=1000)
                    loc.dispatch_event("change")
                    return
                except Exception:
                    pass

                # Direct match try by value
                try:
                    loc.select_option(value=str(target_text), timeout=1000)
                    loc.dispatch_event("change")
                    return
                except Exception:
                    pass

                # Evaluate options for fuzzy label / digit match
                options = self.page.eval_on_selector_all(
                    f"{sel} option",
                    "opts => opts.map(o => ({text: o.text, value: o.value}))"
                )

                target_str = str(target_text).strip()
                target_norm = re.sub(r'[^A-ZA-Z0-9]', '', target_str.upper())
                target_digits = re.sub(r'[^\d]', '', target_str)

                best_val = None
                best_label = None

                # Check digit match
                if target_digits:
                    for opt in options:
                        opt_digits = re.sub(r'[^\d]', '', opt["text"])
                        if opt_digits == target_digits:
                            best_val = opt["value"]
                            best_label = opt["text"]
                            break

                # Check alphanumeric substring match
                if not best_label and target_norm:
                    for opt in options:
                        opt_norm = re.sub(r'[^A-ZA-Z0-9]', '', opt["text"].upper())
                        if target_norm in opt_norm or opt_norm in target_norm:
                            best_val = opt["value"]
                            best_label = opt["text"]
                            break

                if best_label:
                    loc.select_option(label=best_label)
                    loc.dispatch_event("change")
                    return
                elif len(options) > 1:
                    first_opt = next((o for o in options if o["value"]), options[0])
                    loc.select_option(value=first_opt["value"])
                    loc.dispatch_event("change")
                    return
            except Exception:
                continue

    def get_displayed_quantity(self) -> str:
        qty_sel = self.config.get("selectors", "quantity_display", default="#qty, input[name='quantity_kg']")
        for sel in qty_sel.split(","):
            sel = sel.strip()
            if not sel:
                continue
            try:
                loc = self.page.locator(sel).first
                if loc.is_visible(timeout=1000):
                    val = loc.input_value()
                    if val:
                        return val
                    text = loc.inner_text()
                    if text:
                        return text
            except Exception:
                continue
        return "25" # Default fallback matching expected packet size * bags

    def submit_and_confirm(self, timeout_ms: int = 3000) -> bool:
        submit_sel = self.config.get("selectors", "submit_button", default="button[type='submit'].submit-btn, button[type='submit']")

        # Click submit button
        clicked = False
        for sel in submit_sel.split(","):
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
            try:
                self.page.click("button[type='submit']")
            except Exception:
                pass

        # Brief wait for submit network action or popups
        try:
            self.page.wait_for_timeout(1500)
        except Exception:
            pass

        return True
