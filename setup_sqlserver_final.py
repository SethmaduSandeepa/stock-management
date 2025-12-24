import pyodbc

# Connect to master
conn_string = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=master;Trusted_Connection=yes;TrustServerCertificate=yes;Encrypt=no;'
conn = pyodbc.connect(conn_string)
conn.autocommit = True
cursor = conn.cursor()

# Create database
try:
    cursor.execute('CREATE DATABASE StockManagementDB')
    print('✓ Database created')
except Exception as e:
    if 'already exists' in str(e).lower():
        print('Database already exists')
    else:
        print(f'Error: {e}')

# Create login
try:
    cursor.execute("CREATE LOGIN stock_user WITH PASSWORD = 'StockPass123!@#'")
    print('✓ Login created')
except Exception as e:
    print('Login already exists')

cursor.close()
conn.close()

# Now create user in database
conn_string = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=StockManagementDB;Trusted_Connection=yes;TrustServerCertificate=yes;Encrypt=no;'
conn = pyodbc.connect(conn_string)
cursor = conn.cursor()

try:
    cursor.execute('CREATE USER stock_user FOR LOGIN stock_user')
    conn.commit()
    print('✓ User created')
except Exception as e:
    print('User already exists')

try:
    cursor.execute('ALTER ROLE db_owner ADD MEMBER stock_user')
    conn.commit()
    print('✓ User has db_owner role')
except Exception as e:
    print('Role assignment error')

cursor.close()
conn.close()

print('\n✅ SQL Server is ready!')
print('Server: localhost')
print('Database: StockManagementDB')
print('User: stock_user')
print('Password: StockPass123!@#')
