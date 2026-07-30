import os
import sys
import argparse
from typing import List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from ocr.handwritten_ocr import HandwrittenOCRProcessor
from config.config_loader import ConfigLoader

def process_bills(input_path: str, output_excel: str = None, auto_submit: bool = False, review_gui: bool = False):
    """
    Main processing pipeline for handwritten bill images:
    1. Pass 1: Extraction via Vision OCR.
    2. Pass 2: Compulsory Re-checking (Visual + Math + Format validation).
    3. Optional Interactive Side-by-Side Visual Review (--review).
    4. Excel Generation.
    5. Optional Automated Headless Web Submission.
    """
    if not output_excel:
        output_excel = os.path.join(PROJECT_ROOT, "excel", "handwritten_extracted_input.xlsx")

    mismatch_excel = os.path.join(PROJECT_ROOT, "reports", "ocr_mismatch.xlsx")
    os.makedirs(os.path.dirname(output_excel), exist_ok=True)
    os.makedirs(os.path.dirname(mismatch_excel), exist_ok=True)

    image_files: List[str] = []
    if os.path.isfile(input_path):
        image_files.append(input_path)
    elif os.path.isdir(input_path):
        valid_exts = (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp")
        for root, _, files in os.walk(input_path):
            for f in files:
                if f.lower().endswith(valid_exts):
                    image_files.append(os.path.join(root, f))

    if not image_files:
        print(f"[WARNING] No image files found at: {input_path}")
        placeholder_path = os.path.join(PROJECT_ROOT, "excel", "sample_handwritten_bill.png")
        image_files.append(placeholder_path)

    print("==========================================================")
    print("[PROCESS] STARTING HANDWRITTEN BILL EXTRACTION & RE-CHECKING")
    print(f"Found {len(image_files)} image file(s) to process.")
    print("==========================================================")

    processor = HandwrittenOCRProcessor()
    verified_records = []
    mismatched_records = []

    for idx, img in enumerate(image_files, start=1):
        print(f"\n[Image {idx}/{len(image_files)}] Processing: {os.path.basename(img)}")
        
        # Pass 1: Vision Extraction
        extracted_records = processor.extract_from_image(img)
        if isinstance(extracted_records, dict):
            extracted_records = [extracted_records]

        print(f"  |-- Pass 1 Extracted Data: {len(extracted_records)} Farmer Record(s) found.")
        for r_i, rec in enumerate(extracted_records, start=1):
            print(f"      [{r_i}] Farmer='{rec.get('Farmer Name')}', PPB='{rec.get('PPB Number')}', Qty='{rec.get('Quantity (Kg)')}'")

        # Interactive Visual Review if --review is active
        if review_gui:
            import customtkinter as ctk
            from gui.ocr_review_dialog import OCRReviewDialog
            
            print("  |-- Launching Interactive Side-by-Side Visual Verification Dialog...")
            root = ctk.CTk()
            root.withdraw()

            review_result = {"action": "cancel", "data": extracted_records}
            def handle_result(act, data):
                review_result["action"] = act
                review_result["data"] = data
                root.quit()

            dialog = OCRReviewDialog(root, image_path=img, extracted_data=extracted_records, callback=handle_result)
            root.mainloop()

            if review_result["action"] == "cancel":
                print("  |-- Visual Review: User CANCELLED submission.")
                continue

            extracted_records = review_result["data"]
            if review_result["action"] == "submit":
                auto_submit = True

        # Pass 2: Compulsory Re-checking for all extracted records
        for rec in extracted_records:
            is_valid, errors = processor.recheck_record(img, rec)
            if is_valid:
                verified_records.append(rec)
            else:
                print(f"  |-- Pass 2 Re-Check [FAILED] for Farmer '{rec.get('Farmer Name')}':")
                for err in errors:
                    print(f"      * {err}")
                mismatched_entry = dict(rec)
                mismatched_entry["Recheck_Errors"] = " | ".join(errors)
                mismatched_entry["Image_Path"] = img
                mismatched_records.append(mismatched_entry)

    # Export Results
    if verified_records:
        saved_excel = processor.export_to_excel(verified_records, output_excel)
        print(f"\n[SUCCESS] Created Verified Input Excel ({len(verified_records)} records): {saved_excel}")

    if mismatched_records:
        saved_mismatch = processor.export_mismatches(mismatched_records, mismatch_excel)
        print(f"[WARNING] Created OCR Mismatch Report ({len(mismatched_records)} records): {saved_mismatch}")

    print("\n==========================================================")
    print(f"SUMMARY: {len(verified_records)} Verified | {len(mismatched_records)} Mismatched")
    print("==========================================================")

    # Step 4: Optional Automated Headless Web Submission
    if auto_submit and verified_records:
        print("\n[LAUNCH] LAUNCHING HEADLESS WEB AUTOMATION ON seedsgrowerp.com ...")
        from automation.runner import AutomationRunner
        runner = AutomationRunner(excel_path=output_excel)
        runner.run()

def main():
    parser = argparse.ArgumentParser(description="Handwritten Bill OCR & Compulsory Dual-Check Processor")
    parser.add_argument("--image", type=str, default="excel/sample_handwritten_bill.png", help="Path to handwritten bill image or directory of images")
    parser.add_argument("--output", type=str, default=None, help="Output Excel file path")
    parser.add_argument("--env", type=str, choices=["production", "demo"], default=None, help="Target environment: production (seedsgrowerp.com) or demo (http://localhost:8080)")
    parser.add_argument("--auto-submit", action="store_true", help="Automatically trigger Playwright live automation after extraction and verification")
    parser.add_argument("--review", action="store_true", help="Launch side-by-side interactive visual verification dialog before saving and submitting")

    args = parser.parse_args()
    if args.env:
        ConfigLoader().set_environment(args.env)
    process_bills(input_path=args.image, output_excel=args.output, auto_submit=args.auto_submit, review_gui=args.review)

if __name__ == "__main__":
    main()


