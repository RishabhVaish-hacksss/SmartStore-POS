import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import database

class SalesHistoryTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.setup_ui()
        self.load_sales_history()

    def setup_ui(self):
        main_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1, border_color="#334155")
        main_card.pack(fill="both", expand=True, padx=15, pady=10, ipadx=10, ipady=10)

        # Top Filter Bar
        top_bar = ctk.CTkFrame(main_card, fg_color="transparent")
        top_bar.pack(fill="x", padx=15, pady=(5, 10))

        lbl_title = ctk.CTkLabel(top_bar, text="📑 Transaction Audit Ledger", font=ctk.CTkFont(size=16, weight="bold"), text_color="#38bdf8")
        lbl_title.pack(side="left", padx=(0, 20))

        self.entry_search = ctk.CTkEntry(top_bar, placeholder_text="🔍 Search Invoice ID / Customer / Phone...", width=320, height=36, corner_radius=8)
        self.entry_search.pack(side="left", padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", lambda e: self.load_sales_history())

        btn_refresh = ctk.CTkButton(top_bar, text="Refresh Ledger", command=self.load_sales_history, height=36, corner_radius=8, fg_color="#334155", hover_color="#475569")
        btn_refresh.pack(side="right")

        # Table Container
        table_frame = tk.Frame(main_card, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        cols = ("invoice_id", "customer_name", "customer_phone", "subtotal", "tax", "grand_total", "sale_date")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("invoice_id", text="Invoice ID")
        self.tree.heading("customer_name", text="Customer Name")
        self.tree.heading("customer_phone", text="Phone Number")
        self.tree.heading("subtotal", text="Subtotal (₹)")
        self.tree.heading("tax", text="GST Tax (₹)")
        self.tree.heading("grand_total", text="Grand Total (₹)")
        self.tree.heading("sale_date", text="Date & Timestamp")

        self.tree.column("invoice_id", width=70, anchor="center")
        self.tree.column("customer_name", width=150, anchor="w")
        self.tree.column("customer_phone", width=120, anchor="center")
        self.tree.column("subtotal", width=90, anchor="center")
        self.tree.column("tax", width=80, anchor="center")
        self.tree.column("grand_total", width=110, anchor="center")
        self.tree.column("sale_date", width=160, anchor="center")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure("row_style", background="#1e293b", foreground="#f8fafc")
        self.tree.bind("<Double-1>", self.view_invoice_details)

        info_lbl = ctk.CTkLabel(main_card, text="💡 Tip: Double-click any invoice row to view itemized product receipt breakdown.", text_color="#64748b", font=ctk.CTkFont(size=12))
        info_lbl.pack(pady=(6, 0))

    def load_sales_history(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        search_query = self.entry_search.get().strip()
        conn = database.get_connection()
        cursor = conn.cursor()

        if search_query:
            clean_q = search_query.replace("INV-", "")
            param = f"%{clean_q}%"
            cursor.execute("""
                SELECT * FROM sales 
                WHERE invoice_id LIKE ? OR customer_phone LIKE ? OR customer_name LIKE ?
                ORDER BY invoice_id DESC
            """, (param, param, param))
        else:
            cursor.execute("SELECT * FROM sales ORDER BY invoice_id DESC")

        rows = cursor.fetchall()
        conn.close()

        for r in rows:
            self.tree.insert("", "end", values=(
                f"INV-{r['invoice_id']}",
                r['customer_name'],
                r['customer_phone'],
                f"₹ {r['subtotal']:.2f}",
                f"₹ {r['tax']:.2f}",
                f"₹ {r['grand_total']:.2f}",
                r['sale_date']
            ), tags=("row_style",))

    def view_invoice_details(self, event):
        selected = self.tree.focus()
        if not selected:
            return

        values = self.tree.item(selected, "values")
        inv_str = values[0]
        inv_id = int(inv_str.replace("INV-", ""))

        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sale_items WHERE invoice_id = ?", (inv_id,))
        items = cursor.fetchall()
        conn.close()

        modal = ctk.CTkToplevel(self)
        modal.title(f"Receipt Breakdown - {inv_str}")
        modal.geometry("500x360")
        modal.attributes("-topmost", True)

        header = ctk.CTkLabel(modal, text=f"🧾 Billed SKUs for {inv_str}", font=ctk.CTkFont(size=14, weight="bold"), text_color="#38bdf8")
        header.pack(pady=10)

        t_frame = tk.Frame(modal, bg="#0f172a")
        t_frame.pack(fill="both", expand=True, padx=15, pady=5)

        cols = ("name", "qty", "price", "total")
        tree_modal = ttk.Treeview(t_frame, columns=cols, show="headings", height=8)
        tree_modal.heading("name", text="Product Name")
        tree_modal.heading("qty", text="Quantity")
        tree_modal.heading("price", text="Unit Rate")
        tree_modal.heading("total", text="Total Price")

        tree_modal.column("name", width=190, anchor="w")
        tree_modal.column("qty", width=60, anchor="center")
        tree_modal.column("price", width=90, anchor="center")
        tree_modal.column("total", width=90, anchor="center")

        for it in items:
            tree_modal.insert("", "end", values=(it["product_name"], it["quantity"], f"₹ {it['price']:.2f}", f"₹ {it['total']:.2f}"))

        tree_modal.pack(fill="both", expand=True)