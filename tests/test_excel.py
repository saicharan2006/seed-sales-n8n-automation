import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from excel.generator import generate_sample_excel
from excel.reader import ExcelReader

def test_excel_generation_and_reading(tmp_path):
    output_file = str(tmp_path / "test_sample.xlsx")
    generated_path = generate_sample_excel(output_file, total_records=20)
    assert os.path.exists(generated_path)

    reader = ExcelReader(generated_path)
    records = reader.read_records()
    assert len(records) > 0
    
    first = records[0]
    assert "ppb_number" in first
    assert "passbook_number" in first
    assert "crop" in first
    assert "variety" in first
    assert "company_name" in first
    assert "lot_number" in first
    assert "bill_number" in first
    assert "bill_date" in first
    assert "packet_size" in first
    assert "number_of_bags" in first

def test_date_normalization():
    reader = ExcelReader.__new__(ExcelReader)
    assert reader._normalize_date("25-07-2026") == "2026-07-25"
    assert reader._normalize_date("2026-07-25") == "2026-07-25"
    assert reader._normalize_date("25/07/2026") == "2026-07-25"
