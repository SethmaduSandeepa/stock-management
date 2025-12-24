import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from datetime import datetime

class SalesManagement:
    def __init__(self, parent, db, user):
        self.window = ttk.Toplevel(parent)
        self.window.title("Sales Management")
        self.window.geometry("1200x700")
        self.db = db
        self.user = user
        
        self.center_window()
        self.setup_ui()
        self.load_sales()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        # Header
        header_frame = ttk.Frame(self.window, bootstyle="success")
        header_frame.pack(fill=X)
        
        ttk.Label(
            header_frame,
            text="💰 Sales Management",
            font=("Helvetica", 18, "bold"),
            bootstyle="inverse-success"
        ).pack(side=LEFT, padx=20, pady=15)
        
        # Main content
        content_frame = ttk.Frame(self.window)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Buttons frame
        top_frame = ttk.Frame(content_frame)
        top_frame.pack(fill=X, pady=(0, 15))
        
        ttk.Button(top_frame, text="➕ New Sale", command=self.new_sale, bootstyle="success", width=15).pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="🔄 Refresh", command=self.load_sales, bootstyle="secondary", width=15).pack(side=LEFT, padx=5)
        
        # Total revenue display
        self.revenue_label = ttk.Label(top_frame, text="", font=("Helvetica", 12, "bold"), bootstyle="success")
        self.revenue_label.pack(side=RIGHT, padx=10)
        
        # Sales table
        table_frame = ttk.Frame(content_frame)
        table_frame.pack(fill=BOTH, expand=YES)
        
        columns = ("ID", "Product", "Quantity", "Unit Price", "Total", "Customer", "User", "Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Product", text="Product Name")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Unit Price", text="Unit Price (LKR)")
        self.tree.heading("Total", text="Total (LKR)")
        self.tree.heading("Customer", text="Customer Name")
        self.tree.heading("User", text="Sold By")
        self.tree.heading("Date", text="Date & Time")
        
        self.tree.column("ID", width=50)
        self.tree.column("Product", width=200)
        self.tree.column("Quantity", width=80)
        self.tree.column("Unit Price", width=120)
        self.tree.column("Total", width=120)
        self.tree.column("Customer", width=150)
        self.tree.column("User", width=100)
        self.tree.column("Date", width=180)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Status bar
        self.status_label = ttk.Label(content_frame, text="", font=("Helvetica", 9))
        self.status_label.pack(fill=X, pady=(10, 0))
    
    def load_sales(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load sales
        sales = self.db.get_all_sales(limit=200)
        
        for sale in sales:
            self.tree.insert("", END, values=(
                sale[0],  # ID
                sale[1],  # Product name
                sale[2],  # Quantity
                f"{sale[3]:,.2f}",  # Unit price
                f"{sale[4]:,.2f}",  # Total
                sale[5] or "Walk-in",  # Customer
                sale[6],  # User
                sale[7].strftime("%Y-%m-%d %H:%M:%S") if sale[7] else ""
            ))
        
        # Update revenue
        total_revenue = self.db.get_total_sales_revenue()
        self.revenue_label.config(text=f"Total Revenue: LKR {total_revenue:,.2f}")
        self.status_label.config(text=f"Total sales recorded: {len(sales)}")
    
    def new_sale(self):
        """Open new sale dialog"""
        NewSaleDialog(self.window, self.db, self.user, self.load_sales)


class NewSaleDialog:
    def __init__(self, parent, db, user, callback):
        self.window = ttk.Toplevel(parent)
        self.window.title("New Sale")
        self.window.geometry("500x500")
        self.db = db
        self.user = user
        self.callback = callback
        
        self.center_window()
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(main_frame, text="Record New Sale", font=("Helvetica", 16, "bold")).pack(pady=(0, 20))
        
        # Barcode scan section
        scan_frame = ttk.Labelframe(main_frame, text="Scan Barcode or Select Product", padding=10)
        scan_frame.pack(fill=X, pady=(0, 15))
        
        barcode_input_frame = ttk.Frame(scan_frame)
        barcode_input_frame.pack(fill=X)
        
        ttk.Label(barcode_input_frame, text="Barcode:", font=("Helvetica", 10)).pack(side=LEFT, padx=(0, 10))
        self.barcode_entry = ttk.Entry(barcode_input_frame, font=("Helvetica", 11), width=25)
        self.barcode_entry.pack(side=LEFT, fill=X, expand=YES, ipady=5)
        self.barcode_entry.bind('<Return>', self.lookup_barcode)
        
        ttk.Button(barcode_input_frame, text="🔍 Lookup", command=self.lookup_barcode, 
                  bootstyle="info-outline", width=10).pack(side=LEFT, padx=(5, 0))
        
        ttk.Label(scan_frame, text="💡 Scan barcode or press Enter", 
                 font=("Helvetica", 8), bootstyle="secondary").pack(pady=(5, 0))
        
        # OR separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill=X, pady=15)
        
        or_label = ttk.Label(main_frame, text="OR", font=("Helvetica", 10, "bold"), bootstyle="secondary")
        or_label.pack()
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=X, pady=15)
        
        # Product selection
        ttk.Label(main_frame, text="Select Product *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.product_var = ttk.StringVar()
        self.product_combo = ttk.Combobox(main_frame, textvariable=self.product_var, state="readonly")
        
        # Load products
        products = self.db.get_all_products()
        self.product_dict = {}
        product_names = []
        for product in products:
            if product[7] > 0:  # Only available products
                product_names.append(product[3])
                self.product_dict[product[3]] = product
        
        self.product_combo['values'] = product_names
        self.product_combo.pack(fill=X, pady=(0, 10))
        self.product_combo.bind("<<ComboboxSelected>>", self.on_product_selected)
        
        # Display selected product info
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=X, pady=10)
        
        ttk.Label(info_frame, text="Price: LKR ", font=("Helvetica", 10)).pack(side=LEFT)
        self.price_label = ttk.Label(info_frame, text="0.00", font=("Helvetica", 10, "bold"))
        self.price_label.pack(side=LEFT)
        
        ttk.Label(info_frame, text=" | Available: ", font=("Helvetica", 10)).pack(side=LEFT)
        self.qty_label = ttk.Label(info_frame, text="0", font=("Helvetica", 10, "bold"))
        self.qty_label.pack(side=LEFT)
        
        # Quantity
        ttk.Label(main_frame, text="Quantity *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.quantity_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.quantity_entry.pack(fill=X, pady=(0, 10))
        self.quantity_entry.insert(0, "1")
        
        # Customer name
        ttk.Label(main_frame, text="Customer Name (Optional)", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.customer_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.customer_entry.pack(fill=X, pady=(0, 10))
        
        # Total calculation
        calc_frame = ttk.Frame(main_frame)
        calc_frame.pack(fill=X, pady=10)
        
        ttk.Label(calc_frame, text="Total: LKR ", font=("Helvetica", 11, "bold")).pack(side=LEFT)
        self.total_label = ttk.Label(calc_frame, text="0.00", font=("Helvetica", 11, "bold"), bootstyle="success")
        self.total_label.pack(side=LEFT)
        
        self.quantity_entry.bind("<KeyRelease>", self.calculate_total)
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X, pady=(20, 0))
        
        ttk.Button(btn_frame, text="Save Sale", command=self.save_sale, bootstyle="success", width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.window.destroy, bootstyle="secondary", width=15).pack(side=LEFT, padx=5)
        
        # Focus on barcode entry
        self.barcode_entry.focus()
    
    def lookup_barcode(self, event=None):
        """Lookup product by barcode"""
        barcode_value = self.barcode_entry.get().strip()
        
        if not barcode_value:
            messagebox.showwarning("Warning", "Please scan or enter a barcode", parent=self.window)
            return
        
        # Search by barcode
        product = self.db.get_product_by_barcode(barcode_value)
        if not product:
            # Try searching by product code as fallback
            product = self.db.get_product_by_code(barcode_value)
        
        if product:
            # Check if product has stock
            if product[7] <= 0:
                messagebox.showwarning("Out of Stock", f"Product {product[3]} is out of stock", parent=self.window)
                self.barcode_entry.delete(0, END)
                self.barcode_entry.focus()
                return
            
            # Update the product dict with this product
            self.product_dict[product[3]] = product
            self.product_var.set(product[3])
            self.on_product_selected(None)
            self.barcode_entry.delete(0, END)
            self.quantity_entry.focus()
        else:
            messagebox.showwarning("Not Found", f"Product not found: {barcode_value}", parent=self.window)
            self.barcode_entry.delete(0, END)
            self.barcode_entry.focus()
    
    def on_product_selected(self, event):
        """Update product info when selected"""
        product_name = self.product_var.get()
        if product_name in self.product_dict:
            product = self.product_dict[product_name]
            self.price_label.config(text=f"{product[6]:,.2f}")
            self.qty_label.config(text=str(product[7]))
            self.calculate_total()
    
    def calculate_total(self, event=None):
        """Calculate total price"""
        try:
            product_name = self.product_var.get()
            if not product_name or product_name not in self.product_dict:
                self.total_label.config(text="0.00")
                return
            
            product = self.product_dict[product_name]
            quantity = int(self.quantity_entry.get() or 0)
            total = product[6] * quantity
            
            self.total_label.config(text=f"{total:,.2f}")
        except ValueError:
            self.total_label.config(text="0.00")
    
    def save_sale(self):
        """Save the sale"""
        product_name = self.product_var.get()
        quantity_str = self.quantity_entry.get().strip()
        customer = self.customer_entry.get().strip() or None
        
        if not product_name or not quantity_str:
            messagebox.showerror("Error", "Please select product and enter quantity", parent=self.window)
            return
        
        try:
            quantity = int(quantity_str)
            if quantity <= 0:
                raise ValueError("Quantity must be greater than 0")
            
            if product_name not in self.product_dict:
                messagebox.showerror("Error", "Invalid product", parent=self.window)
                return
            
            product = self.product_dict[product_name]
            
            if quantity > product[7]:
                messagebox.showerror("Error", f"Insufficient stock. Available: {product[7]}", parent=self.window)
                return
            
            # Record sale
            self.db.record_sale(product[0], quantity, customer, self.user['id'])
            messagebox.showinfo("Success", "Sale recorded successfully", parent=self.window)
            
            self.callback()
            self.window.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}", parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save sale: {str(e)}", parent=self.window)