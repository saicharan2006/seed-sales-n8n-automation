import os
import re
from typing import List, Dict, Any, Callable, Union
import customtkinter as ctk
from PIL import Image

class OCRReviewDialog(ctk.CTkToplevel):
    """
    Interactive Side-by-Side Visual Verification & Manual Approval Dialog.
    Displays the handwritten bill picture on the left and an Excel-style multi-row grid on the right.
    User can visually inspect, edit any row/cell, add or remove rows, and click 'Use This & Submit to ERP'.
    """

    COLUMNS = [
        ("Farmer Name", "farmer_name", 140),
        ("PPB Number", "ppb_number", 120),
        ("Mobile Number", "mobile_number", 100),
        ("Crop", "crop", 75),
        ("Variety", "variety", 110),
        ("Company Name", "company_name", 180),
        ("Lot Number", "lot_number", 70),
        ("Bill Number", "bill_number", 70),
        ("Bill Date", "bill_date", 90),
        ("Pack Size (Kg)", "pack_size", 70),
        ("No. of Bags", "bags", 60),
        ("Quantity (Kg)", "quantity", 75),
    ]

    def __init__(self, parent, image_path: str, extracted_data: Union[List[Dict[str, Any]], Dict[str, Any]], callback: Callable[[str, List[Dict[str, Any]]], None]):
        super().__init__(parent)

        self.title("🔍 Visual Verification & Excel Table Review - Handwritten Bill")
        self.geometry("1420x840")
        self.minsize(1100, 680)

        self.image_path = image_path
        
        # Normalize input to list of dicts
        if isinstance(extracted_data, list):
            self.records = [dict(r) for r in extracted_data]
        elif isinstance(extracted_data, dict):
            self.records = [dict(extracted_data)]
        else:
            self.records = []

        if not self.records:
            self.records.append(self._create_empty_row())

        self.callback = callback
        self.result_action = "cancel"
        self.row_entries: List[Dict[str, ctk.CTkEntry]] = []

        # Modal window configuration
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._render_table_rows()
        self._update_math_audit()

    def _create_empty_row(self) -> Dict[str, Any]:
        return {
            "Farmer Name": "",
            "PPB Number": "",
            "Mobile Number": "",
            "Crop": "PADDY",
            "Variety": "",
            "Company Name": "",
            "Lot Number": "",
            "Bill Number": "",
            "Bill Date": "",
            "Pack Size (Kg)": "25 Kg",
            "No. of Bags": "1",
            "Quantity (Kg)": "25"
        }

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#1E293B", height=60, corner_radius=8)
        header.pack(fill="x", padx=15, pady=10)

        t_lbl = ctk.CTkLabel(
            header,
            text="🔍 Visual Verification: Compare Picture vs Excel Spreadsheet Grid",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#F8FAFC"
        )
        t_lbl.pack(side="left", padx=15, pady=10)

        sub_lbl = ctk.CTkLabel(
            header,
            text="Verify row-wise data below, edit cells like an Excel sheet, then click '✅ USE THIS & SUBMIT TO ERP'",
            font=ctk.CTkFont(size=12),
            text_color="#38BDF8"
        )
        sub_lbl.pack(side="right", padx=15, pady=10)

        # Main Split Container
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=15, pady=5)
        main_container.grid_columnconfigure(0, weight=2)
        main_container.grid_columnconfigure(1, weight=5)
        main_container.grid_rowconfigure(0, weight=1)

        # LEFT PANEL: Handwritten Image Preview
        left_frame = ctk.CTkFrame(main_container, fg_color="#0F172A", corner_radius=8)
        left_frame.grid(row=0, column=0, padx=(0, 5), sticky="nsew")

        img_lbl_title = ctk.CTkLabel(left_frame, text="🖼️ Original Handwritten Bill Image", font=ctk.CTkFont(size=14, weight="bold"), text_color="#E2E8F0")
        img_lbl_title.pack(anchor="w", padx=10, pady=8)

        self.img_container = ctk.CTkScrollableFrame(left_frame, fg_color="#000000")
        self.img_container.pack(fill="both", expand=True, padx=10, pady=10)

        self._load_and_display_image()

        # RIGHT PANEL: Editable Excel Sheet Grid
        right_frame = ctk.CTkFrame(main_container, fg_color="#1E293B", corner_radius=8)
        right_frame.grid(row=0, column=1, padx=(5, 0), sticky="nsew")

        # Top Bar in Right Panel (Title + Table Controls)
        right_top_bar = ctk.CTkFrame(right_frame, fg_color="transparent")
        right_top_bar.pack(fill="x", padx=15, pady=8)

        self.right_title = ctk.CTkLabel(
            right_top_bar,
            text=f"📊 Extracted Farmer Records ({len(self.records)} Rows - Excel View)",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#E2E8F0"
        )
        self.right_title.pack(side="left")

        add_row_btn = ctk.CTkButton(
            right_top_bar,
            text="➕ Add Row",
            command=self._add_table_row,
            fg_color="#3B82F6",
            hover_color="#2563EB",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=90,
            height=28
        )
        add_row_btn.pack(side="right", padx=5)

        # Math Audit Status Banner
        self.audit_banner = ctk.CTkLabel(
            right_frame,
            text="[AUDIT] Verifying fields...",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#334155",
            corner_radius=6,
            height=32
        )
        self.audit_banner.pack(fill="x", padx=15, pady=(0, 5))

        # Horizontal & Vertical Scrollable Table Container
        self.table_scroll = ctk.CTkScrollableFrame(right_frame, fg_color="#0F172A", orientation="both")
        self.table_scroll.pack(fill="both", expand=True, padx=10, pady=5)

        # Bottom Action Buttons Frame
        btn_frame = ctk.CTkFrame(self, fg_color="#0F172A", height=65, corner_radius=8)
        btn_frame.pack(fill="x", padx=15, pady=10)

        use_submit_btn = ctk.CTkButton(
            btn_frame,
            text="✅ USE THIS & SUBMIT TO ERP",
            command=self._on_use_and_submit,
            fg_color="#16A34A",
            hover_color="#15803D",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=42,
            width=230
        )
        use_submit_btn.pack(side="left", padx=15, pady=10)

        save_excel_btn = ctk.CTkButton(
            btn_frame,
            text="💾 SAVE TO EXCEL ONLY",
            command=self._on_save_excel_only,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            width=180
        )
        save_excel_btn.pack(side="left", padx=10, pady=10)

        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="❌ CANCEL",
            command=self._on_cancel,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            width=120
        )
        cancel_btn.pack(side="right", padx=15, pady=10)

    def _load_and_display_image(self):
        if os.path.exists(self.image_path):
            try:
                pil_img = Image.open(self.image_path)
                w, h = pil_img.size
                max_w = 460
                if w > max_w:
                    ratio = max_w / float(w)
                    new_h = int(float(h) * ratio)
                    pil_img = pil_img.resize((max_w, new_h), Image.Resampling.LANCZOS)
                
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(pil_img.width, pil_img.height))
                img_lbl = ctk.CTkLabel(self.img_container, image=ctk_img, text="")
                img_lbl.pack(padx=5, pady=5)
                return
            except Exception as e:
                print(f"[OCR GUI Error] Failed to display image: {e}")

        placeholder_lbl = ctk.CTkLabel(
            self.img_container,
            text=f"📷 Image File:\n{os.path.basename(self.image_path)}\n\n[Visual Mock Preview Mode]",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#94A3B8"
        )
        placeholder_lbl.pack(expand=True, pady=120)

    def _render_table_rows(self):
        # Clear existing table widgets
        for widget in self.table_scroll.winfo_children():
            widget.destroy()

        self.row_entries.clear()

        # Render Header Row
        row_idx = 0
        hdr_num = ctk.CTkLabel(self.table_scroll, text="#", width=30, font=ctk.CTkFont(size=11, weight="bold"), text_color="#38BDF8", fg_color="#1E293B")
        hdr_num.grid(row=row_idx, column=0, padx=2, pady=4, sticky="ew")

        for col_i, (label_text, _, col_width) in enumerate(self.COLUMNS, start=1):
            lbl = ctk.CTkLabel(
                self.table_scroll,
                text=label_text,
                width=col_width,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#F8FAFC",
                fg_color="#1E293B",
                corner_radius=4
            )
            lbl.grid(row=row_idx, column=col_i, padx=2, pady=4, sticky="ew")

        hdr_act = ctk.CTkLabel(self.table_scroll, text="Action", width=50, font=ctk.CTkFont(size=11, weight="bold"), text_color="#F8FAFC", fg_color="#1E293B")
        hdr_act.grid(row=row_idx, column=len(self.COLUMNS) + 1, padx=2, pady=4, sticky="ew")

        # Render Data Rows
        for r_i, record in enumerate(self.records, start=1):
            row_idx = r_i
            num_lbl = ctk.CTkLabel(self.table_scroll, text=str(r_i), width=30, font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8")
            num_lbl.grid(row=row_idx, column=0, padx=2, pady=2)

            entries_dict = {}
            for col_i, (label_text, key, col_width) in enumerate(self.COLUMNS, start=1):
                val = str(record.get(label_text, "") or record.get(key, ""))
                entry = ctk.CTkEntry(self.table_scroll, width=col_width, font=ctk.CTkFont(size=11), fg_color="#1E293B", text_color="#F8FAFC")
                entry.insert(0, val)
                entry.grid(row=row_idx, column=col_i, padx=2, pady=2, sticky="ew")
                entry.bind("<KeyRelease>", lambda e: self._update_math_audit())
                entries_dict[label_text] = entry

            self.row_entries.append(entries_dict)

            del_btn = ctk.CTkButton(
                self.table_scroll,
                text="❌",
                width=35,
                height=26,
                fg_color="#DC2626",
                hover_color="#991B1B",
                command=lambda idx=r_i-1: self._delete_table_row(idx)
            )
            del_btn.grid(row=row_idx, column=len(self.COLUMNS) + 1, padx=2, pady=2)

        self.right_title.configure(text=f"📊 Extracted Farmer Records ({len(self.records)} Rows - Excel View)")

    def _add_table_row(self):
        # Save current entry values to self.records first
        self.records = self._get_current_table_data()
        self.records.append(self._create_empty_row())
        self._render_table_rows()
        self._update_math_audit()

    def _delete_table_row(self, index: int):
        self.records = self._get_current_table_data()
        if 0 <= index < len(self.records):
            self.records.pop(index)
        if not self.records:
            self.records.append(self._create_empty_row())
        self._render_table_rows()
        self._update_math_audit()

    def _get_current_table_data(self) -> List[Dict[str, Any]]:
        current_data = []
        for r_i, entries_dict in enumerate(self.row_entries):
            row_data = {}
            for label_text, _, _ in self.COLUMNS:
                if label_text in entries_dict:
                    row_data[label_text] = entries_dict[label_text].get().strip()
                else:
                    row_data[label_text] = ""
            current_data.append(row_data)
        return current_data

    def _update_math_audit(self):
        data_rows = self._get_current_table_data()
        mismatches = []

        for r_i, row in enumerate(data_rows, start=1):
            farmer = row.get("Farmer Name", f"Row #{r_i}")
            pack_str = row.get("Pack Size (Kg)", "")
            bags_str = row.get("No. of Bags", "")
            qty_str = row.get("Quantity (Kg)", "")

            pack_num = self._extract_num(pack_str)
            bags_num = self._extract_num(bags_str)
            qty_num = self._extract_num(qty_str)

            if pack_num > 0 and bags_num > 0:
                calc_qty = pack_num * bags_num
                if qty_num > 0 and calc_qty != qty_num:
                    mismatches.append(f"Row #{r_i} ({farmer}): Pack ({pack_num} Kg) x Bags ({bags_num}) = {calc_qty} Kg != Qty ({qty_num} Kg)")

            mobile = re.sub(r"\D", "", row.get("Mobile Number", ""))
            if mobile and len(mobile) != 10:
                mismatches.append(f"Row #{r_i} ({farmer}): Mobile '{mobile}' is not 10 digits")

        if mismatches:
            self.audit_banner.configure(
                text=f"⚠️ AUDIT WARNINGS ({len(mismatches)}): {'; '.join(mismatches[:2])}",
                fg_color="#991B1B",
                text_color="#FCA5A5"
            )
        else:
            self.audit_banner.configure(
                text=f"✅ PASSED: All {len(data_rows)} Row(s) Verified & Math Correct",
                fg_color="#166534",
                text_color="#86EFAC"
            )

    def _extract_num(self, text: str) -> float:
        m = re.findall(r"[-+]?\d*\.\d+|\d+", str(text))
        return float(m[0]) if m else 0.0

    def _on_use_and_submit(self):
        data = self._get_current_table_data()
        self.result_action = "submit"
        self.destroy()
        if self.callback:
            self.callback("submit", data)

    def _on_save_excel_only(self):
        data = self._get_current_table_data()
        self.result_action = "save_excel"
        self.destroy()
        if self.callback:
            self.callback("save_excel", data)

    def _on_cancel(self):
        self.result_action = "cancel"
        self.destroy()
        if self.callback:
            self.callback("cancel", self.records)
