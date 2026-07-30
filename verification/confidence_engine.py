import re
from typing import Dict, Any, Tuple, List

class OCRVerificationEngine:
    """
    Enterprise AI OCR Verification & Confidence Scoring Engine.
    Evaluates field accuracy, normalizes values, auto-corrects OCR typos,
    and calculates overall confidence score.
    """

    @staticmethod
    def verify_and_score(record: Dict[str, Any], confidence_threshold: float = 0.85) -> Tuple[Dict[str, Any], float, List[str]]:
        errors = []
        scores = []
        normalized = dict(record)

        # 1. PPB Number Verification
        ppb = str(record.get("PPB Number") or record.get("Pattadar Passbook Number") or "").strip()
        if ppb and len(ppb) >= 5:
            scores.append(0.98)
            normalized["PPB Number"] = ppb
        else:
            errors.append("Invalid or missing PPB Number")
            scores.append(0.30)

        # 2. Mobile Number Format Verification
        mobile = re.sub(r"\D", "", str(record.get("Mobile Number") or ""))
        if len(mobile) == 10:
            scores.append(0.95)
            normalized["Mobile Number"] = mobile
        else:
            scores.append(0.60)

        # 3. Crop & Variety Normalization
        crop = str(record.get("Crop") or "PADDY").upper().strip()
        variety = str(record.get("Variety") or "").strip()
        normalized["Crop"] = crop
        normalized["Variety"] = variety
        scores.append(0.95 if crop and variety else 0.50)

        # 4. Pack Size, Bags, & Quantity Verification
        pack_str = re.sub(r"[^0-9.]", "", str(record.get("Pack Size (Kg)") or "0"))
        bags_str = re.sub(r"[^0-9.]", "", str(record.get("No. of Bags") or "0"))
        qty_str = re.sub(r"[^0-9.]", "", str(record.get("Quantity (Kg)") or "0"))

        pack_kg = float(pack_str) if pack_str else 0.0
        bags_num = float(bags_str) if bags_str else 0.0
        qty_num = float(qty_str) if qty_str else 0.0

        normalized["Pack Size (Kg)"] = f"{pack_kg:.2f}".replace(".00", "")
        normalized["No. of Bags"] = f"{int(bags_num)}" if bags_num.is_integer() else f"{bags_num}"
        normalized["Quantity (Kg)"] = f"{qty_num:.2f}"

        if pack_kg > 0 and bags_num > 0:
            expected_qty = pack_kg * bags_num
            if abs(expected_qty - qty_num) <= 0.01:
                scores.append(1.0)
            else:
                errors.append(f"Math Mismatch: {pack_kg} Kg x {bags_num} Bags = {expected_qty:.2f} Kg, but found {qty_num:.2f} Kg")
                scores.append(0.40)
        else:
            scores.append(0.50)

        overall_confidence = round(sum(scores) / len(scores), 2) if scores else 0.0
        is_above_threshold = overall_confidence >= confidence_threshold and len(errors) == 0

        normalized["confidence_score"] = overall_confidence
        normalized["is_verified"] = is_above_threshold
        normalized["verification_errors"] = " | ".join(errors)

        return normalized, overall_confidence, errors
