import sqlite3

# 检查数据库表结构
conn = sqlite3.connect('d:/test_code/charles-api-recorder/backend/charles_recorder.db')
cursor = conn.cursor()

# 获取所有表名
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("数据库中的表:")
for table in tables:
    print(f"  - {table[0]}")

# 检查har_files表结构
print("\nhar_files表结构:")
cursor.execute("PRAGMA table_info(har_files);")
columns = cursor.fetchall()
for column in columns:
    print(f"  - {column[1]}: {column[2]}")

# 关闭连接
conn.close()
