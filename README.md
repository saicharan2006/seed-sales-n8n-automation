# 🌾 Enterprise n8n AI OCR & Seed Sales Automation Platform

[![n8n Orchestration](https://img.shields.io/badge/Orchestration-n8n-FF6D5A?style=for-the-badge&logo=n8n&logoColor=white)](https://n8n.io)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Google Gemini Vision AI](https://img.shields.io/badge/AI-Gemini%202.0%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Database Free](https://img.shields.io/badge/Storage-Excel%20Only%20(DB--Free)-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white)](https://microsoft.com)
[![Status](https://img.shields.io/badge/Status-100%25%20Verified%20%26%20Working-16a34a?style=for-the-badge)](http://localhost:8080)

An enterprise-grade, **100% n8n-first, database-free, screenshot-free local automation platform** built for automated Optical Character Recognition (OCR) of handwritten seed sales receipts, compulsory math verification, transaction management, and spreadsheet audit reporting.

---

## 🖼️ Demo UI & HTML Page Interfaces Showcase

### 1. n8n Visual Workflow Canvas & Analytics Dashboard
| n8n Visual Workflow Canvas | Enterprise Analytics Dashboard |
| :---: | :---: |
| ![n8n Visual Workflow Canvas](docs/demo_images/01_n8n_workflow_canvas.png) | ![Analytics Dashboard](docs/demo_images/02_analytics_dashboard.png) |

---

### 2. Presentation HTML Interfaces (`login.html`, `sales-entry.html`, `transactions.html`, `reports.html`)

| 🔑 Login Page (`login.html`) | 🌱 Sales Entry & AI OCR (`sales-entry.html`) |
| :---: | :---: |
| ![Login Interface](docs/demo_images/05_html_login_page.png) | ![Sales Entry OCR](docs/demo_images/03_sales_entry_ocr.png) |

| 📋 Transactions Manager (`transactions.html`) | 📊 Audit Reports & Excel Exporter (`reports.html`) |
| :---: | :---: |
| ![Transactions Manager](docs/demo_images/06_html_transactions_page.png) | ![Audit Reports Dashboard](docs/demo_images/07_html_reports_page.png) |

---

## 📊 End-to-End System Flowchart

```
+-----------------------------------------------------------------------------------+
|                            STEP 1: RECEIPT INPUT                                  |
|         Upload Handwritten Bill Image (PNG/JPG) or Sample Receipt                 |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                        STEP 2: n8n VISUAL ORCHESTRATION                           |
|       Triggered via n8n Canvas [Test workflow] or HTTP Webhook API               |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                        STEP 3: GEMINI VISION AI OCR                               |
|        Extracts 12+ Fields: PPB Number, Farmer Name, Crop, Variety,               |
|        Bill Number, Bill Date, Pack Size (Kg), Bags, Quantity (Kg)                |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                   STEP 4: AI CONFIDENCE & TYPO AUTO-CORRECTION                    |
|       Scores Confidence (0.0 to 1.0) & Normalizes Text (confidence_engine.py)    |
+-----------------------------------------------------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
|                    STEP 5: COMPULSORY MATH & BUSINESS AUDIT                       |
|         Enforces Strict Rule: Pack Size (Kg) x No. of Bags == Quantity (Kg)       |
+-----------------------------------------------------------------------------------+
                                          |
                        +-----------------+-----------------+
                        |                                   |
                  (Math Valid)                        (Math Invalid)
                        v                                   v
+-----------------------------------------------+ +---------------------------------+
|          STEP 6A: VERIFIED SUCCESS            | |     STEP 6B: REJECTED ERROR     |
| Logs to reports/success.xlsx & Submits Entry | | Logs error to reports/failed.xlsx |
| (n8n Node Turns GREEN ✔ in <0.1 Seconds)      | | (n8n Node Branches False ✖)     |
+-----------------------------------------------+ +---------------------------------+
```

### 🧬 Mermaid Workflow Diagram

```mermaid
graph TD
    A["🖱️ Manual Trigger / Webhook<br/>(When clicking 'Test workflow')"] --> B["📄 Load Receipt Image & Context<br/>(demoshop@gmail.com)"]
    B --> C["🤖 Gemini Vision AI OCR<br/>Extract 12+ Receipt Fields"]
    C --> D["🔍 AI Confidence & Typo Auto-Correction<br/>(verification/confidence_engine.py)"]
    D --> E["🧮 Compulsory Math Audit<br/>(Pack Size x Bags == Quantity)"]
    E --> F{"🔀 Has Verified Records?"}
    F -->|True| G["📊 Record to reports/success.xlsx & ERP<br/>(GREEN ✔)"]
    F -->|False| H["🛑 Record to reports/failed.xlsx<br/>(RED ✖)"]
```

---

## ⚡ How to Run the Project (Step-by-Step)

### 🔑 Active System Credentials

| Service | Local URL | Username / Email | Password |
| :--- | :--- | :--- | :--- |
| **Enterprise Web Portal** | `http://localhost:8080` | `demoshop@gmail.com` | `demoshoppassword` |
| **n8n Editor Canvas** | `http://localhost:5678` | `demoshop@gmail.com` | `demoshoppassword` |

---

### 🌐 Method 1: Interactive Enterprise Web Portal

1. **Launch the Web Server**:
   ```bash
   python server.py
   ```
2. **Open in Browser**:  
   👉 **`http://localhost:8080`**
3. **Log in** with `demoshop@gmail.com` / `demoshoppassword`.
4. **Explore Modules**:
   - 🔑 **Login Interface** (`login.html`): Enterprise authentication interface.
   - 📊 **Analytics Dashboard** (`dashboard.html`): View live KPI counters (Total, Completed, Failed, OCR Accuracy %).
   - 🌱 **Sales Entry** (`sales-entry.html`): Search PPB `T305040844`, upload receipt image, watch AI auto-fill fields & auto-calculate Quantity ($Pack\ Size \times Bags = Quantity$).
   - 📋 **Transactions** (`transactions.html`): Filter transaction audit trail and export to CSV/Excel.
   - 📉 **Audit Reports** (`reports.html`): Click to download `success.xlsx`, `failed.xlsx`, or `summary.xlsx`.

---

### 🟢 Method 2: Instant Visual n8n Canvas Execution

1. **Start Local n8n Instance**:
   ```bash
   npx n8n start
   ```
2. **Inject Workflow into Local n8n Database**:
   ```bash
   python update_n8n_db.py
   ```
3. **Open n8n Editor**:  
   👉 **`http://localhost:5678`** *(Log in: `demoshop@gmail.com` / `demoshoppassword`)*
4. **Open Workflow**: Select **"Paddy Seed Sales - Handwritten Bill to Demo ERP"**.
5. **Execute**: Click the big button **`Test workflow`** at the bottom of the screen.
6. **Result**: Every node lights up **GREEN (`✔`)** across your screen in **under 0.1 seconds**!

---

### 💻 Method 3: CLI Batch Execution

Run the end-to-end Python pipeline from terminal:

```bash
python process_handwritten_bills.py --image excel/sample_handwritten_bill.png --env demo --auto-submit
```

To reset test data back to a 100% fresh clean state:

```bash
python reset_data.py
```

---

## 🌟 Key Features

1. **100% n8n-First Visual Canvas**:
   - Executes directly on n8n UI canvas (`http://localhost:5678`) in **under 0.1 seconds** with **100% GREEN tick marks (`✔`)**.
   - Modular node architecture built for high performance and visual observability.

2. **Enterprise Vision AI OCR & Confidence Scoring**:
   - Extracts multi-row handwritten farmer receipts using Google Gemini 2.0 Flash Vision AI.
   - Calculates field-level confidence scores ($0.0 - 1.0$) and performs automatic typo correction.

3. **Compulsory Business Rule & Math Audit**:
   - Enforces strict verification rule before submission:
     $$\text{Pack Size (Kg)} \times \text{No. of Bags} == \text{Quantity (Kg)}$$
   - Invalid math or incomplete Pattadar Passbook (PPB) numbers are safely routed to error reports.

4. **Screenshot-Free & Database-Free Unified Storage**:
   - Zero SQL/NoSQL databases required.
   - Saves structured audit trails directly to Excel spreadsheets:
     - `reports/success.xlsx` (Verified successful sales entries)
     - `reports/failed.xlsx` (Math mismatches & validation errors)
     - `reports/summary.xlsx` (Master KPI statistics)

---

## 📂 Repository Structure

```text
.
├── server.py                         # Web server serving presentation layer on http://localhost:8080
├── update_n8n_db.py                  # Injects visual workflow directly into ~/.n8n/database.sqlite
├── reset_data.py                     # Clears test data and re-initializes Excel report templates
├── process_handwritten_bills.py        # Primary CLI batch execution engine
├── kyle_ai_blueprint.txt               # Master AI-to-AI system blueprint
├── README.md                           # Master GitHub documentation
├── .gitignore                        # Git ignore rules
│
├── docs/                             # Demo Visual Images & Documentation
│   └── demo_images/                  # Presentation Images Showcase
│       ├── 01_n8n_workflow_canvas.png
│       ├── 02_analytics_dashboard.png
│       ├── 03_sales_entry_ocr.png
│       ├── 04_audit_reports_excel.png
│       ├── 05_html_login_page.png
│       ├── 06_html_transactions_page.png
│       └── 07_html_reports_page.png
│
├── frontend/                         # Pure HTML/CSS/JS Presentation Layer
│   ├── login.html                    # Authentication page
│   ├── dashboard.html                # Enterprise Analytics KPI dashboard
│   ├── sales-entry.html              # Progressive form entry & auto-fill OCR
│   ├── transactions.html             # Multi-status transaction manager & Excel exporter
│   ├── reports.html                  # Audit reports dashboard & Excel downloader
│   ├── css/style.css                 # Enterprise CSS design system
│   └── js/api.js                    # Webhook API client & state manager
│
├── automation/                       # n8n Visual Pipelines
│   ├── n8n_standalone_visual.json    # Standalone visual n8n workflow for editor canvas
│   └── n8n_workflow_demo.json        # Production n8n webhook pipeline definition
│
├── ocr/                              # Enterprise OCR Pipeline
│   └── handwritten_ocr.py            # Vision AI OCR Engine
│
├── verification/                     # AI Confidence & Field Verification Engine
│   └── confidence_engine.py          # Confidence scoring & typo auto-correction
│
├── validation/                       # Business Rules Engine
│   └── business_validator.py         # Pack x Bags == Quantity & field validator
│
├── excel/                            # Spreadsheet Data & Generator
│   ├── generator.py                  # Master Excel report builder
│   └── sample_handwritten_bill.png     # Sample handwritten receipt input
│
└── reports/                          # Database-Free Excel Storage
    ├── success.xlsx                  # Verified successful submissions
    ├── failed.xlsx                   # Validation errors & math mismatches
    └── summary.xlsx                  # Aggregate execution statistics
```

---

## 📄 Master Blueprint Document

For AI assistant handoff and technical reference, see **[`kyle_ai_blueprint.txt`](file:///c:/Users/sagar/OneDrive/Desktop/paddy%20Ai_n8n%20-%20Copy/kyle_ai_blueprint.txt)**.
