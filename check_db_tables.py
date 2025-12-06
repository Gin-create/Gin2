import sqlite3

# 连接数据库
conn = sqlite3.connect('data.db')
cursor = conn.cursor()

try:
    # 查询所有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    if tables:
        print("data.db中的所有表：")
        for table in tables:
            print(f"- {table[0]}")
    else:
        print("数据库中没有表")
        
    # 检查是否有其他数据库文件
    import os
    print("\n当前目录下的数据库文件：")
    for file in os.listdir('.'):
        if file.endswith('.db'):
            print(f"- {file}")
            
except sqlite3.Error as e:
    print(f"数据库错误：{e}")
finally:
    conn.close()