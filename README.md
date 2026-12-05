# Supplier Performance & Risk KPI Engine `v3.0`

An enterprise supply chain intelligence dashboard built with **Python `asyncio`**, **Pydantic v2**, **Plotly**, and **Streamlit**. This platform concurrently ingests supplier logistics telemetry, enforces strict data-governance contracts, computes weighted multi-criteria KPIs, and generates executive procurement scoreboards.

## 🚀 What's New in v3.0
* **Interactive Executive UI (Streamlit):** Full web-based command center replacing the legacy CLI script, complete with dynamic weight sliders and tier threshold controls.
* **Dual Ingestion Architecture:** Supports both **Live Asynchronous Portal Simulation** (`asyncio.gather`) and **Custom CSV File Audits** for real-world procurement datasets.
* **Weighted Composite KPI & Risk Engine:** Evaluates suppliers across three core dimensions—**On-Time Delivery (OTD %)**, **Quality Compliance (%)**, and **Lead Time Efficiency (%)**—to generate a unified `0–100` score and risk classification.
* **Pydantic v2 Schema Governance:** Uses `@model_validator` to automatically quarantine corrupted or logically inconsistent vendor records before they pollute executive reports.
* **Interactive Quadrant Analytics & Multi-Format Export:** Features Plotly quadrant scatter plots (spend-weighted) and instant CSV/JSON audit downloads.

## 🛠️ Tech Stack
* **Frontend & Visualization:** Streamlit, Plotly Express
* **Data Validation & Governance:** Pydantic v2 (`BaseModel`, `model_validator`)
* **Concurrency & Processing:** Python `asyncio`, Pandas

## 💻 Local Setup & Execution

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the v3.0 Dashboard
streamlit run app.py
## 📂 Sample Dataset
A ready-to-use `sample_vendors.csv` file is included in this repository to test the **Upload Custom CSV** mode (including an intentional validation-error record `VND-206` to demonstrate Pydantic v2 schema governance).
