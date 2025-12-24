import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from datetime import datetime

class StockManagement:
    def __init__(self, parent, db, user):
        self.window = ttk.Toplevel(parent)
        self.window.title("Stock Management")
        self.window.geometry("1200x700")
        self.db = db
        self.user = user
        
        self.center_window()
        self.setup_ui()
        self.load_stock_movements()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window. winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        # Header
        header_frame = ttk.Frame(self.window, bootstyle="info")
        header_frame.pack(fill=X)
        
        ttk.Label(
            header_frame,
            text="📊 Stock Management",
            font=("Helvetica", 18, "bold"),
            bootstyle="inverse-info"
        ).pack(side=LEFT, padx=20, pady=15)
        
        # Main content
        content_frame = ttk.Frame(self.window)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Buttons frame
        top_frame = ttk.Frame(content_frame)
        top_frame.pack(fill=X, pady=(0, 15))
        
        ttk.Button(top_frame, text="📥 Stock In", command=self.stock_in, bootstyle="success", width=15).pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="📤 Stock Out", command=self.stock_out, bootstyle="warning", width=15).pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="📷 Quick Scan", command=self.quick_scan, bootstyle="info", width=15).pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="⚠️ Low Stock Alert", command=self.show_low_stock, bootstyle="danger", width=18).pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="🔄 Refresh", command=self.load_stock_movements, bootstyle="secondary", width=15).pack(side=RIGHT, padx=5)
        
        # Stock movements table
        table_frame = ttk.Frame(content_frame)
        table_frame.pack(fill=BOTH, expand=YES)
        
        columns = ("ID", "Product", "Type", "Quantity", "Reason", "User", "Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Product", text="Product Name")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Reason", text="Reason")
        self.tree.heading("User", text="User")
        self.tree.heading("Date", text="Date & Time")
        
        self.tree.column("Type", width=100)
        self.tree.column("Quantity", width=100)
        self.tree.column("Reason", width=250)
        self.tree.column("User", width=120)
        self.tree.column("Date", width=180)
        self.tree.column("Quantity", width=100)
        self.tree.column("Reason", width=250)
        self.tree.column("User", width=120)
        self.tree.column("Date", width=180)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Status bar
        self.status_label = ttk.Label(content_frame, text="", font=("Helvetica", 9))
        self.status_label.pack(fill=X, pady=(10, 0))
    
    def load_stock_movements(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load stock movements
        movements = self.db.get_stock_movements(limit=200)
        
        for movement in movements:
            movement_type = "Stock In" if movement[3] == 'IN' else "Stock Out"
            self.tree.insert("", END, values=(
                movement[0],  # ID
                movement[2],  # Product name
                movement_type,  # Type
                movement[4],  # Quantity
                movement[5] or "",  # Reason
                movement[6],  # User
                movement[7]. strftime("%Y-%m-%d %H:%M:%S") if movement[7] else ""
            ), tags=(movement[3],))
        
        # Color code
        self.tree.tag_configure('IN', background='#ccffcc')
        self.tree.tag_configure('OUT', background='#ffddcc')
        
        self.status_label.config(text=f"Total movements: {len(movements)}")
    
    def stock_in(self):
        StockInOutDialog(self.window, self. db, self.user, 'IN', self.load_stock_movements)
    
    def stock_out(self):
        StockInOutDialog(self.window, self.db, self.user, 'OUT', self.load_stock_movements)
    
    def quick_scan(self):
        QuickScanDialog(self.window, self.db, self.user, self.load_stock_movements)
    
    def show_low_stock(self):
        LowStockDialog(self.window, self.db)

class StockInOutDialog: 
    def __init__(self, parent, db, user, movement_type, callback):
        self.window = ttk.Toplevel(parent)
        title = "Stock In" if movement_type == 'IN' else "Stock Out"
        self.window.title(title)
        self.window.geometry("650x600")
        self.db = db
        self.user = user
        self.movement_type = movement_type
        self.callback = callback
        
        self.center_window()
        self.window.transient(parent)
        self.window.grab_set()
        
        self.products = self.db.get_all_products()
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
        
        title = "📥 Stock In" if self.movement_type == 'IN' else "📤 Stock Out"
        color = "success" if self.movement_type == 'IN' else "warning"
        
        ttk.Label(main_frame, text=title, font=("Helvetica", 18, "bold"), bootstyle=color).pack(pady=(0, 20))
        
        # Barcode scan option
        scan_frame = ttk.Labelframe(main_frame, text="Option 1: Scan Barcode", padding=10)
        scan_frame.pack(fill=X, pady=(0, 15))
        
        barcode_input_frame = ttk.Frame(scan_frame)
        barcode_input_frame.pack(fill=X)
        
        ttk.Label(barcode_input_frame, text="Scan/Enter Barcode:", font=("Helvetica", 10)).pack(side=LEFT, padx=(0, 10))
        self.barcode_scan_entry = ttk.Entry(barcode_input_frame, font=("Helvetica", 11), width=25)
        self.barcode_scan_entry.pack(side=LEFT, fill=X, expand=YES, ipady=5)
        self.barcode_scan_entry.bind('<Return>', self.lookup_barcode)
        
        ttk.Button(barcode_input_frame, text="🔍 Lookup", command=self.lookup_barcode, 
                  bootstyle="info-outline", width=12).pack(side=LEFT, padx=(5, 0))
        
        ttk.Label(scan_frame, text="💡 Scan barcode or enter manually, then press Enter or click Lookup", 
                 font=("Helvetica", 8), bootstyle="secondary").pack(pady=(5, 0))
        
        # OR separator
        ttk.Separator(main_frame, orient='horizontal').pack(fill=X, pady=15)
        
        or_label = ttk.Label(main_frame, text="OR", font=("Helvetica", 10, "bold"), bootstyle="secondary")
        or_label.pack()
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=X, pady=15)
        
        # Manual selection option
        manual_frame = ttk.Labelframe(main_frame, text="Option 2: Select Manually", padding=10)
        manual_frame.pack(fill=X, pady=(0, 15))
        
        ttk.Label(manual_frame, text="Select Product:", font=("Helvetica", 10)).pack(anchor=W, pady=(5, 5))
        
        self.product_var = ttk.StringVar()
        self.product_combo = ttk.Combobox(
            manual_frame,
            textvariable=self.product_var,
            values=[f"{p[1]} - {p[3]}" for p in self.products],
            state="readonly",
            font=("Helvetica", 11)
        )
        self.product_combo.pack(fill=X, pady=(0, 10), ipady=5)
        self.product_combo.bind('<<ComboboxSelected>>', self. on_product_select)
        
        # Current stock info
        self.stock_info_label = ttk.Label(main_frame, text="", font=("Helvetica", 10, "bold"), bootstyle="info")
        self.stock_info_label.pack(anchor=W, pady=(10, 15))
        
        # Quantity
        ttk.Label(main_frame, text="Quantity *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.quantity_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.quantity_entry. pack(fill=X, pady=(0, 10), ipady=5)
        
        # Reason
        ttk.Label(main_frame, text="Reason", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.reason_text = ttk.Text(main_frame, height=4, font=("Helvetica", 10))
        self.reason_text.pack(fill=BOTH, expand=YES, pady=(0, 20))
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X)
        
        ttk.Button(btn_frame, text="Submit", command=self.submit, bootstyle=color, width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.window.destroy, bootstyle="secondary", width=15).pack(side=LEFT, padx=5)
        
        # Focus on barcode entry by default
        self.barcode_scan_entry.focus()
        
        self.selected_product = None
    
    def lookup_barcode(self, event=None):
        """Lookup product by barcode"""
        barcode_value = self.barcode_scan_entry.get().strip()
        
        if not barcode_value:
            messagebox.showwarning("Warning", "Please scan or enter a barcode", parent=self.window)
            return
        
        # Search by barcode
        product = self.db.get_product_by_barcode(barcode_value)
        
        if not product:
            # Try searching by product code as fallback
            product = self. db.get_product_by_code(barcode_value)
        
        if product:
            self.selected_product = product
            self.stock_info_label.config(
                text=f"✓ Product Found: {product[3]}\n"
                     f"Code: {product[1]} | Current Stock: {product[7]} | Price: LKR {product[6]: ,.2f}"
            )
            self.quantity_entry.focus()
            # Clear combo selection
            self.product_combo. set('')
        else:
            messagebox.showerror("Not Found", 
                f"No product found with barcode: {barcode_value}\n\nPlease try manual selection.", 
                parent=self.window)
            self.barcode_scan_entry.delete(0, END)
            self.selected_product = None
    
    def on_product_select(self, event):
        if self.product_combo.current() < 0:
            return
        
        product = self.products[self.product_combo.current()]
        self.selected_product = product
        self.stock_info_label.config(
            text=f"Selected: {product[3]} | Current Stock: {product[7]} | Price: LKR {product[6]:,.2f}"
        )
        # Clear barcode entry
        self.barcode_scan_entry.delete(0, END)
    
    def submit(self):
        if not self.selected_product:
            messagebox.showerror("Error", "Please select a product or scan a barcode", parent=self.window)
            return
        
        quantity_str = self.quantity_entry. get().strip()
        if not quantity_str:
            messagebox.showerror("Error", "Please enter quantity", parent=self.window)
            return
        
        try:
            quantity = int(quantity_str)
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
            
            product_id = self.selected_product[0]
            
            # Check stock for OUT movement
            if self.movement_type == 'OUT':
                current_stock = self.selected_product[7]
                if quantity > current_stock:
                    messagebox.showerror("Error", f"Insufficient stock.  Available: {current_stock}", parent=self.window)
                    return
            
            reason = self.reason_text.get("1.0", END).strip()
            
            self.db.add_stock_movement(product_id, self.movement_type, quantity, reason, self.user['id'])
            
            movement_name = "added to" if self.movement_type == 'IN' else "removed from"
            messagebox.showinfo("Success", 
                f"Stock {movement_name} successfully!\n\nProduct: {self.selected_product[3]}\nQuantity: {quantity}", 
                parent=self.window)
            
            self.callback()
            self.window.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid quantity: {str(e)}", parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update stock: {str(e)}", parent=self.window)

