#!/usr/bin/env python
"""Add demo data to the stock management app for testing"""
from database import Database
from datetime import datetime, timedelta

def add_demo_data():
    db = Database()
    
    try:
        print("Adding demo products...")
        
        # Add demo products
        demo_products = [
            ('PROD001', '5901234123457', 'Laptop Dell XPS', 'Electronics', 'High-performance laptop', 150000, 5, 10),
            ('PROD002', '5901234123458', 'Wireless Mouse', 'Electronics', 'USB wireless mouse', 2500, 45, 20),
            ('PROD003', '5901234123459', 'USB-C Cable', 'Accessories', '2m USB-C charging cable', 800, 120, 50),
            ('PROD004', '5901234123460', 'Monitor LG 27"', 'Electronics', '27 inch 4K monitor', 45000, 3, 5),
            ('PROD005', '5901234123461', 'Mechanical Keyboard', 'Electronics', 'RGB mechanical keyboard', 8500, 15, 8),
            ('PROD006', '5901234123462', 'Webcam HD 1080p', 'Electronics', 'USB HD webcam', 5000, 8, 10),
            ('PROD007', '5901234123463', 'Phone Case', 'Accessories', 'Universal phone case', 1200, 200, 100),
            ('PROD008', '5901234123464', 'Screen Protector', 'Accessories', 'Glass screen protector', 600, 300, 150),
        ]
        
        for code, barcode, name, category, desc, price, qty, reorder in demo_products:
            db.add_product(code, barcode, name, category, desc, price, qty, reorder)
            print(f'✓ Added: {name}')
        
        print(f'\n✓ {len(demo_products)} demo products added successfully!')
        
        # Check stats
        stats = db.get_dashboard_stats()
        print(f'\n📊 Dashboard Summary:')
        print(f'  Total Products: {stats["total_products"]}')
        print(f'  Total Stock Value: LKR {stats["total_stock_value"]:,.2f}')
        print(f'  Low Stock Items: {stats["low_stock_count"]}')
        
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == '__main__':
    print('Stock Management App - Demo Data Generator')
    print('=' * 50)
    add_demo_data()
    print('\nDemo data loaded! Launch the app to see the data in action.')
