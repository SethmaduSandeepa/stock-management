import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox

class LoginWindow: 
    def __init__(self, parent, db, on_success):
        self.window = ttk.Toplevel(parent)
        self.window.title("Login")
        self.window.geometry("450x350")
        self.db = db
        self.on_success = on_success
        
        # Center window
        self.center_window()
        
        # Make modal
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
        # Main frame
        main_frame = ttk.Frame(self.window, padding=30)
        main_frame.pack(fill=BOTH, expand=YES)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="🔐 Admin Login",
            font=("Helvetica", 24, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 30))
        
        # Username
        ttk.Label(main_frame, text="Username:", font=("Helvetica", 11)).pack(anchor=W, pady=(10, 5))
        self.username_entry = ttk.Entry(main_frame, font=("Helvetica", 12))
        self.username_entry.pack(fill=X, pady=(0, 15), ipady=5)
        self.username_entry.focus()
        
        # Password
        ttk.Label(main_frame, text="Password:", font=("Helvetica", 11)).pack(anchor=W, pady=(0, 5))
        self.password_entry = ttk.Entry(main_frame, show="●", font=("Helvetica", 12))
        self.password_entry.pack(fill=X, pady=(0, 25), ipady=5)
        
        # Login button
        login_btn = ttk.Button(
            main_frame,
            text="Login",
            command=self.login,
            bootstyle="success",
            width=20
        )
        login_btn.pack(pady=10)
        
        # Default credentials info
        info_label = ttk.Label(
            main_frame,
            text="Default:  admin / s@1234",
            font=("Helvetica", 9),
            bootstyle="secondary"
        )
        info_label.pack(pady=10)
        
        # Bind Enter key
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.login())
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password", parent=self.window)
            return
        
        user = self.db.verify_user(username, password)
        if user:
            self.window.destroy()
            self.on_success(user)
        else:
            messagebox.showerror("Error", "Invalid username or password", parent=self.window)
            self.password_entry.delete(0, END)
            self.password_entry.focus()