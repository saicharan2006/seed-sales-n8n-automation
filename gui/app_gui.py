import os
import sys
import threading
import queue
import subprocess
from typing import Dict, Any

import customtkinter as ctk
from tkinter import filedialog, messagebox

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from config.config_loader import ConfigLoader
from utils.logger import gui_log_queue, logger
from automation.runner import AutomationRunner
from ocr.handwritten_ocr import HandwrittenOCRProcessor
from gui.ocr_review_dialog import OCRReviewDialog

ctk.set_appearance_mode("Dark")

ctk.set_default_color_theme("blue")

class AutomationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🌱 Enterprise Seed Sales Automation System (seedsgrowerp.com)")
        self.geometry("1120x780")
        self.minsize(950, 650)

        self.config = ConfigLoader()
        self.runner: AutomationRunner = None

        self._build_ui()

        # Start periodic log queue polling
        self.after(100, self._poll_log_queue)

    def _build_ui(self):
        # Header Frame
        header_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10)
        header_frame.pack(fill="x", padx=15, pady=10)

        title_lbl = ctk.CTkLabel(
            header_frame,
            text="🌱 Seed Sales Automation System",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#F8FAFC"
        )
        title_lbl.pack(side="left", padx=15, pady=12)

        subtitle_lbl = ctk.CTkLabel(
            header_frame,
            text="🌐 Live Target: https://seedsgrowerp.com/seedsales/login.php",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#38BDF8"
        )
        subtitle_lbl.pack(side="right", padx=15, pady=12)

        # File Selection Frame
        file_frame = ctk.CTkFrame(self)
        file_frame.pack(fill="x", padx=15, pady=5)

        file_lbl = ctk.CTkLabel(file_frame, text="Input Excel File:", font=ctk.CTkFont(size=14, weight="bold"))
        file_lbl.pack(side="left", padx=10, pady=10)

        default_excel = r"c:\Users\sagar\OneDrive\Desktop\seed_sale_test_sai_charan.xlsx"
        if not os.path.exists(default_excel):
            default_excel = os.path.join(PROJECT_ROOT, "excel", "sample_input.xlsx")

        self.excel_entry = ctk.CTkEntry(file_frame, width=550, font=ctk.CTkFont(size=13))
        self.excel_entry.insert(0, default_excel)
        self.excel_entry.pack(side="left", padx=10, pady=10)

        browse_btn = ctk.CTkButton(file_frame, text="📁 Browse Excel", command=self._browse_excel, width=120)
        browse_btn.pack(side="left", padx=5, pady=10)

        ocr_btn = ctk.CTkButton(file_frame, text="🖼️ OCR Handwritten Bill", command=self._process_handwritten_bill, fg_color="#8B5CF6", hover_color="#7C3AED", font=ctk.CTkFont(size=13, weight="bold"), width=170)
        ocr_btn.pack(side="left", padx=5, pady=10)

        # Controls & Buttons Frame
        ctrl_frame = ctk.CTkFrame(self)
        ctrl_frame.pack(fill="x", padx=15, pady=5)


        self.start_btn = ctk.CTkButton(ctrl_frame, text="▶ START AUTOMATION", command=self._start_automation, fg_color="#16A34A", hover_color="#15803D", font=ctk.CTkFont(size=14, weight="bold"), width=160)
        self.start_btn.pack(side="left", padx=10, pady=10)

        self.pause_btn = ctk.CTkButton(ctrl_frame, text="⏸ PAUSE", command=self._pause_automation, fg_color="#EAB308", hover_color="#CA8A04", font=ctk.CTkFont(size=14, weight="bold"), width=120, state="disabled")
        self.pause_btn.pack(side="left", padx=5, pady=10)

        self.resume_btn = ctk.CTkButton(ctrl_frame, text="▶ RESUME", command=self._resume_automation, fg_color="#3B82F6", hover_color="#2563EB", font=ctk.CTkFont(size=14, weight="bold"), width=120, state="disabled")
        self.resume_btn.pack(side="left", padx=5, pady=10)

        self.stop_btn = ctk.CTkButton(ctrl_frame, text="🛑 STOP", command=self._stop_automation, fg_color="#DC2626", hover_color="#B91C1C", font=ctk.CTkFont(size=14, weight="bold"), width=120, state="disabled")
        self.stop_btn.pack(side="left", padx=5, pady=10)

        # Folder shortcuts
        open_scr_btn = ctk.CTkButton(ctrl_frame, text="📷 Screenshots", command=lambda: self._open_folder("screenshots"), fg_color="#475569")
        open_scr_btn.pack(side="right", padx=10, pady=10)

        open_rep_btn = ctk.CTkButton(ctrl_frame, text="📊 Reports", command=lambda: self._open_folder("reports"), fg_color="#475569")
        open_rep_btn.pack(side="right", padx=5, pady=10)

        open_logs_btn = ctk.CTkButton(ctrl_frame, text="📜 Logs", command=lambda: self._open_folder("logs"), fg_color="#475569")
        open_logs_btn.pack(side="right", padx=5, pady=10)

        # Dashboard Metrics Panel
        metrics_frame = ctk.CTkFrame(self)
        metrics_frame.pack(fill="x", padx=15, pady=5)

        # Status & Farmer Cards
        self.lbl_status = self._create_metric_card(metrics_frame, "STATUS", "IDLE", 0, 0, "#38BDF8")
        self.lbl_farmer = self._create_metric_card(metrics_frame, "CURRENT FARMER", "None", 0, 1, "#F8FAFC")
        self.lbl_total = self._create_metric_card(metrics_frame, "TOTAL RECORDS", "0", 0, 2, "#94A3B8")
        self.lbl_completed = self._create_metric_card(metrics_frame, "COMPLETED", "0", 0, 3, "#E2E8F0")

        self.lbl_success = self._create_metric_card(metrics_frame, "SUCCESS", "0", 1, 0, "#22C55E")
        self.lbl_mismatch = self._create_metric_card(metrics_frame, "MISMATCH", "0", 1, 1, "#F59E0B")
        self.lbl_failed = self._create_metric_card(metrics_frame, "FAILED", "0", 1, 2, "#EF4444")
        self.lbl_eta = self._create_metric_card(metrics_frame, "ESTIMATED TIME (ETA)", "0s", 1, 3, "#A855F7")

        for i in range(4):
            metrics_frame.grid_columnconfigure(i, weight=1)

        # Progress Bar Frame
        prog_frame = ctk.CTkFrame(self)
        prog_frame.pack(fill="x", padx=15, pady=5)

        self.prog_lbl = ctk.CTkLabel(prog_frame, text="Progress: 0%", font=ctk.CTkFont(size=12, weight="bold"))
        self.prog_lbl.pack(anchor="w", padx=10, pady=(5, 0))

        self.progress_bar = ctk.CTkProgressBar(prog_frame)
        self.progress_bar.set(0.0)
        self.progress_bar.pack(fill="x", padx=10, pady=5)

        # Log Output Box
        log_frame = ctk.CTkFrame(self)
        log_frame.pack(fill="both", expand=True, padx=15, pady=5)

        log_lbl = ctk.CTkLabel(log_frame, text="📜 Live Execution Logs", font=ctk.CTkFont(size=13, weight="bold"))
        log_lbl.pack(anchor="w", padx=10, pady=(5, 0))

        self.log_box = ctk.CTkTextbox(log_frame, font=ctk.CTkFont(family="Consolas", size=11), text_color="#00FF66", fg_color="#0F172A")
        self.log_box.pack(fill="both", expand=True, padx=10, pady=5)

    def _create_metric_card(self, parent, title: str, init_val: str, row: int, col: int, val_color: str):
        card = ctk.CTkFrame(parent, fg_color="#1E293B", corner_radius=8)
        card.grid(row=row, column=col, padx=5, pady=5, sticky="ew")

        t_lbl = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=10, weight="bold"), text_color="#94A3B8")
        t_lbl.pack(anchor="w", padx=8, pady=(4, 0))

        v_lbl = ctk.CTkLabel(card, text=init_val, font=ctk.CTkFont(size=14, weight="bold"), text_color=val_color)
        v_lbl.pack(anchor="w", padx=8, pady=(0, 4))
        return v_lbl

    def _browse_excel(self):
        path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls")])
        if path:
            self.excel_entry.delete(0, "end")
            self.excel_entry.insert(0, path)

    def _process_handwritten_bill(self):
        image_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.webp")])
        if not image_path:
            return

        processor = HandwrittenOCRProcessor()
        logger.info(f"Extracting handwritten bill text from: {os.path.basename(image_path)}")
        extracted_data = processor.extract_from_image(image_path)

        # Launch Visual Review Modal
        OCRReviewDialog(
            parent=self,
            image_path=image_path,
            extracted_data=extracted_data,
            callback=lambda action, verified_data: self._handle_ocr_result(action, verified_data, image_path)
        )

    def _handle_ocr_result(self, action: str, verified_data: Any, image_path: str):
        if action == "cancel":
            logger.info("Handwritten bill visual verification cancelled by user.")
            return

        if isinstance(verified_data, dict):
            verified_records = [verified_data]
        elif isinstance(verified_data, list):
            verified_records = verified_data
        else:
            verified_records = []

        processor = HandwrittenOCRProcessor()
        output_excel = os.path.join(PROJECT_ROOT, "excel", "handwritten_extracted_input.xlsx")
        processor.export_to_excel(verified_records, output_excel)

        self.excel_entry.delete(0, "end")
        self.excel_entry.insert(0, output_excel)

        logger.info(f"Verified OCR records ({len(verified_records)}) saved to Excel: {output_excel}")

        first_farmer = verified_records[0].get('Farmer Name', 'N/A') if verified_records else 'N/A'
        first_ppb = verified_records[0].get('PPB Number', 'N/A') if verified_records else 'N/A'

        if action == "submit":
            logger.info("User clicked 'USE THIS & SUBMIT TO ERP'. Starting Playwright live automation...")
            messagebox.showinfo(
                "Verified & Approved",
                f"Verified {len(verified_records)} record(s) successfully!\n\n"
                f"Saved to Excel: {output_excel}\n"
                f"First Entry: {first_farmer} ({first_ppb})\n\n"
                f"Launching automated submission for all records..."
            )
            self._start_automation()
        elif action == "save_excel":
            messagebox.showinfo(
                "Saved to Excel",
                f"Extracted {len(verified_records)} record(s) verified and saved to:\n{output_excel}"
            )


    def _open_folder(self, folder_name: str):
        path = os.path.join(PROJECT_ROOT, folder_name)
        os.makedirs(path, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(path)
        else:
            subprocess.run(["open", path])

    def _start_automation(self):
        excel_path = self.excel_entry.get().strip()
        if not os.path.exists(excel_path):
            messagebox.showerror("Error", f"Specified Excel file does not exist:\n{excel_path}")
            return

        self.start_btn.configure(state="disabled")
        self.pause_btn.configure(state="normal")
        self.resume_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")

        self.runner = AutomationRunner(excel_path=excel_path, status_callback=self._update_gui_metrics)
        
        # Run in separate thread
        thread = threading.Thread(target=self.runner.run, daemon=True)
        thread.start()

    def _pause_automation(self):
        if self.runner:
            self.runner.pause()
            self.pause_btn.configure(state="disabled")
            self.resume_btn.configure(state="normal")

    def _resume_automation(self):
        if self.runner:
            self.runner.resume()
            self.resume_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal")

    def _stop_automation(self):
        if self.runner:
            self.runner.stop()
            self.stop_btn.configure(state="disabled")
            self.pause_btn.configure(state="disabled")
            self.resume_btn.configure(state="disabled")

    def _update_gui_metrics(self, stats: Dict[str, Any]):
        def update():
            self.lbl_status.configure(text=stats["status"])
            self.lbl_farmer.configure(text=stats["current_farmer"])
            self.lbl_total.configure(text=str(stats["total"]))
            self.lbl_completed.configure(text=str(stats["completed"]))
            self.lbl_success.configure(text=str(stats["success"]))
            self.lbl_mismatch.configure(text=str(stats["mismatch"]))
            self.lbl_failed.configure(text=str(stats["failed"]))

            eta_sec = stats["eta_sec"]
            eta_str = f"{eta_sec // 60}m {eta_sec % 60}s" if eta_sec > 60 else f"{eta_sec}s"
            self.lbl_eta.configure(text=eta_str)

            if stats["total"] > 0:
                ratio = stats["completed"] / stats["total"]
                pct = int(ratio * 100)
                self.progress_bar.set(ratio)
                self.prog_lbl.configure(text=f"Progress: {pct}% ({stats['completed']}/{stats['total']}) | Throughput: {stats['throughput']} rec/min")

            if stats["status"] in ["COMPLETED", "STOPPED"]:
                self.start_btn.configure(state="normal")
                self.pause_btn.configure(state="disabled")
                self.resume_btn.configure(state="disabled")
                self.stop_btn.configure(state="disabled")

        self.after(0, update)

    def _poll_log_queue(self):
        while not gui_log_queue.empty():
            try:
                msg = gui_log_queue.get_nowait()
                self.log_box.insert("end", msg + "\n")
                self.log_box.see("end")
            except queue.Empty:
                break
        self.after(100, self._poll_log_queue)

def main():
    app = AutomationApp()
    app.mainloop()

if __name__ == "__main__":
    main()
