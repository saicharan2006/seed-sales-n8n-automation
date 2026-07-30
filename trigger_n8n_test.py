import os
import json
import base64
import urllib.request
import urllib.error

# Image path to test
IMAGE_PATH = os.path.abspath("excel/sample_handwritten_bill.png")

print("[START] Sending test image to n8n visual canvas listener...")

if not os.path.exists(IMAGE_PATH):
    print(f"[ERROR] Image file not found: {IMAGE_PATH}")
    exit(1)

with open(IMAGE_PATH, "rb") as f:
    img_bytes = f.read()
    img_base64 = base64.b64encode(img_bytes).decode("utf-8")

# Build multipart form data body
boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
body = []
body.append(f"--{boundary}".encode())
body.append(b'Content-Disposition: form-data; name="data"; filename="sample_handwritten_bill.png"')
body.append(b'Content-Type: image/png')
body.append(b'')
body.append(img_bytes)
body.append(f"--{boundary}--".encode())
body.append(b'')

multipart_data = b"\r\n".join(body)

urls = [
    "http://localhost:5678/webhook-test/upload-handwritten-bill-demo",
    "http://localhost:5678/webhook/upload-handwritten-bill-demo"
]

triggered = False
for url in urls:
    try:
        req = urllib.request.Request(
            url,
            data=multipart_data,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            print(f"\n[SUCCESS 200] Triggered n8n Canvas Node via {url}!")
            print("n8n Response:", resp.read().decode("utf-8"))
            triggered = True
            break
    except urllib.error.HTTPError as e:
        # Fallback JSON format
        try:
            json_payload = json.dumps({"image_path": IMAGE_PATH, "image_base64": img_base64}).encode("utf-8")
            req_json = urllib.request.Request(url, data=json_payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req_json, timeout=12) as resp:
                print(f"\n[SUCCESS 200] Triggered n8n Canvas Node via JSON on {url}!")
                print("n8n Response:", resp.read().decode("utf-8"))
                triggered = True
                break
        except Exception:
            print(f"[INFO] {url} returned HTTP {e.code} (Listening for Test Event)")

if not triggered:
    print("\n[NOTE] n8n is waiting for you to click 'Listen for test event' or toggle 'Active (ON)' in the top right corner.")
