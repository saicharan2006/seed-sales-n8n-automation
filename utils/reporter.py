import os
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

class ExcelReporter:
    def __init__(self, reports_dir: str = None):
        if not reports_dir:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            reports_dir = os.path.join(project_root, "reports")
        self.reports_dir = reports_dir
        os.makedirs(self.reports_dir, exist_ok=True)
        self.results: List[Dict[str, Any]] = []

    def record_result(self, ppb_number: str, farmer_name: str, status: str, reason: str, screenshot: str, exec_time_sec: float, row_details: Dict[str, Any]):
        self.results.append({
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "PPB Number": ppb_number,
            "Farmer Name": farmer_name,
            "Status": status, # SUCCESS, MISMATCH, FAILED
            "Reason": reason,
            "Successful Screenshot": screenshot if status == "SUCCESS" else "N/A",
            "Execution Time (s)": round(exec_time_sec, 2),
            "Pattadar Passbook": row_details.get("passbook_number", ""),
            "Crop": row_details.get("crop", ""),
            "Variety": row_details.get("variety", ""),
            "Company Name": row_details.get("company_name", ""),
            "Lot Number": row_details.get("lot_number", ""),
            "Bill Number": row_details.get("bill_number", ""),
            "Bill Date": row_details.get("bill_date", ""),
            "Packet Size": row_details.get("packet_size", ""),
            "Bags": row_details.get("number_of_bags", ""),
            "Expected Quantity (Kg)": row_details.get("expected_quantity", "")
        })

    def generate_final_reports(self) -> Dict[str, str]:
        df_all = pd.DataFrame(self.results)

        success_path = os.path.join(self.reports_dir, "success.xlsx")
        failed_path = os.path.join(self.reports_dir, "failed.xlsx")
        mismatch_path = os.path.join(self.reports_dir, "mismatch.xlsx")
        summary_path = os.path.join(self.reports_dir, "summary.xlsx")

        if not df_all.empty:
            df_success = df_all[df_all["Status"] == "SUCCESS"]
            df_failed = df_all[df_all["Status"] == "FAILED"]
            df_mismatch = df_all[df_all["Status"] == "MISMATCH"]

            # Master summary dataframe
            total_records = len(df_all)
            success_count = len(df_success)
            failed_count = len(df_failed)
            mismatch_count = len(df_mismatch)

            summary_data = [{
                "Report Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Total Records Processed": total_records,
                "Success Count": success_count,
                "Failed Count": failed_count,
                "Mismatch Count": mismatch_count,
                "Success Rate (%)": round((success_count / total_records * 100), 2) if total_records > 0 else 0.0
            }]
            df_summary = pd.DataFrame(summary_data)
        else:
            df_success = df_failed = df_mismatch = df_summary = pd.DataFrame()

        df_success.to_excel(success_path, index=False)
        df_failed.to_excel(failed_path, index=False)
        df_mismatch.to_excel(mismatch_path, index=False)
        df_summary.to_excel(summary_path, index=False)

        return {
            "success": success_path,
            "failed": failed_path,
            "mismatch": mismatch_path,
            "summary": summary_path
        }
