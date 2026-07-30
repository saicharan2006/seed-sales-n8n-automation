import os
import time
import threading
from datetime import datetime
from typing import Callable, Optional, Dict, Any

from config.config_loader import ConfigLoader
from excel.reader import ExcelReader
from automation.browser_manager import BrowserManager
from automation.pages.login_page import LoginPage
from automation.pages.dashboard_page import DashboardPage
from automation.pages.search_page import FarmerSearchPage
from automation.pages.sales_page import SeedSalePage
from automation.validator import Validator
from utils.logger import logger
from utils.screenshots import ScreenshotManager
from utils.reporter import ExcelReporter

class AutomationRunner:
    def __init__(self, excel_path: str = None, status_callback: Optional[Callable[[Dict[str, Any]], None]] = None):
        self.config = ConfigLoader()
        self.excel_path = excel_path or self.config.get("paths", "excel_input")
        self.status_callback = status_callback

        self.screenshot_mgr = ScreenshotManager()
        self.reporter = ExcelReporter()
        
        # Thread control events
        self.pause_event = threading.Event()
        self.pause_event.set()
        self.stop_event = threading.Event()

        self.stats = {
            "total": 0,
            "completed": 0,
            "success": 0,
            "mismatch": 0,
            "failed": 0,
            "current_farmer": "None",
            "current_ppb": "None",
            "eta_sec": 0,
            "throughput": 0.0,
            "status": "IDLE"
        }

    def pause(self):
        logger.info("⏸ Automation paused by user.")
        self.pause_event.clear()
        self.stats["status"] = "PAUSED"
        self._notify_status()

    def resume(self):
        logger.info("▶ Automation resumed by user.")
        self.pause_event.set()
        self.stats["status"] = "RUNNING"
        self._notify_status()

    def stop(self):
        logger.info("🛑 Automation stop requested by user.")
        self.stop_event.set()
        self.pause_event.set()
        self.stats["status"] = "STOPPING"
        self._notify_status()

    def _notify_status(self):
        if self.status_callback:
            self.status_callback(dict(self.stats))

    def _build_full_url(self, base_url: str, endpoint: str) -> str:
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            return endpoint
        base_clean = base_url.rstrip("/")
        ep_clean = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        return f"{base_clean}{ep_clean}"

    def run(self):
        logger.info(f"🚀 Starting live automation batch. Reading: {self.excel_path}")
        self.stats["status"] = "RUNNING"

        reader = ExcelReader(self.excel_path)
        records = reader.read_records()

        self.stats["total"] = len(records)
        self.stats["completed"] = 0
        self.stats["success"] = 0
        self.stats["mismatch"] = 0
        self.stats["failed"] = 0
        self._notify_status()

        base_url = self.config.get_base_url()
        login_ep = self.config.get("endpoints", "login", default="/seedsales/login.php")
        entry_ep = self.config.get("endpoints", "entry_form", default="/seedsales/entry_form.php")

        max_retries = self.config.get("automation", "max_retries", default=2)
        default_timeout = self.config.get("automation", "default_timeout_ms", default=10000)

        browser_mgr = BrowserManager()
        context, page = browser_mgr.start()

        login_page = LoginPage(page)
        dashboard_page = DashboardPage(page)
        search_page = FarmerSearchPage(page)
        sales_page = SeedSalePage(page)

        start_time = time.time()

        # Step 1: Initial Portal Login
        try:
            full_login_url = self._build_full_url(base_url, login_ep)
            logger.info(f"🔐 Navigating to Portal Login page: {full_login_url}")
            page.goto(full_login_url, wait_until="domcontentloaded")
            
            login_ok = login_page.perform_login(timeout_ms=default_timeout)
            if not login_ok:
                raise PermissionError("Failed to authenticate at portal login.")
            logger.info("✅ Login successful with credentials.")

            # Step 2: Navigate to Seed Sales Entry Form
            full_entry_url = self._build_full_url(base_url, entry_ep)
            logger.info(f"🏢 Navigating to Seed Sales Entry page: {full_entry_url}")
            dash_ok = dashboard_page.select_sales_center(timeout_ms=default_timeout)
            if not dash_ok:
                page.goto(full_entry_url, wait_until="domcontentloaded")
            logger.info("✅ Arrived at Seed Sales Entry Form page.")

        except Exception as auth_err:
            logger.error(f"❌ Portal authentication failure: {auth_err}")
            browser_mgr.stop()
            self.stats["status"] = "STOPPED"
            self._notify_status()
            return

        # Step 3: Loop through Excel records with 100% Strict Verification
        for idx, row in enumerate(records):
            if self.stop_event.is_set():
                logger.info("Automation stopped by user.")
                break

            while not self.pause_event.is_set():
                time.sleep(0.5)
                if self.stop_event.is_set():
                    break
            
            if self.stop_event.is_set():
                break

            row_start_time = time.time()
            ppb_number = row["ppb_number"]
            excel_passbook = row["passbook_number"]

            self.stats["current_ppb"] = ppb_number
            self.stats["current_farmer"] = f"Row #{row['row_index']} ({ppb_number})"
            self._notify_status()

            logger.info(f"--- Processing Row #{row['row_index']} | PPB: {ppb_number} ---")

            row_success = False
            attempts = 0

            while attempts < max_retries and not row_success and not self.stop_event.is_set():
                attempts += 1
                try:
                    # 1. Search farmer by PPB number or Mobile
                    farmer_details = search_page.search_farmer(ppb_number, timeout_ms=default_timeout)

                    if not farmer_details:
                        raise ValueError(f"Farmer search failed for PPB/Mobile: {ppb_number}")

                    farmer_name = farmer_details["farmer_name"]
                    website_passbook = farmer_details["passbook_number"]
                    self.stats["current_farmer"] = f"{farmer_name} ({ppb_number})"
                    self._notify_status()

                    # 2. Strict Passbook Verification (DO NOT SUBMIT IF MISMATCH)
                    is_match, match_msg = Validator.verify_passbook_number(website_passbook, excel_passbook)
                    if not is_match:
                        logger.warning(f"❌ Strict Passbook Mismatch! {match_msg} -> Skipping submission.")
                        # NO screenshot for mismatch records as requested
                        self.reporter.record_result(
                            ppb_number, farmer_name, "MISMATCH", match_msg, "", time.time() - row_start_time, row
                        )
                        self.stats["mismatch"] += 1
                        row_success = True
                        break

                    logger.info(f"✅ Passbook Verified: {match_msg}")

                    # 3. Fill Seed Sales Form
                    sales_page.fill_form(
                        crop=row["crop"],
                        variety=row["variety"],
                        company=row["company_name"],
                        lot_number=row["lot_number"],
                        bill_number=row["bill_number"],
                        bill_date=row["bill_date"],
                        packet_size=row["packet_size"],
                        number_of_bags=row["number_of_bags"]
                    )

                    # 4. Strict Quantity Calculation Verification (DO NOT SUBMIT IF MISMATCH)
                    time.sleep(0.3)
                    displayed_qty = sales_page.get_displayed_quantity()
                    is_qty_valid, exp_q, disp_q, qty_msg = Validator.verify_calculated_quantity(
                        row["packet_size"], row["number_of_bags"], displayed_qty
                    )

                    if not is_qty_valid:
                        logger.error(f"❌ Strict Quantity Mismatch! {qty_msg} -> Skipping submission.")
                        # NO screenshot for failed records as requested
                        self.reporter.record_result(
                            ppb_number, farmer_name, "FAILED", qty_msg, "", time.time() - row_start_time, row
                        )
                        self.stats["failed"] += 1
                        row_success = True
                        break

                    logger.info(f"✅ Quantity Verified: {qty_msg}")

                    # 5. Submit Sale and Wait for Confirmation
                    submit_ok = sales_page.submit_and_confirm(timeout_ms=default_timeout)
                    if not submit_ok:
                        raise TimeoutError("Submission confirmation did not complete.")

                    # Capture screenshot ONLY FOR SUCCESSFUL RECORDS as requested
                    scr_path = self.screenshot_mgr.capture(page, f"success_{ppb_number}", category="success")
                    exec_time = time.time() - row_start_time
                    logger.info(f"🎉 Sale successfully recorded for {farmer_name} in {exec_time:.2f}s | Screenshot saved: {scr_path}")
                    
                    self.reporter.record_result(
                        ppb_number, farmer_name, "SUCCESS", "Sale successfully recorded on live portal", scr_path, exec_time, row
                    )
                    self.stats["success"] += 1
                    row_success = True

                except Exception as e:
                    logger.warning(f"Attempt {attempts}/{max_retries} failed for PPB {ppb_number}: {str(e)}")
                    if attempts >= max_retries:
                        exec_time = time.time() - row_start_time
                        logger.error(f"❌ Record skipped after {max_retries} attempts: {str(e)}")
                        # NO screenshot for failed records as requested
                        self.reporter.record_result(
                            ppb_number, "Unknown", "FAILED", str(e), "", exec_time, row
                        )
                        self.stats["failed"] += 1

            # Update Metrics
            self.stats["completed"] += 1
            elapsed_time = time.time() - start_time
            if self.stats["completed"] > 0:
                avg_time = elapsed_time / self.stats["completed"]
                remaining = self.stats["total"] - self.stats["completed"]
                self.stats["eta_sec"] = int(remaining * avg_time)
                self.stats["throughput"] = round(self.stats["completed"] / (elapsed_time / 60.0), 2)
            
            self._notify_status()

        # Clean up browser
        browser_mgr.stop()

        # Generate Reports: success.xlsx, failed.xlsx, mismatch.xlsx, summary.xlsx
        report_files = self.reporter.generate_final_reports()
        logger.info(f"📊 Final Reports Generated: Success ({report_files['success']}), Failed ({report_files['failed']}), Mismatch ({report_files['mismatch']}), Summary ({report_files['summary']})")

        self.stats["status"] = "COMPLETED" if not self.stop_event.is_set() else "STOPPED"
        self._notify_status()
        logger.info("✨ Automation run complete.")
