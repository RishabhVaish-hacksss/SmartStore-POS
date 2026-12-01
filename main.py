import customtkinter as ctk
from inventory import InventoryTab
from billing import BillingTab
from analytics import AnalyticsTab
from sales_history import SalesHistoryTab
import database

# Modern Theme Configuration (System Dark/Light support)
ctk.set_appearance_mode("Dark"  )
ctk.set_default_color_theme("blue")

class ModernGroceryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SmartStore POS & Grocery Intelligence Suite")
        self.geometry("1280x760")
        self.minsize(1100, 680)

        # Database Check
        database.init_db()

        self.setup_header()
        self.setup_tabs()
        self.setup_statusbar()

    def setup_header(self):
        # Top Modern Header Banner
        header = ctk.CTkFrame(self, height=65, corner_radius=0, fg_color="#0b1329")
        header.pack(fill="x", side="top")

        # Left Branding
        brand_frame = ctk.CTkFrame(header, fg_color="transparent")
        brand_frame.pack(side="left", padx=20, pady=12)

        lbl_logo = ctk.CTkLabel(
            brand_frame,
            text="⚡ SMARTSTORE",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#38bdf8"
        )
        lbl_logo.pack(side="left")

        lbl_sub = ctk.CTkLabel(
            brand_frame,
            text=" | Enterprise Retail POS",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8"
        )
        lbl_sub.pack(side="left", padx=5)

        # Right Live Status Badge
        badge = ctk.CTkLabel(
            header,
            text="● SYSTEM LIVE (OFFLINE MODE)",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#4ade80",
            fg_color="#064e3b",
            corner_radius=8,
            padx=12,
            pady=4
        )
        badge.pack(side="right", padx=20, pady=15)

    def setup_tabs(self):
        # Modern Tabbed Navigation
        self.tabview = ctk.CTkTabview(
            self,
            corner_radius=12,
            fg_color="#1e293b",
            segmented_button_fg_color="#0f172a",
            segmented_button_selected_color="#0284c7",
            segmented_button_selected_hover_color="#0369a1",
            text_color="#f8fafc"
        )
        self.tabview.pack(fill="both", expand=True, padx=16, pady=10)

        # Tabs Creation
        tab_inv = self.tabview.add(" 📦 Inventory Control ")
        tab_pos = self.tabview.add(" 🧾 POS Billing Counter ")
        tab_anl = self.tabview.add(" 📊 Store Analytics ")
        tab_his = self.tabview.add(" 📑 Transaction Ledger ")

        # Embed Tab Classes
        self.tab_inventory = InventoryTab(tab_inv)
        self.tab_inventory.pack(fill="both", expand=True)

        self.tab_analytics = AnalyticsTab(tab_anl)
        self.tab_analytics.pack(fill="both", expand=True)

        self.tab_history = SalesHistoryTab(tab_his)
        self.tab_history.pack(fill="both", expand=True)

        self.tab_billing = BillingTab(tab_pos, on_sales_updated=self.sync_all_tabs)
        self.tab_billing.pack(fill="both", expand=True)

        # Tab Switch Auto-Sync Event
        self.tabview.configure(command=self.on_tab_change)

    def setup_statusbar(self):
        status_bar = ctk.CTkFrame(self, height=28, corner_radius=0, fg_color="#0b1329")
        status_bar.pack(fill="x", side="bottom")

        lbl_db = ctk.CTkLabel(
            status_bar,
            text="● SQLite3 Engine: Connected (grocery_store.db)",
            font=ctk.CTkFont(size=11),
            text_color="#94a3b8"
        )
        lbl_db.pack(side="left", padx=15, pady=3)

        lbl_ver = ctk.CTkLabel(
            status_bar,
            text="Modern UI Edition v2.0",
            font=ctk.CTkFont(size=11),
            text_color="#64748b"
        )
        lbl_ver.pack(side="right", padx=15, pady=3)

    def sync_all_tabs(self):
        self.tab_inventory.load_products()
        self.tab_history.load_sales_history()
        self.tab_analytics.refresh_dashboard()

    def on_tab_change(self):
        current_tab = self.tabview.get()
        if "Inventory" in current_tab:
            self.tab_inventory.load_products()
        elif "POS Billing" in current_tab:
            self.tab_billing.load_product_dropdown()
        elif "Analytics" in current_tab:
            self.tab_analytics.refresh_dashboard()
        elif "Transaction" in current_tab:
            self.tab_history.load_sales_history()

if __name__ == "__main__":
    app = ModernGroceryApp()
    app.mainloop()