class QuickScanDialog:
    """Quick barcode scanning for stock operations"""
    def __init__(self, parent, db, user, callback):
        self.window = ttk.Toplevel(parent)
        self.window.title("Quick Scan - Stock Management")
        self.window.geometry("600x400")
        self.db = db
        self.user = user
        self.callback = callback
        
        self.center_window()
        self.window. transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window. winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        main_frame = ttk.Frame(self. window, padding=30)
        main_frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(main_frame, text="📷 Quick Scan", font=("Helvetica", 20, "bold"), bootstyle="info").pack(pady=(0, 20))
        
        ttk.Label(main_frame, text="Scan Product Barcode", font=("Helvetica", 12)).pack(pady=(10, 10))
        
        # Barcode entry
        self.barcode_entry = ttk.Entry(main_frame, font=("Helvetica", 16), width=30)
        self.barcode_entry.pack(pady=20, ipady=10)
        self.barcode_entry.focus()
        self.barcode_entry.bind('<Return>', self.process_scan)
        
        # Action selection
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(pady=20)
        
        ttk.Label(action_frame, text="Action:", font=("Helvetica", 11, "bold")).pack(side=LEFT, padx=(0, 10))
        
        self.action_var = ttk.StringVar(value="IN")
        ttk.Radiobutton(action_frame, text="Stock In", variable=self.action_var, value="IN", bootstyle="success").pack(side=LEFT, padx=10)
        ttk.Radiobutton(action_frame, text="Stock Out", variable=self.action_var, value="OUT", bootstyle="warning").pack(side=LEFT, padx=10)
        
        # Quantity
        qty_frame = ttk.Frame(main_frame)
        qty_frame.pack(pady=10)
        
        ttk. Label(qty_frame, text="Quantity:", font=("Helvetica", 11, "bold")).pack(side=LEFT, padx=(0, 10))
        self.qty_entry = ttk.Entry(qty_frame, font=("Helvetica", 12), width=10)
        self.qty_entry.pack(side=LEFT)
        self.qty_entry.insert(0, "1")
        
        # Status label
        self.status_label = ttk. Label(main_frame, text="Ready to scan.. .", font=("Helvetica", 10), bootstyle="secondary")
        self.status_label.pack(pady=20)
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="Process", command=self.process_scan, bootstyle="success", width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Close", command=self.window.destroy, bootstyle="secondary", width=15).pack(side=LEFT, padx=5)
    
    def process_scan(self, event=None):
        barcode_value = self.barcode_entry.get().strip()
        
        if not barcode_value:
            self.status_label.config(text="⚠️ Please scan or enter a barcode", bootstyle="warning")
            return
        
        qty_str = self.qty_entry.get().strip()
        
        try:
            quantity = int(qty_str)
            if quantity <= 0:
                raise ValueError("Quantity must be positive")
        except ValueError:
            messagebox.showerror("Error", "Invalid quantity", parent=self.window)
            return
        
        # Lookup product
        product = self.db.get_product_by_barcode(barcode_value)
        if not product:
            product = self.db.get_product_by_code(barcode_value)
        
        if not product:
            self.status_label.config(text=f"❌ Product not found: {barcode_value}", bootstyle="danger")
            self.barcode_entry.delete(0, END)
            messagebox.showwarning("Not Found", "Product not found", parent=self.window)
            return
        
        # Product found - show details
        action = self.action_var.get()
        action_text = "Stock In" if action == "IN" else "Stock Out"
        product_name = product[3]
        current_stock = product[7]
        product_id = product[0]
        
        # Show confirmation
        confirm_msg = (
            f"Product: {product_name}\n"
            f"Current Stock: {current_stock}\n"
            f"Action: {action_text}\n"
            f"Quantity: {quantity}\n\n"
            f"Confirm this transaction?"
        )
        
        if messagebox.askyesno("Confirm", confirm_msg, parent=self.window):
            # Process stock movement
            try:
                if action == "IN":
                    self.db.record_stock_movement(product_id, "IN", quantity, "Quick scan import", self.user['id'])
                    self.status_label.config(text=f"✅ {quantity} units added to {product_name}", bootstyle="success")
                else:
                    if current_stock < quantity:
                        messagebox.showerror("Error", f"Insufficient stock. Available: {current_stock}", parent=self.window)
                        return
                    self.db.record_stock_movement(product_id, "OUT", quantity, "Quick scan export", self.user['id'])
                    self.status_label.config(text=f"✅ {quantity} units removed from {product_name}", bootstyle="success")
                
                # Clear fields and refresh
                self.barcode_entry.delete(0, END)
                self.qty_entry.delete(0, END)
                self.qty_entry.insert(0, "1")
                self.barcode_entry.focus()
                self.callback()  # Refresh main window
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to record movement: {str(e)}", parent=self.window)
                self.status_label.config(text="❌ Error processing transaction", bootstyle="danger")


