import sqlite3
from config import Config
from datetime import datetime
import hashlib
import os

class Database:
    def __init__(self):
        self.connection = None
        self.db_path = "stock_management.db"
        self.connect()
        self.create_tables()
        self.create_default_admin()
    
    def connect(self):
        """Connect to SQLite database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            print("✓ Connected to SQLite database successfully!")
        except sqlite3.Error as e:
            print(f"✗ Error connecting to SQLite: {e}")
            raise
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        cursor = self.connection.cursor()
        
        # Users table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Products table with barcode support
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_code TEXT UNIQUE NOT NULL,
            barcode TEXT UNIQUE,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            quantity INTEGER DEFAULT 0,
            reorder_level INTEGER DEFAULT 10,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Stock Movements table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS StockMovements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            reason TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES Products(id),
            FOREIGN KEY(user_id) REFERENCES Users(id)
        )
        """)
        
        # Sales table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS Sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            customer_name TEXT,
            user_id INTEGER,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(product_id) REFERENCES Products(id),
            FOREIGN KEY(user_id) REFERENCES Users(id)
        )
        """)
        
        self.connection.commit()
        print("✓ Database tables created/verified successfully!")
    
    def create_default_admin(self):
        """Create default admin user if not exists"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM Users WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute("""
                INSERT INTO Users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
            """, ('admin', 'admin@shop.com', password_hash, 'admin'))
            self.connection.commit()
            print("✓ Default admin user created (username: admin, password: admin123)")
    
    # User Operations
    def verify_user(self, username, password):
        """Verify user credentials"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, username, email, password_hash, role 
            FROM Users 
            WHERE username = ? AND password_hash = ?
        """, (username, password_hash))
        
        row = cursor.fetchone()
        if row:
            return {
                'id': row[0],
                'username': row[1],
                'email': row[2],
                'role': row[4]
            }
        return None
    
    # Product Operations
    def add_product(self, product_code, barcode, name, category, description, price, quantity, reorder_level):
        """Add new product"""
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO Products (product_code, barcode, name, category, description, price, quantity, reorder_level)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (product_code, barcode, name, category, description, price, quantity, reorder_level))
        self.connection.commit()
        return cursor.lastrowid
    
    def update_product(self, product_id, barcode, name, category, description, price, reorder_level):
        """Update existing product"""
        cursor = self.connection.cursor()
        cursor.execute("""
            UPDATE Products 
            SET barcode = ?, name = ?, category = ?, description = ?, price = ?, reorder_level = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (barcode, name, category, description, price, reorder_level, product_id))
        self.connection.commit()
    
    def delete_product(self, product_id):
        """Delete product"""
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM Products WHERE id = ?", (product_id,))
        self.connection.commit()
    
    def get_all_products(self):
        """Get all products"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
            FROM Products
            ORDER BY name
        """)
        return cursor.fetchall()
    
    def search_products(self, search_term):
        """Search products by name, category, or code"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
            FROM Products
            WHERE name LIKE ? OR category LIKE ? OR product_code LIKE ? OR barcode LIKE ?
            ORDER BY name
        """, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
        return cursor.fetchall()
    
    def get_product_by_id(self, product_id):
        """Get product by ID"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
            FROM Products
            WHERE id = ?
        """, (product_id,))
        return cursor.fetchone()
    
    def get_product_by_barcode(self, barcode):
        """Get product by barcode"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
            FROM Products
            WHERE barcode = ?
        """, (barcode,))
        return cursor.fetchone()
    
    def get_product_by_code(self, product_code):
        """Get product by code"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
            FROM Products
            WHERE product_code = ?
        """, (product_code,))
        return cursor.fetchone()
    
    # Stock Operations
    def add_stock(self, product_id, quantity, reason, user_id):
        """Add stock"""
        cursor = self.connection.cursor()
        cursor.execute("UPDATE Products SET quantity = quantity + ? WHERE id = ?", (quantity, product_id))
        cursor.execute("""
            INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
            VALUES (?, 'IN', ?, ?, ?)
        """, (product_id, quantity, reason, user_id))
        self.connection.commit()
    
    def remove_stock(self, product_id, quantity, reason, user_id):
        """Remove stock"""
        cursor = self.connection.cursor()
        cursor.execute("UPDATE Products SET quantity = quantity - ? WHERE id = ?", (quantity, product_id))
        cursor.execute("""
            INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
            VALUES (?, 'OUT', ?, ?, ?)
        """, (product_id, quantity, reason, user_id))
        self.connection.commit()
    
    def get_stock_movements(self, limit=100):
        """Get stock movements"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT sm.id, sm.product_id, p.name, sm.movement_type, sm.quantity, sm.reason, u.username, sm.created_at
            FROM StockMovements sm
            JOIN Products p ON sm.product_id = p.id
            LEFT JOIN Users u ON sm.user_id = u.id
            ORDER BY sm.created_at DESC
            LIMIT ?
        """, (limit,))
        return cursor.fetchall()
    
    # Sales Operations
    def record_sale(self, product_id, quantity, customer_name, user_id):
        """Record a sale"""
        product = self.get_product_by_id(product_id)
        if not product or product[7] < quantity:
            return None
        
        unit_price = product[6]
        total_price = unit_price * quantity
        
        cursor = self.connection.cursor()
        cursor.execute("""
            INSERT INTO Sales (product_id, quantity, unit_price, total_price, customer_name, user_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (product_id, quantity, unit_price, total_price, customer_name, user_id))
        
        cursor.execute("UPDATE Products SET quantity = quantity - ? WHERE id = ?", (quantity, product_id))
        cursor.execute("""
            INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
            VALUES (?, 'OUT', ?, ?, ?)
        """, (product_id, quantity, f'Sale to {customer_name}', user_id))
        
        self.connection.commit()
        return total_price
    
    def get_all_sales(self, limit=100):
        """Get all sales"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT s.id, p.name, s.quantity, s.unit_price, s.total_price, s.customer_name, u.username, s.sale_date
            FROM Sales s
            JOIN Products p ON s.product_id = p.id
            JOIN Users u ON s.user_id = u.id
            ORDER BY s.sale_date DESC
            LIMIT ?
        """, (limit,))
        return cursor.fetchall()
    
    def get_sales_by_date_range(self, start_date, end_date):
        """Get sales within date range"""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT s.id, p.name, s.quantity, s.unit_price, s.total_price, s.customer_name, u.username, s.sale_date
            FROM Sales s
            JOIN Products p ON s.product_id = p.id
            JOIN Users u ON s.user_id = u.id
            WHERE DATE(s.sale_date) BETWEEN DATE(?) AND DATE(?)
            ORDER BY s.sale_date DESC
        """, (start_date, end_date))
        return cursor.fetchall()
    
    def get_total_sales_revenue(self):
        """Get total sales revenue"""
        cursor = self.connection.cursor()
        cursor.execute("SELECT COALESCE(SUM(total_price), 0) FROM Sales")
        return cursor.fetchone()[0]
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        cursor = self.connection.cursor()
        
        # Total products
        cursor.execute("SELECT COUNT(*) FROM Products")
        total_products = cursor.fetchone()[0]
        
        # Total stock value
        cursor.execute("SELECT COALESCE(SUM(price * quantity), 0) FROM Products")
        total_stock_value = cursor.fetchone()[0]
        
        # Low stock products count
        cursor.execute("SELECT COUNT(*) FROM Products WHERE quantity <= reorder_level")
        low_stock_count = cursor.fetchone()[0]
        
        # Total sales today
        cursor.execute("""
            SELECT COALESCE(SUM(total_price), 0) 
            FROM Sales 
            WHERE DATE(sale_date) = DATE('now')
        """)
        today_sales = cursor.fetchone()[0]
        
        # Total sales this month
        cursor.execute("""
            SELECT COALESCE(SUM(total_price), 0) 
            FROM Sales 
            WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')
        """)
        month_sales = cursor.fetchone()[0]
        
        return {
            'total_products': total_products,
            'total_stock_value': total_stock_value,
            'low_stock_count': low_stock_count,
            'today_sales': today_sales,
            'month_sales': month_sales
        }
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
