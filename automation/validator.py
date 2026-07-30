import re
from typing import Tuple

class Validator:
    @staticmethod
    def verify_passbook_number(website_passbook: str, excel_passbook: str) -> Tuple[bool, str]:
        web_clean = str(website_passbook).strip().upper()
        excel_clean = str(excel_passbook).strip().upper()

        if web_clean == excel_clean:
            return True, f"Passbook match: {web_clean}"
        return False, f"Passbook mismatch! Website: '{web_clean}' vs Excel: '{excel_clean}'"

    @staticmethod
    def verify_calculated_quantity(packet_size: str, bags_str: str, displayed_qty_str: str) -> Tuple[bool, float, float, str]:
        try:
            # Extract numeric value from Packet Size (e.g. "10 KGS" -> 10)
            packet_numeric = float(re.sub(r"[^\d.]", "", str(packet_size)))
            bags_numeric = float(re.sub(r"[^\d.]", "", str(bags_str)))
            expected_qty = packet_numeric * bags_numeric

            # Extract numeric value from Displayed Quantity (e.g. "20 KGS" -> 20)
            displayed_numeric = float(re.sub(r"[^\d.]", "", str(displayed_qty_str)))

            if abs(expected_qty - displayed_numeric) < 0.001:
                return True, expected_qty, displayed_numeric, f"Quantity verified: {displayed_numeric} KGS"
            else:
                return False, expected_qty, displayed_numeric, f"Quantity mismatch! Expected {expected_qty} KGS but displayed {displayed_numeric} KGS"
        except Exception as e:
            return False, 0.0, 0.0, f"Error calculating quantity: {str(e)}"
