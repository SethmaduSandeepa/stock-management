import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class Reports:
    def __init__(self, parent, db, user):
        self.window = ttk.Toplevel(parent)
        self.window.title("Reports")
        self.window.geometry("1200x700")
        self.db = db
        self.user = user
        
        self.center_window()
        self.setup_ui()
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        # Header
        header_frame = ttk.Frame(self.window, bootstyle="secondary")
        header_frame.pack(fill=X)
        
        ttk.Label(
            header_frame,
            text="📈 Reports",
            font=("Helvetica", 18, "bold"),
            bootstyle="inverse-secondary"
        ).pack(side=LEFT, padx=20, pady=15)
        
        # Main content
        content_frame = ttk.Frame(self.window)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Report selection
        report_frame = ttk.Frame(content_frame)
        report_frame.pack(fill=X, pady=(0, 20))
        
        ttk.Button(
            report_frame,
            text="📊 Sales Summary",
            command=self.show_sales_summary,
            bootstyle="info",
            width=20
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            report_frame,
            text="📦 Stock Overview",
            command=self.show_stock_overview,
            bootstyle="info",
            width=20
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            report_frame,
            text="⚠️ Low Stock Items",
            command=self.show_low_stock_report,
            bootstyle="warning",
            width=20
        ).pack(side=LEFT, padx=5)
        
        # Content display area
        self.display_frame = ttk.Frame(content_frame)
        self.display_frame.pack(fill=BOTH, expand=YES)
        
        # Welcome message
        ttk.Label(
            self.display_frame,
            text="Select a report from above to view detailed information.",
            font=("Helvetica", 14),
            bootstyle="secondary"
        ).pack(pady=50)
    
    def show_sales_summary(self):
        """Display sales summary report"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
        
        try:
            stats = self.db.get_dashboard_stats()
            
            frame = ttk.Frame(self.display_frame)
            frame.pack(fill=BOTH, expand=YES)
            
            ttk.Label(frame, text="Sales Summary", font=("Helvetica", 16, "bold")).pack(pady=10)
            
            ttk.Label(frame, text=f"Today's Sales: LKR {stats['today_sales']:,.2f}", 
                     font=("Helvetica", 12)).pack(pady=5)
            ttk.Label(frame, text=f"This Month's Sales: LKR {stats['month_sales']:,.2f}", 
                     font=("Helvetica", 12)).pack(pady=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}", parent=self.window)
    
    def show_stock_overview(self):
        """Display stock overview report"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
        
        try:
            stats = self.db.get_dashboard_stats()
            
            frame = ttk.Frame(self.display_frame)
            frame.pack(fill=BOTH, expand=YES)
            
            ttk.Label(frame, text="Stock Overview", font=("Helvetica", 16, "bold")).pack(pady=10)
            
            ttk.Label(frame, text=f"Total Products: {stats['total_products']}", 
                     font=("Helvetica", 12)).pack(pady=5)
            ttk.Label(frame, text=f"Total Stock Value: LKR {stats['total_stock_value']:,.2f}", 
                     font=("Helvetica", 12)).pack(pady=5)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}", parent=self.window)
    
    def show_low_stock_report(self):
        """Display low stock items report"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
        
        try:
            stats = self.db.get_dashboard_stats()
            
            frame = ttk.Frame(self.display_frame)
            frame.pack(fill=BOTH, expand=YES)
            
            ttk.Label(frame, text="Low Stock Alert", font=("Helvetica", 16, "bold")).pack(pady=10)
            
            if stats['low_stock_count'] > 0:
                ttk.Label(frame, text=f"Items with Low Stock: {stats['low_stock_count']}", 
                         font=("Helvetica", 12), bootstyle="warning").pack(pady=5)
                ttk.Label(frame, text="Review and reorder stock levels as needed.", 
                         font=("Helvetica", 11)).pack(pady=10)
            else:
                ttk.Label(frame, text="No items with low stock.", 
                         font=("Helvetica", 12), bootstyle="success").pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}", parent=self.window)
