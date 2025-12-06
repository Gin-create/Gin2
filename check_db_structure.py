import sqlite3

# 连接数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

print("数据库中的所有表：")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for table in tables:
    print(f"- {table[0]}")
    
    # 查看表结构
    print("  表结构：")
    cursor.execute(f"PRAGMA table_info({table[0]});")
    columns = cursor.fetchall()
    for column in columns:
        print(f"  - {column[1]} ({column[2]})")
    
    # 查看前3条数据
    print("  示例数据（前3条）：")
    try:
        cursor.execute(f"SELECT * FROM {table[0]} LIMIT 3;")
        rows = cursor.fetchall()
        for row in rows:
            print(f"  - {row}")
    except Exception as e:
        print(f"  无法获取数据：{e}")
    print()

# 关闭连接
conn.close()