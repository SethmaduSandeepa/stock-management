import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import io
import os

class ProductManagement:
    def __init__(self, parent, db, user):
        self.window = ttk.Toplevel(parent)
        self.window.title("Product Management")
        self.window.geometry("1200x700")
        self.db = db
        self.user = user
        
        self.center_window()
        self.setup_ui()
        self.load_products()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        # Header
        header_frame = ttk.Frame(self.window, bootstyle="primary")
        header_frame.pack(fill=X)
        
        ttk.Label(
            header_frame,
            text="📦 Product Management",
            font=("Helvetica", 18, "bold"),
            bootstyle="inverse-primary"
        ).pack(side=LEFT, padx=20, pady=15)
        
        # Main content
        content_frame = ttk.Frame(self.window)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Search and buttons frame
        top_frame = ttk.Frame(content_frame)
        top_frame.pack(fill=X, pady=(0, 15))
        
        # Search
        ttk.Label(top_frame, text="Search:", font=("Helvetica", 10)).pack(side=LEFT, padx=(0, 5))
        self.search_entry = ttk.Entry(top_frame, width=30)
        self.search_entry.pack(side=LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_products())
        
        ttk.Button(top_frame, text="🔍 Search", command=self.search_products, bootstyle="info").pack(side=LEFT, padx=5)
        ttk.Button(top_frame, text="🔄 Refresh", command=self.load_products, bootstyle="secondary").pack(side=LEFT, padx=5)
        
        # Action buttons
        ttk.Button(top_frame, text="➕ Add Product", command=self.add_product, bootstyle="success").pack(side=RIGHT, padx=5)
        ttk.Button(top_frame, text="✏️ Edit", command=self.edit_product, bootstyle="warning").pack(side=RIGHT, padx=5)
        ttk.Button(top_frame, text="🗑️ Delete", command=self.delete_product, bootstyle="danger").pack(side=RIGHT, padx=5)
        ttk.Button(top_frame, text="🏷️ View Barcode", command=self.view_barcode, bootstyle="info-outline").pack(side=RIGHT, padx=5)
        
        # Products table
        table_frame = ttk.Frame(content_frame)
        table_frame.pack(fill=BOTH, expand=YES)
        
        columns = ("ID", "Code", "Barcode", "Name", "Category", "Price", "Quantity", "Reorder Level", "Status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        # Configure columns
        self.tree.heading("ID", text="ID")
        self.tree.heading("Code", text="Product Code")
        self.tree.heading("Barcode", text="Barcode")
        self.tree.heading("Name", text="Product Name")
        self.tree.heading("Category", text="Category")
        self.tree.heading("Price", text="Price (LKR)")
        self.tree.heading("Quantity", text="Quantity")
        self.tree.heading("Reorder Level", text="Reorder Level")
        self.tree.heading("Status", text="Status")
        
        self.tree.column("ID", width=50)
        self.tree.column("Code", width=100)
        self.tree.column("Barcode", width=120)
        self.tree.column("Name", width=200)
        self.tree.column("Category", width=120)
        self.tree.column("Price", width=100)
        self.tree.column("Quantity", width=80)
        self.tree.column("Reorder Level", width=110)
        self.tree.column("Status", width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=YES)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Status bar
        self.status_label = ttk.Label(content_frame, text="", font=("Helvetica", 9))
        self.status_label.pack(fill=X, pady=(10, 0))
    
    def load_products(self):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load products
        products = self.db.get_all_products()
        
        for product in products:
            status = "Low Stock" if product[7] <= product[8] else "In Stock"
            self.tree.insert("", END, values=(
                product[0],  # ID
                product[1],  # Code
                product[2] or "N/A",  # Barcode
                product[3],  # Name
                product[4],  # Category
                f"{product[6]:,.2f}",  # Price
                product[7],  # Quantity
                product[8],  # Reorder Level
                status
            ), tags=('low_stock' if status == "Low Stock" else '',))
        
        # Color low stock items
        self.tree.tag_configure('low_stock', background='#ffcccc')
        
        self.status_label.config(text=f"Total products: {len(products)}")
    
    def search_products(self):
        search_term = self.search_entry.get().strip()
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if not search_term:
            self.load_products()
            return
        
        # Search products
        products = self.db.search_products(search_term)
        
        for product in products:
            status = "Low Stock" if product[7] <= product[8] else "In Stock"
            self.tree.insert("", END, values=(
                product[0], product[1], product[2] or "N/A", product[3], product[4],
                f"{product[6]:,.2f}", product[7], product[8], status
            ), tags=('low_stock' if status == "Low Stock" else '',))
        
        self.tree.tag_configure('low_stock', background='#ffcccc')
        self.status_label.config(text=f"Found {len(products)} product(s)")
    
    def add_product(self):
        AddEditProductDialog(self.window, self.db, None, self.load_products)
    
    def edit_product(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to edit", parent=self.window)
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        
        AddEditProductDialog(self.window, self.db, product_id, self.load_products)
    
    def delete_product(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to delete", parent=self.window)
            return
        
        item = self.tree.item(selection[0])
        product_name = item['values'][3]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{product_name}'? ", parent=self.window):
            try:
                product_id = item['values'][0]
                self.db.delete_product(product_id)
                messagebox.showinfo("Success", "Product deleted successfully", parent=self.window)
                self.load_products()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete product: {str(e)}", parent=self.window)
    
    def view_barcode(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a product to view barcode", parent=self.window)
            return
        
        item = self.tree.item(selection[0])
        product_id = item['values'][0]
        
        BarcodeViewDialog(self.window, self.db, product_id)

class AddEditProductDialog: 
    def __init__(self, parent, db, product_id, callback):
        self.window = ttk.Toplevel(parent)
        self.window.title("Add Product" if not product_id else "Edit Product")
        self.window.geometry("600x700")
        self.db = db
        self.product_id = product_id
        self.callback = callback
        
        self.center_window()
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
        
        if product_id:
            self.load_product_data()
    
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
        
        title = "Add New Product" if not self.product_id else "Edit Product"
        ttk.Label(main_frame, text=title, font=("Helvetica", 18, "bold")).pack(pady=(0, 20))
        
        # Product Code
        ttk.Label(main_frame, text="Product Code *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.code_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.code_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        if self.product_id:
            self.code_entry.config(state=DISABLED)
        
        # Barcode with scan button
        barcode_label_frame = ttk.Frame(main_frame)
        barcode_label_frame.pack(fill=X, pady=(10, 5))
        ttk.Label(barcode_label_frame, text="Barcode (EAN-13)", font=("Helvetica", 10, "bold")).pack(side=LEFT)
        ttk.Label(barcode_label_frame, text="(Optional - can scan or enter manually)", font=("Helvetica", 8), bootstyle="secondary").pack(side=LEFT, padx=10)
        
        barcode_frame = ttk.Frame(main_frame)
        barcode_frame.pack(fill=X, pady=(0, 10))
        
        self.barcode_entry = ttk.Entry(barcode_frame, font=("Helvetica", 11))
        self.barcode_entry.pack(side=LEFT, fill=X, expand=YES, ipady=5)
        self.barcode_entry.bind('<Return>', lambda e: self.name_entry.focus())
        
        ttk.Button(barcode_frame, text="📷 Focus to Scan", command=self.focus_barcode, bootstyle="info-outline", width=15).pack(side=LEFT, padx=(5, 0))
        
        # Help text
        help_frame = ttk.Frame(main_frame)
        help_frame.pack(fill=X, pady=(0, 10))
        ttk.Label(help_frame, text="💡 Tip: Click 'Focus to Scan', then use barcode scanner", 
                 font=("Helvetica", 8), bootstyle="info").pack(anchor=W)
        
        # Product Name
        ttk.Label(main_frame, text="Product Name *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.name_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.name_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        # Category
        ttk.Label(main_frame, text="Category *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.category_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.category_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        # Price
        ttk.Label(main_frame, text="Price (LKR) *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.price_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.price_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        # Initial Quantity (only for new products)
        if not self.product_id:
            ttk.Label(main_frame, text="Initial Quantity *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
            self.quantity_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
            self.quantity_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        # Reorder Level
        ttk.Label(main_frame, text="Reorder Level *", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.reorder_entry = ttk.Entry(main_frame, font=("Helvetica", 11))
        self.reorder_entry.pack(fill=X, pady=(0, 10), ipady=5)
        
        # Description
        ttk.Label(main_frame, text="Description", font=("Helvetica", 10, "bold")).pack(anchor=W, pady=(10, 5))
        self.description_text = ttk.Text(main_frame, height=4, font=("Helvetica", 10))
        self.description_text.pack(fill=BOTH, expand=YES, pady=(0, 20))
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X)
        
        ttk.Button(btn_frame, text="Save", command=self.save, bootstyle="success", width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.window.destroy, bootstyle="secondary", width=15).pack(side=LEFT, padx=5)
    
    def focus_barcode(self):
        """Focus on barcode entry for scanning"""
        self.barcode_entry.delete(0, END)
        self.barcode_entry.focus()
        self.status_msg = messagebox.showinfo("Ready to Scan", 
            "Barcode scanner is ready!\n\nScan the barcode now, or enter manually.",
            parent=self.window)
    
    def load_product_data(self):
        product = self.db.get_product_by_id(self.product_id)
        if product:
            self.code_entry.insert(0, product[1])
            if product[2]:
                self.barcode_entry.insert(0, product[2])
            self.name_entry.insert(0, product[3])
            self.category_entry.insert(0, product[4])
            self.price_entry.insert(0, str(product[6]))
            self.reorder_entry.insert(0, str(product[8]))
            if product[5]:
                self.description_text.insert("1.0", product[5])
    
    def save(self):
        # Validate inputs
        code = self.code_entry.get().strip()
        barcode_value = self.barcode_entry.get().strip() or None
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        price = self.price_entry.get().strip()
        reorder = self.reorder_entry.get().strip()
        description = self.description_text.get("1.0", END).strip()
        
        if not all([code, name, category, price, reorder]):
            messagebox.showerror("Error", "Please fill in all required fields", parent=self.window)
            return
        
        # Validate barcode format if provided
        if barcode_value:
            if not barcode_value.isdigit():
                messagebox.showerror("Error", "Barcode must contain only numbers", parent=self.window)
                return
            if len(barcode_value) not in [8, 12, 13]:  # EAN-8, UPC, EAN-13
                messagebox.showwarning("Warning", 
                    "Barcode should be 8, 12, or 13 digits for standard formats.\nContinuing anyway...", 
                    parent=self.window)
        
        try:
            price = float(price)
            reorder = int(reorder)
            
            if price <= 0 or reorder < 0:
                raise ValueError("Price and reorder level must be positive")
            
            if not self.product_id:
                quantity = self.quantity_entry.get().strip()
                if not quantity: 
                    messagebox.showerror("Error", "Please enter initial quantity", parent=self.window)
                    return
                quantity = int(quantity)
                if quantity < 0:
                    raise ValueError("Quantity must be non-negative")
                
                self.db.add_product(code, barcode_value, name, category, description, price, quantity, reorder)
                messagebox.showinfo("Success", "Product added successfully", parent=self.window)
            else:
                self.db.update_product(self.product_id, barcode_value, name, category, description, price, reorder)
                messagebox.showinfo("Success", "Product updated successfully", parent=self.window)
            
            self.callback()
            self.window.destroy()
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}", parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save product: {str(e)}", parent=self.window)

class BarcodeViewDialog: 
    def __init__(self, parent, db, product_id):
        self.window = ttk.Toplevel(parent)
        self.window.title("Product Barcode")
        self.window.geometry("500x600")
        self.db = db
        self.product_id = product_id
        
        self.center_window()
        self.window.transient(parent)
        
        product = self.db.get_product_by_id(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found", parent=parent)
            self.window.destroy()
            return
        
        if not product[2]:  # No barcode
            messagebox.showwarning("Warning", "This product doesn't have a barcode assigned", parent=parent)
            self.window.destroy()
            return
        
        self.product = product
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
        
        # Product info
        ttk.Label(main_frame, text=self.product[3], font=("Helvetica", 16, "bold")).pack(pady=(0, 5))
        ttk.Label(main_frame, text=f"Code: {self.product[1]}", font=("Helvetica", 11)).pack(pady=(0, 20))
        
        # Generate barcode image
        try:
            # Determine barcode type
            barcode_number = self.product[2]
            if len(barcode_number) == 13:
                barcode_class = barcode.get_barcode_class('ean13')
            elif len(barcode_number) == 8:
                barcode_class = barcode.get_barcode_class('ean8')
            elif len(barcode_number) == 12:
                barcode_class = barcode.get_barcode_class('upca')
            else:
                barcode_class = barcode.get_barcode_class('code128')
            
            # Generate barcode
            barcode_instance = barcode_class(barcode_number, writer=ImageWriter())
            
            # Save to BytesIO
            buffer = io.BytesIO()
            barcode_instance.write(buffer)
            buffer.seek(0)
            
            # Load and display image
            img = Image.open(buffer)
            img = img.resize((400, 200), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            img_label = ttk.Label(main_frame, image=photo)
            img_label.image = photo  # Keep a reference
            img_label.pack(pady=20)
            
            # Barcode number
            ttk.Label(main_frame, text=f"Barcode: {barcode_number}", 
                     font=("Helvetica", 12, "bold")).pack(pady=10)
            
            # Save button
            ttk.Button(main_frame, text="💾 Save Barcode Image", 
                      command=lambda: self.save_barcode_image(barcode_instance),
                      bootstyle="success").pack(pady=10)
            
        except Exception as e:
            ttk.Label(main_frame, text=f"Error generating barcode: {str(e)}", 
                     font=("Helvetica", 11), bootstyle="danger").pack(pady=20)
        
        # Close button
        ttk.Button(main_frame, text="Close", command=self.window.destroy, 
                  bootstyle="secondary", width=15).pack(pady=20)
    
    def save_barcode_image(self, barcode_instance):
        """Save barcode image to file"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                initialfile=f"barcode_{self.product[1]}",
                parent=self.window
            )
            
            if filename:
                barcode_instance.save(filename.replace('.png', ''))
                messagebox.showinfo("Success", f"Barcode saved to:\n{filename}", parent=self.window)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save barcode: {str(e)}", parent=self.window)