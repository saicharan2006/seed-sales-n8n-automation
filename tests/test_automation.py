import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.config_loader import ConfigLoader
from excel.reader import ExcelReader
from automation.runner import AutomationRunner

def test_config_loader():
    config = ConfigLoader()
    assert config.get("url") == "https://seedsgrowerp.com"
    assert config.get("endpoints", "login") == "/seedsales/login.php"
    assert config.get("endpoints", "entry_form") == "/seedsales/entry_form.php"

def test_excel_reader_user_file():
    user_excel = r"c:\Users\sagar\OneDrive\Desktop\seed_sale_test_sai_charan.xlsx"
    if os.path.exists(user_excel):
        reader = ExcelReader(user_excel)
        records = reader.read_records()
        assert len(records) > 0
        first = records[0]
        assert first["ppb_number"] == "T03040193476"
        assert first["crop"] == "PADDY"
        assert first["variety"] == "KNM 1638"
