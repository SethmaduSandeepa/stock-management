#!/usr/bin/env python
from database import Database

try:
    db = Database()
    
    # Check products
    products = db.get_all_products()
    print(f'Products in database: {len(products)}')
    if products:
        for p in products[:3]:
            print(f'  - {p[3]} (Qty: {p[7]}, Price: LKR {p[6]:,.2f})')
    else:
        print('  (No products yet - add some from the Product Management module)')
    
    # Check sales
    sales = db.get_all_sales(limit=5)
    print(f'\nSales in database: {len(sales)}')
    
    # Check dashboard stats
    stats = db.get_dashboard_stats()
    print(f'\nDashboard Stats:')
    print(f'  Total Products: {stats["total_products"]}')
    print(f'  Total Stock Value: LKR {stats["total_stock_value"]:,.2f}')
    print(f'  Low Stock Items: {stats["low_stock_count"]}')
    print(f'  Today Sales: LKR {stats["today_sales"]:,.2f}')
    
    db.close()
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
