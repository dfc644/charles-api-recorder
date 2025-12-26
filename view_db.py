#!/usr/bin/env python3
# 简单的数据库查看脚本，用于查看har_files表的内容

import sqlite3
import sys

# 数据库路径
DB_PATH = './backend/charles_recorder.db'

# 连接数据库
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print(f"🔍 连接到数据库: {DB_PATH}")
print()

# 查看所有表名
print("📋 数据库中的表:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for table in tables:
    print(f"  - {table[0]}")

print()

# 查看har_files表结构
print("📊 har_files表结构:")
cursor.execute("PRAGMA table_info(har_files);")
columns = cursor.fetchall()
for column in columns:
    print(f"  - {column[1]}: {column[2]}")

print()

# 查看har_files表数据
print("📝 har_files表数据:")
cursor.execute("SELECT * FROM har_files;")
rows = cursor.fetchall()
if not rows:
    print("  表中没有数据")
else:
    # 打印表头
    print(f"  {'ID':<5} {'文件名':<50} {'大小':<10} {'生成用例数':<10} {'创建时间':<20}")
    print("  " + "-" * 100)
    # 打印数据行
    for row in rows:
        print(f"  {row[0]:<5} {row[1]:<50} {row[2]:<10} {row[3]:<10} {row[4]:<20}")

print()

# 统计har_files表记录数
print("📈 统计信息:")
cursor.execute("SELECT COUNT(*) FROM har_files;")
count = cursor.fetchone()[0]
print(f"  已处理HAR文件总数: {count}")

# 关闭连接
conn.close()
print()
print("✅ 数据库查询完成")
