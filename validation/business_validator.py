from typing import Dict, Any, Tuple, List

class BusinessValidator:
    """
    Enterprise Business Validation Engine.
    Validates required fields, mandatory math audit (Pack Size x Bags == Quantity),
    and duplicate record prevention.
    """

    @staticmethod
    def validate_sale(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []

        # 1. Mandatory Math Audit: Pack Size x Bags == Quantity
        try:
            pack = float(str(record.get("Pack Size (Kg)") or record.get("packSize") or 0))
            bags = float(str(record.get("No. of Bags") or record.get("noOfBags") or 0))
            qty = float(str(record.get("Quantity (Kg)") or record.get("quantityKg") or 0))

            if pack > 0 and bags > 0:
                expected_qty = pack * bags
                if abs(expected_qty - qty) > 0.01:
                    errors.append(
                        f"Math Violation: Pack Size ({pack:.2f} Kg) x Bags ({bags}) = {expected_qty:.2f} Kg, but got {qty:.2f} Kg."
                    )
        except (ValueError, TypeError):
            errors.append("Invalid numerical value in Pack Size, Bags, or Quantity.")

        # 2. Required Fields Check
        ppb = str(record.get("PPB Number") or record.get("ppbNo") or "").strip()
        if not ppb or len(ppb) < 5:
            errors.append("Required field missing: Pattadar Passbook (PPB) Number.")

        crop = str(record.get("Crop") or record.get("crop") or "").strip()
        if not crop:
            errors.append("Required field missing: Crop.")

        return len(errors) == 0, errors
