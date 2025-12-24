import pyodbc
from config import Config
from datetime import datetime
import hashlib

class Database:
    def __init__(self):
        self.connection = None
        self.connect()
        self.create_tables()
        self.create_default_admin()
    
    def connect(self):
        """Connect to SQL Server"""
        try:
            connection_string = Config.get_connection_string()
            print(f"Connecting to SQL Server: {Config.SERVER}\\{Config.DATABASE}")
            self.connection = pyodbc.connect(connection_string)
            cursor = self.connection.cursor()
            cursor.execute("SET ANSI_NULLS ON")
            cursor.execute("SET QUOTED_IDENTIFIER ON")
            cursor.close()
            print("✓ Connected to SQL Server successfully!")
        except pyodbc.Error as e:
            print(f"✗ Error connecting to SQL Server: {e}")
            raise
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        cursor = self.connection.cursor()
        try:
            # Create tables only if they don't exist - preserve existing data
            cursor.execute("""
            IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Users')
            CREATE TABLE Users (
                id INT IDENTITY(1,1) PRIMARY KEY,
                username NVARCHAR(50) UNIQUE NOT NULL,
                email NVARCHAR(100) UNIQUE NOT NULL,
                password_hash NVARCHAR(255) NOT NULL,
                role NVARCHAR(20) DEFAULT 'admin',
                created_at DATETIME DEFAULT GETDATE()
            )
            """)
            
            cursor.execute("""
            IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Products')
            CREATE TABLE Products (
                id INT IDENTITY(1,1) PRIMARY KEY,
                product_code NVARCHAR(50) UNIQUE NOT NULL,
                barcode NVARCHAR(100),
                name NVARCHAR(200) NOT NULL,
                category NVARCHAR(100) NOT NULL,
                description NVARCHAR(MAX),
                price DECIMAL(10,2) NOT NULL,
                quantity INT DEFAULT 0,
                reorder_level INT DEFAULT 10,
                created_at DATETIME DEFAULT GETDATE(),
                updated_at DATETIME DEFAULT GETDATE()
            )
            """)
            
            cursor.execute("""
            IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'StockMovements')
            CREATE TABLE StockMovements (
                id INT IDENTITY(1,1) PRIMARY KEY,
                product_id INT FOREIGN KEY REFERENCES Products(id),
                movement_type NVARCHAR(10) NOT NULL,
                quantity INT NOT NULL,
                reason NVARCHAR(255),
                user_id INT FOREIGN KEY REFERENCES Users(id),
                created_at DATETIME DEFAULT GETDATE()
            )
            """)
            
            cursor.execute("""
            IF NOT EXISTS (SELECT * FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = 'Sales')
            CREATE TABLE Sales (
                id INT IDENTITY(1,1) PRIMARY KEY,
                product_id INT FOREIGN KEY REFERENCES Products(id),
                quantity INT NOT NULL,
                unit_price DECIMAL(10,2) NOT NULL,
                total_price DECIMAL(10,2) NOT NULL,
                customer_name NVARCHAR(200),
                user_id INT FOREIGN KEY REFERENCES Users(id),
                sale_date DATETIME DEFAULT GETDATE()
            )
            """)
            
            self.connection.commit()
            print("✓ Database tables created/verified successfully!")
        except pyodbc.Error as e:
            print(f"✗ Error creating tables: {e}")
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def create_default_admin(self):
        """Create default admin user if not exists"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Users WHERE username = 'admin'")
            password_hash = hashlib.sha256('s@1234'.encode()).hexdigest()
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO Users (username, email, password_hash, role)
                    VALUES (?, ?, ?, ?)
                """, ('admin', 'admin@shop.com', password_hash, 'admin'))
                self.connection.commit()
                print("✓ Default admin user created (username: admin, password: s@1234)")
            else:
                cursor.execute("""
                    UPDATE Users SET password_hash = ? WHERE username = 'admin'
                """, (password_hash,))
                self.connection.commit()
                print("✓ Admin password updated to: s@1234")
        except pyodbc.Error as e:
            print(f"✗ Error with admin user: {e}")
            self.connection.rollback()
        finally:
            cursor.close()
    
    def verify_user(self, username, password):
        """Verify user credentials"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor = self.connection.cursor()
        try:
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
        finally:
            cursor.close()
    
    def add_product(self, product_code, barcode, name, category, description, price, quantity, reorder_level):
        """Add new product"""
        cursor = self.connection.cursor()
        try:
            # Check if product code already exists
            cursor.execute("SELECT id FROM Products WHERE product_code = ?", (product_code,))
            if cursor.fetchone():
                raise ValueError(f"Product code '{product_code}' already exists")
            
            cursor.execute("""
                INSERT INTO Products (product_code, barcode, name, category, description, price, quantity, reorder_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (product_code, barcode, name, category, description, price, quantity, reorder_level))
            self.connection.commit()
            cursor.execute("SELECT @@IDENTITY as id")
            return cursor.fetchone()[0]
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def update_product(self, product_id, barcode, name, category, description, price, reorder_level):
        """Update existing product"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                UPDATE Products 
                SET barcode = ?, name = ?, category = ?, description = ?, price = ?, reorder_level = ?, updated_at = GETDATE()
                WHERE id = ?
            """, (barcode, name, category, description, price, reorder_level, product_id))
            self.connection.commit()
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def delete_product(self, product_id):
        """Delete product"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("DELETE FROM Products WHERE id = ?", (product_id,))
            self.connection.commit()
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def get_all_products(self):
        """Get all products"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
                FROM Products
                ORDER BY name
            """)
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def search_products(self, search_term):
        """Search products by name, category, or code"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
                FROM Products
                WHERE name LIKE ? OR category LIKE ? OR product_code LIKE ? OR barcode LIKE ?
                ORDER BY name
            """, (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def get_product_by_id(self, product_id):
        """Get product by ID"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
                FROM Products
                WHERE id = ?
            """, (product_id,))
            return cursor.fetchone()
        finally:
            cursor.close()
    
    def get_product_by_barcode(self, barcode):
        """Get product by barcode"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
                FROM Products
                WHERE barcode = ?
            """, (barcode,))
            return cursor.fetchone()
        finally:
            cursor.close()
    
    def get_product_by_code(self, product_code):
        """Get product by code"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT id, product_code, barcode, name, category, description, price, quantity, reorder_level, created_at
                FROM Products
                WHERE product_code = ?
            """, (product_code,))
            return cursor.fetchone()
        finally:
            cursor.close()
    
    def add_stock(self, product_id, quantity, reason, user_id):
        """Add stock"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("UPDATE Products SET quantity = quantity + ?, updated_at = GETDATE() WHERE id = ?", (quantity, product_id))
            cursor.execute("""
                INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
                VALUES (?, 'IN', ?, ?, ?)
            """, (product_id, quantity, reason, user_id))
            self.connection.commit()
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def remove_stock(self, product_id, quantity, reason, user_id):
        """Remove stock"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("UPDATE Products SET quantity = quantity - ?, updated_at = GETDATE() WHERE id = ?", (quantity, product_id))
            cursor.execute("""
                INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
                VALUES (?, 'OUT', ?, ?, ?)
            """, (product_id, quantity, reason, user_id))
            self.connection.commit()
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def record_stock_movement(self, product_id, movement_type, quantity, reason, user_id):
        """Record a stock movement"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, movement_type, quantity, reason, user_id))
            if movement_type == 'IN':
                cursor.execute("UPDATE Products SET quantity = quantity + ?, updated_at = GETDATE() WHERE id = ?", (quantity, product_id))
            else:
                cursor.execute("UPDATE Products SET quantity = quantity - ?, updated_at = GETDATE() WHERE id = ?", (quantity, product_id))
            self.connection.commit()
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def get_stock_movements(self, product_id=None, limit=100):
        """Get stock movements"""
        cursor = self.connection.cursor()
        try:
            if product_id:
                cursor.execute(f"""
                    SELECT TOP ({limit}) sm.id, sm.product_id, p.name, sm.movement_type, sm.quantity, sm.reason, u.username, sm.created_at
                    FROM StockMovements sm
                    JOIN Products p ON sm.product_id = p.id
                    LEFT JOIN Users u ON sm.user_id = u.id
                    WHERE sm.product_id = ?
                    ORDER BY sm.created_at DESC
                """, (product_id,))
            else:
                cursor.execute(f"""
                    SELECT TOP ({limit}) sm.id, sm.product_id, p.name, sm.movement_type, sm.quantity, sm.reason, u.username, sm.created_at
                    FROM StockMovements sm
                    JOIN Products p ON sm.product_id = p.id
                    LEFT JOIN Users u ON sm.user_id = u.id
                    ORDER BY sm.created_at DESC
                """)
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def record_sale(self, product_id, quantity, customer_name, user_id):
        """Record a sale"""
        product = self.get_product_by_id(product_id)
        if not product or product[7] < quantity:
            return None
        cursor = self.connection.cursor()
        try:
            unit_price = product[6]
            total_price = unit_price * quantity
            cursor.execute("""
                INSERT INTO Sales (product_id, quantity, unit_price, total_price, customer_name, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (product_id, quantity, unit_price, total_price, customer_name, user_id))
            cursor.execute("UPDATE Products SET quantity = quantity - ?, updated_at = GETDATE() WHERE id = ?", (quantity, product_id))
            cursor.execute("""
                INSERT INTO StockMovements (product_id, movement_type, quantity, reason, user_id)
                VALUES (?, 'OUT', ?, ?, ?)
            """, (product_id, quantity, f'Sale to {customer_name}', user_id))
            self.connection.commit()
            return total_price
        except pyodbc.Error as e:
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def get_all_sales(self, limit=100):
        """Get all sales"""
        cursor = self.connection.cursor()
        try:
            cursor.execute(f"""
                SELECT TOP ({limit}) s.id, p.name, s.quantity, s.unit_price, s.total_price, s.customer_name, u.username, s.sale_date
                FROM Sales s
                JOIN Products p ON s.product_id = p.id
                JOIN Users u ON s.user_id = u.id
                ORDER BY s.sale_date DESC
            """)
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def get_sales_by_date_range(self, start_date, end_date):
        """Get sales within date range"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT s.id, p.name, s.quantity, s.unit_price, s.total_price, s.customer_name, u.username, s.sale_date
                FROM Sales s
                JOIN Products p ON s.product_id = p.id
                JOIN Users u ON s.user_id = u.id
                WHERE CAST(s.sale_date AS DATE) BETWEEN ? AND ?
                ORDER BY s.sale_date DESC
            """, (start_date, end_date))
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def get_total_sales_revenue(self):
        """Get total sales revenue"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT ISNULL(SUM(total_price), 0) FROM Sales")
            return cursor.fetchone()[0]
        finally:
            cursor.close()
    
    def get_dashboard_stats(self):
        """Get dashboard statistics"""
        cursor = self.connection.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Products")
            total_products = cursor.fetchone()[0]
            cursor.execute("SELECT ISNULL(SUM(price * quantity), 0) FROM Products")
            total_stock_value = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM Products WHERE quantity <= reorder_level")
            low_stock_count = cursor.fetchone()[0]
            cursor.execute("SELECT ISNULL(SUM(total_price), 0) FROM Sales WHERE CAST(sale_date AS DATE) = CAST(GETDATE() AS DATE)")
            today_sales = cursor.fetchone()[0]
            cursor.execute("SELECT ISNULL(SUM(total_price), 0) FROM Sales WHERE YEAR(sale_date) = YEAR(GETDATE()) AND MONTH(sale_date) = MONTH(GETDATE())")
            month_sales = cursor.fetchone()[0]
            return {
                'total_products': total_products,
                'total_stock_value': total_stock_value,
                'low_stock_count': low_stock_count,
                'today_sales': today_sales,
                'month_sales': month_sales
            }
        finally:
            cursor.close()
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
