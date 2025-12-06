import sqlite3
import os

# 检查data/liaowang.db数据库
db_path = 'data/liaowang.db'

if os.path.exists(db_path):
    print(f"数据库文件 {db_path} 存在")
    
    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 查询所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if tables:
            print(f"\n{db_path}中的所有表：")
            for table in tables:
                print(f"- {table[0]}")
                
                # 检查是否有crawl_content表
                if table[0] == 'crawl_content':
                    print(f"\n=== crawl_content表信息 ===")
                    
                    # 查看表结构
                    cursor.execute("PRAGMA table_info(crawl_content)")
                    columns = cursor.fetchall()
                    print("表结构：")
                    for column in columns:
                        print(f"  列名: {column[1]}, 类型: {column[2]}")
                    
                    # 查看表中的数据
                    cursor.execute("SELECT COUNT(*) FROM crawl_content")
                    count = cursor.fetchone()[0]
                    print(f"表中数据行数: {count}")
                    
                    if count > 0:
                        print(f"前10条采集内容：")
                        cursor.execute("SELECT id, title, url, domain, crawled_at, status FROM crawl_content ORDER BY crawled_at DESC LIMIT 10")
                        rows = cursor.fetchall()
                        print("-" * 80)
                        for i, row in enumerate(rows, 1):
                            print(f"序号: {i}")
                            print(f"ID: {row[0]}")
                            print(f"标题: {row[1]}")
                            print(f"URL: {row[2]}")
                            print(f"域名: {row[3]}")
                            print(f"采集时间: {row[4]}")
                            print(f"状态: {row[5]}")
                            print("-" * 80)
                    else:
                        print("crawl_content表中暂无数据")
                        
    except sqlite3.Error as e:
        print(f"数据库错误：{e}")
    finally:
        conn.close()
else:
    print(f"数据库文件 {db_path} 不存在")
    # 检查data目录
    if os.path.exists('data'):
        print("\ndata目录下的文件：")
        for file in os.listdir('data'):
            print(f"- {file}")
    else:
        print("data目录不存在")