from datetime import datetime

class User:
    def __init__(self, id, username, email, password_hash, role='admin'):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role

class Product:
    def __init__(self, id, product_code, name, category, description, price, quantity, reorder_level, created_at=None):
        self.id = id
        self.product_code = product_code
        self.name = name
        self.category = category
        self.description = description
        self.price = price
        self.quantity = quantity
        self.reorder_level = reorder_level
        self.created_at = created_at or datetime.now()

class StockMovement:
    def __init__(self, id, product_id, movement_type, quantity, reason, user_id, created_at=None):
        self.id = id
        self.product_id = product_id
        self.movement_type = movement_type  # 'IN' or 'OUT'
        self.quantity = quantity
        self.reason = reason
        self.user_id = user_id
        self.created_at = created_at or datetime.now()

class Sale:
    def __init__(self, id, product_id, quantity, unit_price, total_price, customer_name, user_id, sale_date=None):
        self.id = id
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.total_price = total_price
        self.customer_name = customer_name
        self.user_id = user_id
        self.sale_date = sale_date or datetime.now()