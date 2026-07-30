import os
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd

class ExcelReader:
    def __init__(self, file_path: str):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Excel file not found at: {file_path}")
        self.file_path = file_path

    def read_records(self) -> List[Dict[str, Any]]:
        df = pd.read_excel(self.file_path, dtype=str)
        df = df.fillna("")

        records = []
        for index, row in df.iterrows():
            farmer_name = str(row.get("Farmer Name", "") or row.get("farmer_name", "")).strip()
            ppb = str(row.get("PPB Number", "") or row.get("ppb_number", "")).strip()
            passbook = str(row.get("Pattadar Passbook Number", "") or row.get("passbook_number", "") or ppb).strip()
            mobile = str(row.get("Mobile Number", "") or row.get("mobile_number", "")).strip()
            crop = str(row.get("Crop", "") or row.get("crop", "PADDY")).strip()
            variety = str(row.get("Variety", "") or row.get("variety", "")).strip()
            company = str(row.get("Company Name", "") or row.get("company_name", "")).strip()
            lot_number = str(row.get("Lot Number", "") or row.get("lot_number", "")).strip()
            bill_number = str(row.get("Bill Number", "") or row.get("bill_number", "")).strip()
            bill_date_raw = str(row.get("Bill Date", "") or row.get("bill_date", "")).strip()
            packet_size = str(row.get("Pack Size (Kg)", "") or row.get("Packet Size", "") or row.get("packet_size", "")).strip()
            bags = str(row.get("No. of Bags", "") or row.get("Number of Bags", "") or row.get("number_of_bags", "")).strip()
            expected_qty = str(row.get("Quantity (Kg)", "") or row.get("Quantity", "") or row.get("quantity", "")).strip()
            test_cat = str(row.get("Test Category", "Real Excel Upload")).strip()

            record = {
                "row_index": index + 2,
                "farmer_name": farmer_name,
                "ppb_number": ppb,
                "passbook_number": passbook,
                "mobile_number": mobile,
                "crop": crop,
                "variety": variety,
                "company_name": company,
                "lot_number": lot_number,
                "bill_number": bill_number,
                "bill_date": self._normalize_date(bill_date_raw),
                "packet_size": packet_size,
                "number_of_bags": bags,
                "expected_quantity": expected_qty,
                "test_category": test_cat
            }
            records.append(record)
        return records

    def _normalize_date(self, raw_date: str) -> str:
        if not raw_date:
            return datetime.now().strftime("%Y-%m-%d")
        
        raw_date = str(raw_date).split(" ")[0].strip()

        date_formats = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"]
        for fmt in date_formats:
            try:
                dt = datetime.strptime(raw_date, fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        return raw_date
