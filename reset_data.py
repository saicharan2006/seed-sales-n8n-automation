import os
import shutil
import pandas as pd

def reset_project_data():
    print("[RESET] Starting fresh data cleanup for College Project Demo...")

    # Directories to clear
    dirs_to_clean = ["reports", "uploads", "excel/uploads", "logs"]
    for d in dirs_to_clean:
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)
            print(f"  - Cleared directory: {d}")
        os.makedirs(d, exist_ok=True)

    # Re-initialize empty Excel report templates
    empty_df = pd.DataFrame()
    for report_file in ["reports/success.xlsx", "reports/failed.xlsx", "reports/mismatch.xlsx", "reports/summary.xlsx"]:
        empty_df.to_excel(report_file, index=False)
        print(f"  - Initialized fresh empty report: {report_file}")

    print("[SUCCESS] All test data, reports, and logs have been reset! Ready for fresh demo run.")

if __name__ == "__main__":
    reset_project_data()
