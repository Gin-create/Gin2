import sqlite3
import os

# 检查指定数据库文件中的表
def check_db(db_file):
    print(f"\n=== 检查 {db_file} ===")
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # 查询所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if tables:
            print(f"{db_file}中的所有表：")
            for table in tables:
                print(f"- {table[0]}")
                
                # 如果是与爬虫相关的表，查看其结构
                if 'crawl' in table[0].lower() or 'content' in table[0].lower():
                    print(f"  {table[0]}表结构：")
                    cursor.execute(f"PRAGMA table_info({table[0]})")
                    columns = cursor.fetchall()
                    for column in columns:
                        print(f"    列名: {column[1]}, 类型: {column[2]}")
                    
                    # 查看表中的数据
                    cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                    count = cursor.fetchone()[0]
                    print(f"    表中数据行数: {count}")
                    
                    if count > 0:
                        print(f"    前3条数据预览：")
                        cursor.execute(f"SELECT * FROM {table[0]} LIMIT 3")
                        rows = cursor.fetchall()
                        for i, row in enumerate(rows, 1):
                            print(f"    第{i}条: {row}")
        else:
            print(f"{db_file}中没有表")
            
    except sqlite3.Error as e:
        print(f"数据库错误：{e}")
    finally:
        conn.close()

# 检查所有.db文件
print("检查当前目录下的所有数据库文件：")
for file in os.listdir('.'):
    if file.endswith('.db'):
        check_db(file)