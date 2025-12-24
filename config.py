import os

class Config:
    # SQL Server Connection Settings
    # Option 1: Windows Authentication (Recommended for local development)
    # SERVER = 'localhost'  # or '.\SQLEXPRESS' or 'YOUR_SERVER_NAME\INSTANCE'
    SERVER = 'localhost'  # Default SQL Server instance
    DATABASE = 'StockManagementDB'
    USERNAME = ''  # Leave empty for Windows Authentication
    PASSWORD = ''  # Leave empty for Windows Authentication
    DRIVER = '{ODBC Driver 17 for SQL Server}'  # or '{SQL Server}' if Driver 17 not installed
    
    # Option 2: SQL Server Authentication
    # Uncomment and configure if using SQL Server Authentication
    # USERNAME = 'sa'
    # PASSWORD = 'YourPassword'
    
    # Application Settings
    APP_NAME = "Stock Management System"
    APP_VERSION = "1.0.0"
    
    # Stock Settings
    LOW_STOCK_THRESHOLD = 10  # Alert when stock falls below this level
    
    @staticmethod
    def get_connection_string():
        """Generate SQL Server connection string"""
        if Config.USERNAME and Config.PASSWORD:
            # SQL Server Authentication
            return (
                f"DRIVER={Config.DRIVER};"
                f"SERVER={Config.SERVER};"
                f"DATABASE={Config.DATABASE};"
                f"UID={Config.USERNAME};"
                f"PWD={Config.PASSWORD};"
                f"TrustServerCertificate=yes;"
                f"Encrypt=no;"
            )
        else:
            # Windows Authentication
            return (
                f"DRIVER={Config.DRIVER};"
                f"SERVER={Config.SERVER};"
                f"DATABASE={Config.DATABASE};"
                f"Trusted_Connection=yes;"
                f"TrustServerCertificate=yes;"
                f"Encrypt=no;"
            )