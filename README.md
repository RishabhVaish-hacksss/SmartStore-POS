# ⚡ SmartStore POS & Grocery Intelligence Suite

A desktop Point-of-Sale (POS), inventory management, and retail analytics application built with **Python**, **CustomTkinter**, **Matplotlib**, and **SQLite3**.

---

## ✨ Features

- **📦 Inventory Control (`inventory.py`)**
  - Add, update, and delete products with category, selling price (`₹`), and stock quantity.
  - Real-time search by product name and filtering across categories (`Dairy`, `Staples`, `Snacks`, `Beverages`, `Personal Care`, `Others`).
  - Automatic low-stock alerts (`⚠️ LOW STOCK`) when `stock_qty <= min_threshold`.

- **🧾 POS Billing Counter (`billing.py`)**
  - Fast checkout desk with customer name/mobile capture and live stock & unit rate preview.
  - Interactive cart management (add, remove, clear) with stock shortage validation.
  - Automatic **5% GST/tax** calculation and digital tax invoice popup upon checkout.
  - Transactional checkout that updates inventory stock and refreshes all tabs automatically.

- **📊 Store Analytics (`analytics.py`)**
  - Live KPI cards: **Today's Sales**, **Total Revenue**, **Orders Billed**, and **Low Stock Alerts**.
  - Embedded dark-themed **Matplotlib** charts:
    1. **7-Day Sales Trend (`₹`)**
    2. **Top 5 Fast-Moving SKUs**
    3. **Category Revenue Share**

- **📑 Transaction Ledger (`sales_history.py`)**
  - Searchable invoice audit history by Invoice ID (`INV-...`), customer name, or phone number.
  - Double-click any invoice row to inspect the itemized receipt breakdown.

- **🗄️ Offline SQLite Database (`database.py`)**
  - Zero-setup local persistence using `grocery_store.db`.
  - Automatically creates `products`, `sales`, and `sale_items` tables and seeds 10 sample grocery products on first launch.

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **GUI:** CustomTkinter (`customtkinter`), Tkinter / `ttk`
- **Charts:** Matplotlib (`matplotlib`)
- **Database:** SQLite3 (`sqlite3`, standard library)

---

## 📁 Project Structure

```text
SmartStore-POS/
├── main.py             # Application entry point and tabbed UI
├── database.py         # SQLite3 schema, CRUD queries, and checkout transaction logic
├── inventory.py        # Inventory Control tab
├── billing.py          # POS Billing Counter and receipt popup
├── analytics.py        # KPI cards and Matplotlib visual analytics
├── sales_history.py    # Transaction Audit Ledger and invoice breakdown modal
├── dossier.html        # Software Engineering Specification & Project Dossier
├── requirements.txt    # Python dependencies
└── .gitignore          # Git ignore rules
```

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/RishabhVaish-hacksss/SmartStore-POS.git
cd SmartStore-POS
```

### 2. Create a virtual environment & install dependencies

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install customtkinter matplotlib
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install customtkinter matplotlib
```

### 3. Run the application
```bash
python main.py
```

On first run, `database.py` automatically creates `grocery_store.db` and populates sample inventory items.
