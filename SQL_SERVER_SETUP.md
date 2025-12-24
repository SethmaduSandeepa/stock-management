# SQL Server Setup Guide for Stock Management System

## Prerequisites

### 1. SQL Server Installation
- **SQL Server Express** (Free): Download from https://www.microsoft.com/en-us/sql-server/sql-server-editions-express
  - Instance Name: `SQLEXPRESS` (default)
  - or configure your instance name in `config.py`

### 2. ODBC Driver Installation
- **ODBC Driver 17 for SQL Server**: Download from https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
  - Required for pyodbc to connect to SQL Server

## Configuration

### Update `config.py` with your SQL Server details:

```python
# Option 1: Windows Authentication (Recommended)
SERVER = '.\\SQLEXPRESS'        # Your SQL Server instance
DATABASE = 'StockManagementDB'   # Database name
USERNAME = ''                     # Leave empty
PASSWORD = ''                     # Leave empty

# Option 2: SQL Server Authentication
# SERVER = 'localhost'
# DATABASE = 'StockManagementDB'
# USERNAME = 'sa'               # SQL Server login
# PASSWORD = 'YourPassword'     # SQL Server password
```

## Database Creation

The application will automatically:
1. ✓ Create the database (if using SQL Server Express)
2. ✓ Create all required tables:
   - Users (for login)
   - Products (product inventory)
   - StockMovements (stock tracking)
   - Sales (sales records)
3. ✓ Create default admin user:
   - Username: `admin`
   - Password: `s@1234`

## Running the Application

```bash
cd E:\stock-management-app
.\.venv\Scripts\python.exe main.py
```

## Troubleshooting

### Error: "Cannot open database"
**Solution**: 
- Ensure SQL Server is running
- Check server name and database name in `config.py`
- Verify ODBC Driver 17 is installed

### Error: "Login failed"
**Solution**:
- For Windows Auth: Verify your Windows user has SQL Server access
- For SQL Auth: Check username and password in `config.py`
- Verify the SQL Server service is running

### Error: "ODBC Driver 17 not found"
**Solution**:
- Install ODBC Driver 17 from: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- Restart the application after installation

### Error: "Access Denied"
**Solution**:
- Ensure database exists and user has permissions
- Run SQL Server Management Studio to verify
- Check that Trusted_Connection=yes is set for Windows Auth

## Verifying Connection

Test your connection by running:
```bash
.\.venv\Scripts\python.exe -c "from database import Database; db = Database()"
```

You should see:
```
Connecting to SQL Server: .\SQLEXPRESS\StockManagementDB
✓ Connected to SQL Server successfully!
✓ Database tables created/verified successfully!
✓ Default admin user created (username: admin, password: admin123)
```

## Backup

The `database_sqlite.py` file is a backup version using SQLite (no external database required). You can switch back by:
1. Copying `database_sqlite.py` to `database.py`
2. Removing `stock_management.db` (SQLite database file)

## Support

For SQL Server related issues:
- SQL Server Documentation: https://learn.microsoft.com/en-us/sql/
- ODBC Driver Issues: https://learn.microsoft.com/en-us/sql/connect/odbc/
