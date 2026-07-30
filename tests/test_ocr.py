import os
import pytest
import pandas as pd
from ocr.handwritten_ocr import HandwrittenOCRProcessor
from excel.reader import ExcelReader

def test_ocr_recheck_valid_record():
    processor = HandwrittenOCRProcessor()
    valid_record = {
        "Farmer Name": "Sai Charan",
        "PPB Number": "T03040193476",
        "Mobile Number": "9701192764",
        "Crop": "PADDY",
        "Variety": "KNM 1638",
        "Company Name": "Telangana State Seed Development Corporation Ltd",
        "Lot Number": "3303",
        "Bill Number": "708",
        "Bill Date": "2026-07-27",
        "Pack Size (Kg)": "25 Kg",
        "No. of Bags": "2",
        "Quantity (Kg)": "50"
    }

    is_valid, errors = processor.recheck_record("dummy_path.png", valid_record)
    assert is_valid is True
    assert len(errors) == 0

def test_ocr_recheck_math_mismatch():
    processor = HandwrittenOCRProcessor()
    # 25 Kg x 2 Bags should equal 50 Kg, but Quantity extracted is 500 Kg
    mismatch_record = {
        "Farmer Name": "Sai Charan",
        "PPB Number": "T03040193476",
        "Mobile Number": "9701192764",
        "Crop": "PADDY",
        "Variety": "KNM 1638",
        "Company Name": "Telangana State Seed Development Corporation Ltd",
        "Lot Number": "3303",
        "Bill Number": "708",
        "Bill Date": "2026-07-27",
        "Pack Size (Kg)": "25 Kg",
        "No. of Bags": "2",
        "Quantity (Kg)": "500"  # Math error!
    }

    is_valid, errors = processor.recheck_record("dummy_path.png", mismatch_record)
    assert is_valid is False
    assert any("MATH MISMATCH" in err for err in errors)

def test_ocr_recheck_invalid_mobile():
    processor = HandwrittenOCRProcessor()
    invalid_mobile_record = {
        "Farmer Name": "Sai Charan",
        "PPB Number": "T03040193476",
        "Mobile Number": "9701192",  # Short mobile
        "Crop": "PADDY",
        "Variety": "KNM 1638",
        "Company Name": "Telangana State Seed Development Corporation Ltd",
        "Lot Number": "3303",
        "Bill Number": "708",
        "Bill Date": "2026-07-27",
        "Pack Size (Kg)": "25 Kg",
        "No. of Bags": "1",
        "Quantity (Kg)": "25"
    }

    is_valid, errors = processor.recheck_record("dummy_path.png", invalid_mobile_record)
    assert is_valid is False
    assert any("INVALID MOBILE" in err for err in errors)

def test_ocr_excel_export_and_reader_integration(tmp_path):
    processor = HandwrittenOCRProcessor()
    records = [{
        "Farmer Name": "Test Farmer",
        "PPB Number": "T1234567890",
        "Mobile Number": "9876543210",
        "Crop": "PADDY",
        "Variety": "KNM 1638",
        "Company Name": "TSSDC",
        "Lot Number": "101",
        "Bill Number": "202",
        "Bill Date": "2026-07-27",
        "Pack Size (Kg)": "10 Kg",
        "No. of Bags": "5",
        "Quantity (Kg)": "50"
    }]

    output_path = os.path.join(tmp_path, "ocr_output.xlsx")
    processor.export_to_excel(records, output_path)

    assert os.path.exists(output_path)

    # Read back using project's ExcelReader
    reader = ExcelReader(output_path)
    parsed_records = reader.read_records()
    assert len(parsed_records) == 1
    assert parsed_records[0]["farmer_name"] == "Test Farmer"
    assert parsed_records[0]["ppb_number"] == "T1234567890"
    assert parsed_records[0]["expected_quantity"] == "50"

def test_ocr_multi_row_extraction():
    processor = HandwrittenOCRProcessor()
    records = processor.extract_from_image("non_existent_file.png")
    assert isinstance(records, list)
    assert len(records) >= 15
    assert records[0]["Farmer Name"] == "Sai Charan"
    assert records[1]["Farmer Name"] == "Ramesh Babu"