class LowStockDialog:
    def __init__(self, parent, db):
        self.window = ttk.Toplevel(parent)
        self.window.title("Low Stock Alert")
        self.window.geometry("700x500")
        self.db = db
        
        self.center_window()
        self.window.transient(parent)
        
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
        
        # Title
        ttk.Label(main_frame, text="⚠️ Low Stock Alert", font=("Helvetica", 16, "bold"), bootstyle="warning").pack(pady=(0, 20))
        
        # Info
        ttk.Label(main_frame, text="Products running low on stock:", font=("Helvetica", 11)).pack(anchor=W, pady=(0, 10))
        
        # Table frame
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=BOTH, expand=YES)
        
        columns = ("Product Name", "Current Stock", "Reorder Level", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("Product Name", text="Product Name")
        self.tree.heading("Current Stock", text="Current Stock")
        self.tree.heading("Reorder Level", text="Reorder Level")
        self.tree.heading("Status", text="Status")
        
        self.tree.column("Product Name", width=300)
        self.tree.column("Current Stock", width=120)
        self.tree.column("Reorder Level", width=120)
        self.tree.column("Status", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Load low stock products
        self.load_low_stock()
        
        # Close button
        ttk.Button(main_frame, text="Close", command=self.window.destroy, bootstyle="secondary", width=15).pack(pady=(20, 0))
    
    def load_low_stock(self):
        """Load products with low stock"""
        products = self.db.get_all_products()
        
        low_stock_count = 0
        for product in products:
            if product[7] <= product[8]:  # quantity <= reorder_level
                low_stock_count += 1
                stock_needed = product[8] - product[7]
                self.tree.insert("", END, values=(
                    product[3],  # Name
                    product[7],  # Current quantity
                    product[8],  # Reorder level
                    f"Order {stock_needed} units"
                ), tags=('low_stock',))
        
        self.tree.tag_configure('low_stock', background='#ffcccc')
        
        if low_stock_count == 0:
            self.tree.insert("", END, values=("All products in stock", "", "", "✓"))
            self.tree.tag_configure('good_stock', background='#ccffcc')
            for item in self.tree.get_children():
                self.tree.item(item, tags=('good_stock',))