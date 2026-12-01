import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import database

class BillingTab(ctk.CTkFrame):
    def __init__(self, parent, on_sales_updated=None):
        super().__init__(parent, fg_color="transparent")
        self.on_sales_updated = on_sales_updated
        self.cart = []
        self.products_map = {}
        self.setup_ui()
        self.load_product_dropdown()

    def setup_ui(self):
        left_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1, border_color="#334155")
        left_card.pack(side="left", fill="y", padx=(10, 5), pady=10, ipadx=10, ipady=10)

        title = ctk.CTkLabel(left_card, text="🧾 Fast Checkout Desk", font=ctk.CTkFont(size=16, weight="bold"), text_color="#38bdf8")
        title.pack(anchor="w", padx=15, pady=(5, 12))

        ctk.CTkLabel(left_card, text="Customer Name", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.entry_cust_name = ctk.CTkEntry(left_card, placeholder_text="Walk-in Customer", width=260, height=36, corner_radius=8)
        self.entry_cust_name.insert(0, "Walk-in")
        self.entry_cust_name.pack(padx=15, pady=(2, 8))

        ctk.CTkLabel(left_card, text="Customer Mobile", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.entry_cust_phone = ctk.CTkEntry(left_card, placeholder_text="10-digit mobile number", width=260, height=36, corner_radius=8)
        self.entry_cust_phone.pack(padx=15, pady=(2, 12))

        ctk.CTkLabel(left_card, text="Select Item", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.combo_product = ctk.CTkComboBox(left_card, width=260, height=36, corner_radius=8, command=self.on_product_select)
        self.combo_product.pack(padx=15, pady=(2, 8))

        info_pill = ctk.CTkFrame(left_card, fg_color="#1e293b", corner_radius=8)
        info_pill.pack(fill="x", padx=15, pady=6, ipadx=5, ipady=5)

        self.lbl_stock = ctk.CTkLabel(info_pill, text="Stock: 0 Units", text_color="#38bdf8", font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_stock.pack(side="left", padx=10)

        self.lbl_price = ctk.CTkLabel(info_pill, text="Rate: ₹ 0.00", text_color="#4ade80", font=ctk.CTkFont(size=12, weight="bold"))
        self.lbl_price.pack(side="right", padx=10)

        ctk.CTkLabel(left_card, text="Quantity", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15, pady=(8, 0))
        self.entry_qty = ctk.CTkEntry(left_card, placeholder_text="1", width=260, height=36, corner_radius=8)
        self.entry_qty.insert(0, "1")
        self.entry_qty.pack(padx=15, pady=(2, 15))

        self.btn_add_cart = ctk.CTkButton(left_card, text="🛒 Add to Cart", command=self.add_to_cart, height=38, corner_radius=8, fg_color="#0284c7", hover_color="#0369a1")
        self.btn_add_cart.pack(fill="x", padx=15, pady=4)

        self.btn_remove = ctk.CTkButton(left_card, text="Remove Item", command=self.remove_from_cart, height=34, corner_radius=8, fg_color="#334155", hover_color="#475569")
        self.btn_remove.pack(fill="x", padx=15, pady=4)

        self.btn_clear = ctk.CTkButton(left_card, text="Clear Cart", command=self.clear_cart, height=30, corner_radius=8, fg_color="transparent", border_width=1, border_color="#475569", text_color="#94a3b8")
        self.btn_clear.pack(fill="x", padx=15, pady=4)

        right_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1, border_color="#334155")
        right_card.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10, ipadx=10, ipady=10)

        title_r = ctk.CTkLabel(right_card, text="🛒 Current Order Summary", font=ctk.CTkFont(size=16, weight="bold"), text_color="#f8fafc")
        title_r.pack(anchor="w", padx=15, pady=(5, 10))

        cart_table_frame = tk.Frame(right_card, bg="#0f172a")
        cart_table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        cols = ("id", "name", "qty", "rate", "total")
        self.tree = ttk.Treeview(cart_table_frame, columns=cols, show="headings", height=8)

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Item Name")
        self.tree.heading("qty", text="Qty")
        self.tree.heading("rate", text="Rate (₹)")
        self.tree.heading("total", text="Total (₹)")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("name", width=220, anchor="w")
        self.tree.column("qty", width=60, anchor="center")
        self.tree.column("rate", width=90, anchor="center")
        self.tree.column("total", width=100, anchor="center")

        scroll = ttk.Scrollbar(cart_table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        checkout_pill = ctk.CTkFrame(right_card, fg_color="#1e293b", corner_radius=10)
        checkout_pill.pack(fill="x", padx=15, pady=10, ipadx=10, ipady=8)

        self.lbl_subtotal = ctk.CTkLabel(checkout_pill, text="Subtotal: ₹ 0.00", font=ctk.CTkFont(size=13), text_color="#cbd5e1")
        self.lbl_subtotal.pack(anchor="e")

        self.lbl_tax = ctk.CTkLabel(checkout_pill, text="GST / Tax (5%): ₹ 0.00", font=ctk.CTkFont(size=13), text_color="#cbd5e1")
        self.lbl_tax.pack(anchor="e")

        self.lbl_grand = ctk.CTkLabel(checkout_pill, text="GRAND TOTAL: ₹ 0.00", font=ctk.CTkFont(size=18, weight="bold"), text_color="#38bdf8")
        self.lbl_grand.pack(anchor="e", pady=(2, 8))

        self.btn_checkout = ctk.CTkButton(
            checkout_pill,
            text="⚡ COMPLETE CHECKOUT & PRINT BILL",
            command=self.generate_bill,
            height=44,
            corner_radius=8,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#10b981",
            hover_color="#059669"
        )
        self.btn_checkout.pack(fill="x", pady=4)

    def load_product_dropdown(self):
        products = database.fetch_all_products()
        self.products_map = {p["name"]: p for p in products}
        prod_names = list(self.products_map.keys())
        self.combo_product.configure(values=prod_names)
        if prod_names:
            self.combo_product.set(prod_names[0])
            self.on_product_select(prod_names[0])

    def on_product_select(self, selected_name):
        if selected_name in self.products_map:
            p = self.products_map[selected_name]
            self.lbl_stock.configure(text=f"Stock: {p['stock_qty']} Units")
            self.lbl_price.configure(text=f"Rate: ₹ {p['price']:.2f}")

    def add_to_cart(self):
        selected_name = self.combo_product.get()
        if not selected_name or selected_name not in self.products_map:
            messagebox.showwarning("Warning", "Please select a product.")
            return

        qty_str = self.entry_qty.get().strip()
        if not qty_str.isdigit() or int(qty_str) <= 0:
            messagebox.showerror("Error", "Please enter a valid positive quantity.")
            return

        qty = int(qty_str)
        product = self.products_map[selected_name]

        already_in_cart = sum(item[2] for item in self.cart if item[0] == product["id"])
        if qty + already_in_cart > product["stock_qty"]:
            messagebox.showerror("Stock Shortage", f"Only {product['stock_qty']} Units available in stock!")
            return

        line_total = product["price"] * qty
        self.cart.append((product["id"], product["name"], qty, product["price"], line_total))
        self.refresh_cart_tree()

    def remove_from_cart(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select an item from the cart to remove.")
            return
        idx = self.tree.index(selected)
        self.cart.pop(idx)
        self.refresh_cart_tree()

    def clear_cart(self):
        self.cart.clear()
        self.refresh_cart_tree()

    def refresh_cart_tree(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        subtotal = 0.0
        for item in self.cart:
            prod_id, name, qty, rate, total = item
            subtotal += total
            self.tree.insert("", "end", values=(prod_id, name, qty, f"₹ {rate:.2f}", f"₹ {total:.2f}"))

        tax = subtotal * 0.05
        grand_total = subtotal + tax

        self.lbl_subtotal.configure(text=f"Subtotal: ₹ {subtotal:.2f}")
        self.lbl_tax.configure(text=f"GST / Tax (5%): ₹ {tax:.2f}")
        self.lbl_grand.configure(text=f"GRAND TOTAL: ₹ {grand_total:.2f}")

    def generate_bill(self):
        if not self.cart:
            messagebox.showerror("Cart Empty", "Cart is empty. Please add items before checkout.")
            return

        cust_name = self.entry_cust_name.get().strip() or "Walk-in"
        cust_phone = self.entry_cust_phone.get().strip() or "N/A"

        subtotal = sum(item[4] for item in self.cart)
        tax = subtotal * 0.05
        grand_total = subtotal + tax

        try:
            invoice_id = database.process_checkout(cust_name, cust_phone, self.cart, subtotal, tax, grand_total)
            self.show_receipt_popup(invoice_id, cust_name, cust_phone, self.cart, subtotal, tax, grand_total)
            self.clear_cart()
            self.load_product_dropdown()
            if self.on_sales_updated:
                self.on_sales_updated()
        except Exception as e:
            messagebox.showerror("Transaction Error", f"Checkout failed: {str(e)}")

    def show_receipt_popup(self, inv_id, name, phone, items, subtotal, tax, grand):
        receipt_win = ctk.CTkToplevel(self)
        receipt_win.title(f"Digital Tax Invoice #{inv_id}")
        receipt_win.geometry("450x550")
        receipt_win.attributes("-topmost", True)

        text_box = tk.Text(receipt_win, font=("Courier", 10), bg="#0f172a", fg="#38bdf8", padx=15, pady=15, relief="flat")
        text_box.pack(fill="both", expand=True, padx=10, pady=10)

        lines = [
            "==========================================",
            "        ⚡ SMARTSTORE SUPERMARKET         ",
            "   Main Market Road, City Center - 400001 ",
            "==========================================",
            f"Invoice No : INV-{inv_id:<10}",
            f"Customer   : {name:<20}",
            f"Mobile     : {phone:<20}",
            "------------------------------------------",
            f"{'Item Name':<18} {'Qty':<4} {'Rate':<7} {'Total':<7}",
            "------------------------------------------"
        ]

        for it in items:
            p_name = (it[1][:16] + "..") if len(it[1]) > 17 else it[1]
            lines.append(f"{p_name:<18} {it[2]:<4} {it[3]:<7.2f} {it[4]:<7.2f}")

        lines.extend([
            "------------------------------------------",
            f"Subtotal                       Rs. {subtotal:>7.2f}",
            f"GST / Tax (5%)                 Rs. {tax:>7.2f}",
            "------------------------------------------",
            f"GRAND TOTAL                    Rs. {grand:>7.2f}",
            "==========================================",
            "         THANK YOU FOR SHOPPING!          ",
            "=========================================="
        ])

        text_box.insert("1.0", "\n".join(lines))
        text_box.config(state="disabled")