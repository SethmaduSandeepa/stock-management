import pyodbc

# First, connect to master as admin
conn_string = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=master;Trusted_Connection=yes;TrustServerCertificate=yes;Encrypt=no;'
conn = pyodbc.connect(conn_string)
cursor = conn.cursor()

# Drop existing user and login if they exist
try:
    cursor.execute('DROP USER stock_user')
    print('Dropped existing user')
except:
    pass

try:
    cursor.execute("DROP LOGIN stock_user")
    print('Dropped existing login')
except:
    pass

# Create login
try:
    cursor.execute("CREATE LOGIN stock_user WITH PASSWORD = 'StockPass123!@#'")
    conn.commit()
    print('✓ Login created')
except Exception as e:
    print(f'Error creating login: {e}')

cursor.close()
conn.close()

# Now create user in the database
conn_string = 'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost;DATABASE=master;Trusted_Connection=yes;TrustServerCertificate=yes;Encrypt=no;'
conn = pyodbc.connect(conn_string)
cursor = conn.cursor()

try:
    cursor.execute('USE StockManagementDB')
    cursor.execute('CREATE USER stock_user FOR LOGIN stock_user')
    conn.commit()
    print('✓ User created in database')
except Exception as e:
    print(f'Error creating user: {e}')

try:
    cursor.execute('ALTER ROLE db_owner ADD MEMBER stock_user')
    conn.commit()
    print('✓ User granted db_owner role')
except Exception as e:
    print(f'Error granting role: {e}')

cursor.close()
conn.close()

print('\n✓ SQL Server setup complete!')
print('Credentials: stock_user / StockPass123!@#')
