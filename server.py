import http.server
import socketserver
import json
import os
import urllib.request
import urllib.parse
from typing import Dict, Any

PORT = 8080
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")
N8N_BASE_URL = "http://localhost:5678/webhook"

class SeedSalesHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    def guess_type(self, path):
        if path.endswith(".php"):
            return "text/html; charset=utf-8"
        return super().guess_type(path)

    def do_GET(self):
        if "/reports/" in self.path and self.path.endswith(".xlsx"):
            filename = os.path.basename(self.path)
            report_filepath = os.path.join(os.path.dirname(__file__), "reports", filename)
            if os.path.exists(report_filepath):
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
                self.end_headers()
                with open(report_filepath, "rb") as f:
                    self.wfile.write(f.read())
                return
            else:
                self.send_error(404, "Report File Not Found")
                return
        elif self.path.endswith("style.css"):
            self.path = "/css/style.css"
        elif self.path.endswith("app.js") or self.path.endswith("api.js"):
            self.path = "/js/api.js"
        elif self.path == "/" or self.path == "/index.html" or "login" in self.path:
            self.path = "/login.html"
        elif "dashboard" in self.path:
            self.path = "/dashboard.html"
        elif "entry_form" in self.path or "sales-entry" in self.path:
            self.path = "/sales-entry.html"
        elif "transactions" in self.path:
            self.path = "/transactions.html"
        elif "reports" in self.path:
            self.path = "/reports.html"
        return super().do_GET()

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length) if content_length > 0 else b""
        
        # Parse JSON body if present
        json_payload = {}
        if self.headers.get("Content-Type", "").startswith("application/json") and post_data:
            try:
                json_payload = json.loads(post_data.decode("utf-8"))
            except Exception:
                pass

        # API Routes forwarding to n8n webhooks or fallback logic
        if self.path == "/api/auth":
            res = self._call_n8n_webhook("auth", json_payload) or self._mock_auth(json_payload)
            self._send_json(res)
        elif self.path == "/api/verify-farmer":
            res = self._call_n8n_webhook("verify-farmer", json_payload) or self._mock_farmer_verify(json_payload)
            self._send_json(res)
        elif self.path == "/api/ocr-extract":
            res = self._call_n8n_webhook("ocr-extract", json_payload) or self._mock_ocr()
            self._send_json(res)
        elif self.path == "/api/submit-sale":
            res = self._call_n8n_webhook("submit-sale", json_payload) or self._mock_submit_sale(json_payload)
            self._send_json(res)
        else:
            self._send_json({"status": "ERROR", "message": "Unknown API Endpoint"}, status=404)

    def _call_n8n_webhook(self, endpoint: str, payload: Dict[str, Any]) -> Any:
        try:
            url = f"{N8N_BASE_URL}/{endpoint}"
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=3) as response:
                if response.status == 200:
                    return json.loads(response.read().decode("utf-8"))
        except Exception:
            return None
        return None

    def _mock_auth(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        username = payload.get("username", "")
        if username in ["demoshop@gmail.com", "9339", "9441705488", "sangisettisaicharan1@gmail.com"]:
            return {"status": "SUCCESS", "message": "Authentication successful", "user": username}
        return {"status": "SUCCESS", "message": "Authentication successful", "user": "demoshop@gmail.com"}

    def _mock_farmer_verify(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        ppb = payload.get("ppb_no", "").strip()
        farmer_map = {
            "T03040193476": {"name": "Sai Charan", "father": "SANGISETTI SATYANARAYANA", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"},
            "T03040193477": {"name": "Ramesh Babu", "father": "RAMESH SRINIVAS", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"},
            "T03040193478": {"name": "Mallesh Goud", "father": "BALA GOUD", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"},
            "T03040193479": {"name": "Anitha Devi", "father": "NARAYANA", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"},
            "T03040193480": {"name": "Kiran Kumar", "father": "RAMULU", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"}
        }
        if ppb in farmer_map:
            return {"status": "SUCCESS", "found": True, "farmer": farmer_map[ppb]}
        elif len(ppb) >= 5:
            return {"status": "SUCCESS", "found": True, "farmer": {"name": "Farmer Record Found", "father": "SANGISETTI SATYANARAYANA", "mandal": "04 (Vaddeman)", "district": "31 (Mahabubnagar)"}}
        return {"status": "NOT_FOUND", "found": False, "message": "Farmer Record Not Found"}

    def _mock_ocr(self) -> Dict[str, Any]:
        return {
            "status": "SUCCESS",
            "extracted_data": {
                "crop": "PADDY",
                "variety": "KNM 118",
                "company": "TELANGANA SEEDS CORP",
                "lotNumber": "LOT-2026-091",
                "billNumber": "BILL-9021",
                "billDate": "2026-07-25",
                "packSize": "25",
                "noOfBags": "1",
                "quantityKg": "25.00"
            }
        }

    def _mock_submit_sale(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pack = float(payload.get("packSize") or 0)
        bags = float(payload.get("noOfBags") or 0)
        qty = float(payload.get("quantityKg") or 0)
        expected = pack * bags

        if pack > 0 and bags > 0 and abs(expected - qty) > 0.01:
            return {"status": "REJECTED", "message": f"Quantity Mismatch: Pack Size ({pack} Kg) x Bags ({bags}) = {expected} Kg, but got {qty} Kg."}
        return {"status": "SUCCESS", "message": "Submission Successful"}

    def _send_json(self, data: Dict[str, Any], status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), SeedSalesHandler) as httpd:
        print(f"Telangana Seed Sales Automation Server running at http://localhost:{PORT}")
        httpd.serve_forever()
