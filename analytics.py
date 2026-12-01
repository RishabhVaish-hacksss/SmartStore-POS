import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import database


class AnalyticsTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.canvas = None
        self.setup_ui()
        self.refresh_dashboard()

    def setup_ui(self):
        # KPI Cards Header Container
        self.kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_frame.pack(fill="x", padx=10, pady=(10, 5))

        self.card_today = self.create_kpi_card(self.kpi_frame, "TODAY'S SALES", "₹ 0.00", "#38bdf8")
        self.card_today.pack(side="left", fill="x", expand=True, padx=5)

        self.card_month = self.create_kpi_card(self.kpi_frame, "TOTAL REVENUE", "₹ 0.00", "#4ade80")
        self.card_month.pack(side="left", fill="x", expand=True, padx=5)

        self.card_orders = self.create_kpi_card(self.kpi_frame, "ORDERS BILLED", "0", "#facc15")
        self.card_orders.pack(side="left", fill="x", expand=True, padx=5)

        self.card_low = self.create_kpi_card(self.kpi_frame, "LOW STOCK ALERTS", "0 Items", "#f87171")
        self.card_low.pack(side="left", fill="x", expand=True, padx=5)

        # Charts Main Card
        self.charts_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1,
                                        border_color="#334155")
        self.charts_card.pack(fill="both", expand=True, padx=15, pady=10)

        # Top Control Bar
        top_bar = ctk.CTkFrame(self.charts_card, fg_color="transparent")
        top_bar.pack(fill="x", padx=15, pady=(10, 5))

        lbl_title = ctk.CTkLabel(top_bar, text="📊 Visual Business Intelligence",
                                 font=ctk.CTkFont(size=15, weight="bold"), text_color="#f8fafc")
        lbl_title.pack(side="left")

        btn_refresh = ctk.CTkButton(
            top_bar,
            text="🔄 Refresh Live Charts",
            command=self.refresh_dashboard,
            height=32,
            corner_radius=8,
            fg_color="#0284c7",
            hover_color="#0369a1"
        )
        btn_refresh.pack(side="right")

        self.charts_container = ctk.CTkFrame(self.charts_card, fg_color="transparent")
        self.charts_container.pack(fill="both", expand=True, padx=10, pady=10)

    def create_kpi_card(self, parent, title, initial_val, color):
        card = ctk.CTkFrame(parent, corner_radius=10, fg_color="#0f172a", border_width=1, border_color="#334155")

        lbl_t = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=11, weight="bold"), text_color="#94a3b8")
        lbl_t.pack(anchor="center", pady=(10, 2))

        lbl_v = ctk.CTkLabel(card, text=initial_val, font=ctk.CTkFont(size=18, weight="bold"), text_color=color)
        lbl_v.pack(anchor="center", pady=(0, 10))

        card.lbl_val = lbl_v
        return card

    def refresh_dashboard(self):
        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COALESCE(SUM(grand_total), 0) FROM sales WHERE date(sale_date) = date('now', 'localtime')")
        today_rev = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(grand_total), 0), COUNT(invoice_id) FROM sales")
        total_rev, total_orders = cursor.fetchone()

        cursor.execute("SELECT COUNT(id) FROM products WHERE stock_qty <= min_threshold")
        low_stock_count = cursor.fetchone()[0]

        cursor.execute("""
                       SELECT date (sale_date), SUM (grand_total)
                       FROM sales
                       GROUP BY date (sale_date)
                       ORDER BY date (sale_date) DESC
                           LIMIT 7
                       """)
        sales_trend = cursor.fetchall()[::-1]

        cursor.execute("""
                       SELECT product_name, SUM(quantity)
                       FROM sale_items
                       GROUP BY product_name
                       ORDER BY SUM(quantity) DESC LIMIT 5
                       """)
        top_products = cursor.fetchall()

        cursor.execute("""
                       SELECT p.category, SUM(si.total)
                       FROM sale_items si
                                JOIN products p ON si.product_name = p.name
                       GROUP BY p.category
                       """)
        category_share = cursor.fetchall()
        conn.close()

        self.card_today.lbl_val.configure(text=f"₹ {today_rev:.2f}")
        self.card_month.lbl_val.configure(text=f"₹ {total_rev:.2f}")
        self.card_orders.lbl_val.configure(text=f"{total_orders} Bills")
        self.card_low.lbl_val.configure(text=f"{low_stock_count} SKUs")

        self.draw_charts(sales_trend, top_products, category_share)

    def draw_charts(self, trend, top_items, cat_share):
        if self.canvas:
            self.canvas.get_tk_widget().destroy()

        plt.style.use('dark_background')
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12, 3.8), dpi=95)
        fig.patch.set_facecolor('#0f172a')
        plt.subplots_adjust(wspace=0.35, bottom=0.22, top=0.85)

        # 1. 7-Day Trend Chart
        ax1.set_facecolor('#1e293b')
        if trend:
            dates = [t[0][-5:] for t in trend]
            revs = [t[1] for t in trend]
            ax1.plot(dates, revs, marker='o', color='#38bdf8', linewidth=2.5, markersize=5)
            ax1.fill_between(dates, revs, color='#38bdf8', alpha=0.15)
            ax1.set_title("7-Day Sales Trend (₹)", fontsize=9, fontweight='bold', color='#f8fafc')
            ax1.grid(True, linestyle='--', alpha=0.2, color='#94a3b8')
        else:
            ax1.text(0.5, 0.5, "No Recent Transactions", ha='center', va='center', color='#64748b', fontsize=9)
            ax1.set_title("7-Day Trend", fontsize=9, fontweight='bold', color='#f8fafc')

        # 2. Top SKUs Bar Chart
        ax2.set_facecolor('#1e293b')
        if top_items:
            names = [it[0][:10] for it in top_items]
            qtys = [it[1] for it in top_items]
            ax2.bar(names, qtys, color='#0284c7', width=0.5, edgecolor='#38bdf8')
            ax2.set_title("Top 5 Fast-Moving SKUs", fontsize=9, fontweight='bold', color='#f8fafc')
            ax2.tick_params(axis='x', rotation=25, labelsize=8)
        else:
            ax2.text(0.5, 0.5, "No Items Sold Yet", ha='center', va='center', color='#64748b', fontsize=9)
            ax2.set_title("Top 5 SKUs", fontsize=9, fontweight='bold', color='#f8fafc')

        # 3. Category Donut / Pie Chart
        ax3.set_facecolor('#1e293b')
        if cat_share:
            cats = [c[0] for c in cat_share]
            totals = [c[1] for c in cat_share]
            ax3.pie(
                totals,
                labels=cats,
                autopct='%1.0f%%',
                startangle=140,
                colors=['#0284c7', '#38bdf8', '#818cf8', '#34d399', '#f472b6'],
                textprops={'fontsize': 8, 'color': '#f8fafc'}
            )
            ax3.set_title("Category Revenue Share", fontsize=9, fontweight='bold', color='#f8fafc')
        else:
            ax3.text(0.5, 0.5, "No Category Data", ha='center', va='center', color='#64748b', fontsize=9)
            ax3.set_title("Category Share", fontsize=9, fontweight='bold', color='#f8fafc')

        self.canvas = FigureCanvasTkAgg(fig, master=self.charts_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)