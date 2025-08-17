# Vahan Registration Dashboard — Investor-Focused (Streamlit)

This project implements the assignment to build a **clean, investor-friendly** dashboard for India's vehicle registration trends using the Vahan dashboard as the source.

> **Note:** Because the public Vahan site doesn't expose a straightforward API and often uses dynamic pages, this starter includes:
> - A **ready-to-run Streamlit app** using **sample CSVs** (you can replace them with real exports).
> - A documented **`etl/fetch_vahan.py`** script showing how to scrape (Selenium fallback) and persist data.
> - Modular processing in **`etl/process.py`** for calculating **YoY** and **QoQ** growth for **vehicle types (2W/3W/4W)** and **manufacturers**.

---

## 🚀 Quick Start

```bash
# 1) Create & activate a virtual environment (optional but recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the dashboard
streamlit run app.py
```

The app boots with **sample data** in `/data`. Swap in your actual CSVs when you have them.

---

## 📂 Project Structure

```
vahan_dashboard_assignment/
├─ app.py                      # Streamlit dashboard
├─ requirements.txt
├─ README.md
├─ data/
│  ├─ sample_vehicle_type.csv  # Monthly 2W/3W/4W totals
│  └─ sample_manufacturer.csv  # Monthly manufacturer totals by category
├─ etl/
│  ├─ fetch_vahan.py           # Scraping/collection (requests + Selenium fallback)
│  └─ process.py               # Clean, aggregate, YoY/QoQ functions
├─ sql/
│  ├─ schema.sql               # Optional SQLite schema
│  └─ queries.sql              # Example analytical queries
└─ docs/
   └─ insights-template.md     # Talking points for the video
```

---

## 📊 Data Contracts (CSV Schemas)

### `data/sample_vehicle_type.csv`
| month (YYYY-MM) | category | registrations |
|---|---|---|
| 2024-01 | 2W | 123456 |

### `data/sample_manufacturer.csv`
| month (YYYY-MM) | category | manufacturer | registrations |
|---|---|---|---|
| 2024-01 | 2W | Hero | 12345 |

> **Assumptions**: "month" is the registration month; "category" ∈ {2W,3W,4W}.

---

## 📈 How YoY and QoQ are computed

- **YoY %** = `(current_period - same_period_last_year) / abs(same_period_last_year) * 100`
- **QoQ %** = `(current_period - previous_quarter) / abs(previous_quarter) * 100`  
  A quarter is computed from the month: Q1=Jan–Mar, Q2=Apr–Jun, Q3=Jul–Sep, Q4=Oct–Dec.

---

## 🧰 Using SQL (Optional)

You can push the processed aggregates to SQLite:
```bash
python -c "import sqlite3, pandas as pd; import etl.process as p; conn=sqlite3.connect('vahan.db'); p.to_sqlite(conn); conn.close()"
```
See **`sql/schema.sql`** and **`sql/queries.sql`** for examples.

---

## 🧪 Replace with Real Data

1. Run `etl/fetch_vahan.py` to scrape or export data manually from Vahan and save CSVs under `/data` with the same schemas.
2. Restart Streamlit: it will automatically reload.

---

## 🎥 5‑Minute Video Outline

- What the dashboard shows (filters, trends, growth metrics)
- How to use it (date range, category + manufacturer filters)
- 2–3 key investor insights (see `docs/insights-template.md`)

---

## 🗺️ Roadmap
- ✅ Baseline investor UI (Streamlit + Plotly)
- ✅ YoY & QoQ for categories and manufacturers
- ⏳ Auto-scraper with Selenium (fragile due to site structure)
- ⏳ EV-specific lens (split ICE vs EV, if data available)
- ⏳ State-wise drilldowns and heatmaps
- ⏳ Alerts for inflection points (spikes/drops)

---

## ⚠️ Disclaimer

This repo is for educational/assignment purposes. Double‑check any scraped numbers against official sources before making investment decisions.