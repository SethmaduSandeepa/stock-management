import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from config import Config
from database import Database
from login_window import LoginWindow
from product_management import ProductManagement
from stock_management import StockManagement
from sales_management import SalesManagement
from reports import Reports
from tkinter import messagebox
import tkinter as tk
from PIL import Image, ImageTk
import os

class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title(Config.APP_NAME)
        self.root.geometry("1400x800")
        self.db = None
        self.current_user = None
        
        # Set window icon if logo exists
        logo_path = os.path.join(os.path.dirname(__file__), 'stocklogo.png')
        if os.path.exists(logo_path):
            try:
                logo_img = Image.open(logo_path)
                self.logo_photo = ImageTk.PhotoImage(logo_img)
                self.root.iconphoto(False, self.logo_photo)
            except Exception as e:
                print(f"Warning: Could not load logo as icon: {e}")
        
        try:
            # Initialize database
            self.db = Database()
            
            # Show login window
            self.show_login()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize application: {str(e)}")
            self.root.quit()
    
    def show_login(self):
        """Display login window"""
        LoginWindow(self.root, self.db, self.on_login_success)
    
    def on_login_success(self, user):
        """Called when user logs in successfully"""
        self.current_user = user
        self.show_dashboard()
    
    def show_dashboard(self):
        """Display main dashboard"""
        # Clear window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Header
        header_frame = ttk.Frame(self.root, bootstyle="primary")
        header_frame.pack(fill=X)
        
        # Welcome message and user info
        user_info = f"👤 {self.current_user['username']} ({self.current_user['role'].title()})"
        ttk.Label(
            header_frame,
            text=f"📊 {Config.APP_NAME} - {Config.APP_VERSION}",
            font=("Helvetica", 20, "bold"),
            bootstyle="inverse-primary"
        ).pack(side=LEFT, padx=20, pady=10)
        
        ttk.Label(
            header_frame,
            text=user_info,
            font=("Helvetica", 11),
            bootstyle="inverse-primary"
        ).pack(side=RIGHT, padx=20, pady=10)
        
        # Main content
        content_frame = ttk.Frame(self.root)
        content_frame.pack(fill=BOTH, expand=YES, padx=20, pady=20)
        
        # Navigation menu
        menu_frame = ttk.Frame(content_frame)
        menu_frame.pack(fill=X, pady=(0, 20))
        
        ttk.Button(
            menu_frame,
            text="📦 Product Management",
            command=lambda: ProductManagement(self.root, self.db, self.current_user),
            bootstyle="info",
            width=25
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            menu_frame,
            text="📤 Stock Management",
            command=lambda: StockManagement(self.root, self.db, self.current_user),
            bootstyle="success",
            width=25
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            menu_frame,
            text="💰 Sales Management",
            command=lambda: SalesManagement(self.root, self.db, self.current_user),
            bootstyle="warning",
            width=25
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            menu_frame,
            text="📈 Reports",
            command=lambda: Reports(self.root, self.db, self.current_user),
            bootstyle="secondary",
            width=25
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            menu_frame,
            text="🚪 Logout",
            command=self.logout,
            bootstyle="danger",
            width=15
        ).pack(side=RIGHT, padx=5)
        
        # Dashboard content
        info_label = ttk.Label(
            content_frame,
            text="Select an option from the menu above to manage your inventory.",
            font=("Helvetica", 14),
            bootstyle="secondary"
        )
        info_label.pack(pady=100)
        
        # Get and display statistics
        try:
            stats = self.db.get_dashboard_stats()
            
            stats_frame = ttk.Frame(content_frame)
            stats_frame.pack(fill=BOTH, expand=YES)
            
            ttk.Label(
                stats_frame,
                text=f"📦 Total Products: {stats['total_products']}",
                font=("Helvetica", 12),
                bootstyle="primary"
            ).pack(pady=10)
            
            ttk.Label(
                stats_frame,
                text=f"💵 Total Stock Value: LKR {stats['total_stock_value']:,.2f}",
                font=("Helvetica", 12),
                bootstyle="primary"
            ).pack(pady=10)
            
            ttk.Label(
                stats_frame,
                text=f"⚠️ Low Stock Items: {stats['low_stock_count']}",
                font=("Helvetica", 12),
                bootstyle="warning" if stats['low_stock_count'] > 0 else "primary"
            ).pack(pady=10)
            
            ttk.Label(
                stats_frame,
                text=f"📊 Today's Sales: LKR {stats['today_sales']:,.2f}",
                font=("Helvetica", 12),
                bootstyle="primary"
            ).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load statistics: {str(e)}")
    
    def logout(self):
        """Logout current user"""
        self.current_user = None
        self.show_login()


def main():
    """Main entry point"""
    root = ttk.Window(themename="darkly")
    app = MainApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
