import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import database

class InventoryTab(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.selected_product_id = None
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        # Left Panel - Card Form
        left_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1, border_color="#334155")
        left_card.pack(side="left", fill="y", padx=(10, 5), pady=10, ipadx=10, ipady=10)

        title = ctk.CTkLabel(left_card, text="📦 Add / Edit Inventory", font=ctk.CTkFont(size=16, weight="bold"), text_color="#38bdf8")
        title.pack(anchor="w", padx=15, pady=(5, 15))

        # Form Inputs
        ctk.CTkLabel(left_card, text="Product Name", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.entry_name = ctk.CTkEntry(left_card, placeholder_text="e.g. Amul Butter 500g", width=260, height=36, corner_radius=8)
        self.entry_name.pack(padx=15, pady=(2, 10))

        ctk.CTkLabel(left_card, text="Category", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.combo_category = ctk.CTkComboBox(
            left_card,
            values=["Dairy", "Staples", "Snacks", "Beverages", "Personal Care", "Others"],
            width=260, height=36, corner_radius=8
        )
        self.combo_category.set("Dairy")
        self.combo_category.pack(padx=15, pady=(2, 10))

        ctk.CTkLabel(left_card, text="Selling Price (₹)", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.entry_price = ctk.CTkEntry(left_card, placeholder_text="0.00", width=260, height=36, corner_radius=8)
        self.entry_price.pack(padx=15, pady=(2, 10))

        ctk.CTkLabel(left_card, text="Initial Stock Units", text_color="#94a3b8", font=ctk.CTkFont(size=12)).pack(anchor="w", padx=15)
        self.entry_qty = ctk.CTkEntry(left_card, placeholder_text="Quantity", width=260, height=36, corner_radius=8)
        self.entry_qty.pack(padx=15, pady=(2, 15))

        # Action Buttons
        self.btn_add = ctk.CTkButton(left_card, text="＋ Add Product", command=self.add_product, height=36, corner_radius=8, fg_color="#0284c7", hover_color="#0369a1")
        self.btn_add.pack(fill="x", padx=15, pady=4)

        self.btn_update = ctk.CTkButton(left_card, text="✎ Update Selected", command=self.update_product, height=36, corner_radius=8, fg_color="#334155", hover_color="#475569")
        self.btn_update.pack(fill="x", padx=15, pady=4)

        self.btn_delete = ctk.CTkButton(left_card, text="🗑 Delete SKU", command=self.delete_product, height=36, corner_radius=8, fg_color="#991b1b", hover_color="#b91c1c")
        self.btn_delete.pack(fill="x", padx=15, pady=4)

        self.btn_clear = ctk.CTkButton(left_card, text="Clear Form", command=self.clear_fields, height=32, corner_radius=8, fg_color="transparent", border_width=1, border_color="#475569", text_color="#cbd5e1")
        self.btn_clear.pack(fill="x", padx=15, pady=6)

        # Right Panel - Live Table Card
        right_card = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a", border_width=1, border_color="#334155")
        right_card.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10, ipadx=10, ipady=10)

        # Search Bar
        search_box = ctk.CTkFrame(right_card, fg_color="transparent")
        search_box.pack(fill="x", padx=15, pady=(5, 10))

        self.entry_search = ctk.CTkEntry(search_box, placeholder_text="🔍 Search product by name...", width=240, height=36, corner_radius=8)
        self.entry_search.pack(side="left", padx=(0, 10))
        self.entry_search.bind("<KeyRelease>", lambda e: self.load_products())

        self.filter_category = ctk.CTkComboBox(
            search_box,
            values=["All", "Dairy", "Staples", "Snacks", "Beverages", "Personal Care", "Others"],
            width=160, height=36, corner_radius=8,
            command=lambda e: self.load_products()
        )
        self.filter_category.set("All")
        self.filter_category.pack(side="left")

        # Data Table
        table_frame = tk.Frame(right_card, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        cols = ("id", "name", "category", "price", "stock_qty", "status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Product Name")
        self.tree.heading("category", text="Category")
        self.tree.heading("price", text="Price (₹)")
        self.tree.heading("stock_qty", text="Stock")
        self.tree.heading("status", text="Status")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=220, anchor="w")
        self.tree.column("category", width=110, anchor="center")
        self.tree.column("price", width=90, anchor="center")
        self.tree.column("stock_qty", width=80, anchor="center")
        self.tree.column("status", width=110, anchor="center")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        self.tree.tag_configure("low_stock", background="#450a0a", foreground="#fca5a5")
        self.tree.tag_configure("normal", background="#1e293b", foreground="#f8fafc")
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)

    def load_products(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        search_text = self.entry_search.get().strip()
        selected_cat = self.filter_category.get()
        products = database.fetch_all_products(search=search_text, category=selected_cat)

        for p in products:
            is_low = p["stock_qty"] <= p["min_threshold"]
            tag = "low_stock" if is_low else "normal"
            status_text = "⚠️ LOW STOCK" if is_low else "● In Stock"
            self.tree.insert(
                "",
                "end",
                values=(p["id"], p["name"], p["category"], f"₹ {p['price']:.2f}", f"{p['stock_qty']} Units", status_text),
                tags=(tag,)
            )

    def on_item_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        if values:
            self.selected_product_id = values[0]
            self.entry_name.delete(0, tk.END)
            self.entry_name.insert(0, values[1])
            self.combo_category.set(values[2])
            self.entry_price.delete(0, tk.END)
            self.entry_price.insert(0, values[3].replace("₹ ", ""))
            self.entry_qty.delete(0, tk.END)
            self.entry_qty.insert(0, values[4].replace(" Units", ""))

    def add_product(self):
        name = self.entry_name.get().strip()
        category = self.combo_category.get()
        price = self.entry_price.get().strip()
        qty = self.entry_qty.get().strip()

        if not name or not price or not qty:
            messagebox.showerror("Validation Error", "All fields are required!")
            return

        try:
            database.add_product(name, category, float(price), int(qty))
            messagebox.showinfo("Success", "Product added successfully!")
            self.clear_fields()
            self.load_products()
        except ValueError:
            messagebox.showerror("Error", "Price must be decimal and Quantity must be an integer.")

    def update_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Warning", "Select a product from the table first!")
            return

        name = self.entry_name.get().strip()
        category = self.combo_category.get()
        price = self.entry_price.get().strip()
        qty = self.entry_qty.get().strip()

        if not name or not price or not qty:
            messagebox.showerror("Error", "All fields are required!")
            return

        try:
            database.update_product(self.selected_product_id, name, category, float(price), int(qty))
            messagebox.showinfo("Success", "Product updated successfully!")
            self.clear_fields()
            self.load_products()
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric values entered!")

    def delete_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Warning", "Select a product from the table first!")
            return

        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this SKU?")
        if confirm:
            database.delete_product(self.selected_product_id)
            messagebox.showinfo("Success", "Product removed from catalog!")
            self.clear_fields()
            self.load_products()

    def clear_fields(self):
        self.selected_product_id = None
        self.entry_name.delete(0, tk.END)
        self.entry_price.delete(0, tk.END)
        self.entry_qty.delete(0, tk.END)
        self.combo_category.set("Dairy")