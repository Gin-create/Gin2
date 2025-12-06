import sqlite3

# 连接数据库
conn = sqlite3.connect('data.db')
cursor = conn.cursor()

try:
    # 检查crawl_content表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='crawl_content'")
    tables = cursor.fetchall()
    
    if tables:
        print("crawl_content表存在")
        
        # 查看表结构
        print("\n表结构：")
        cursor.execute("PRAGMA table_info(crawl_content)")
        columns = cursor.fetchall()
        for column in columns:
            print(f"列名: {column[1]}, 类型: {column[2]}")
        
        # 查询采集内容
        print("\n深度采集到的内容：")
        cursor.execute("SELECT id, title, url, domain, crawled_at, status FROM crawl_content ORDER BY crawled_at DESC")
        rows = cursor.fetchall()
        
        if rows:
            print(f"共发现 {len(rows)} 条采集内容：")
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
            print("暂无采集内容")
    else:
        print("crawl_content表不存在")
        # 检查所有表
        print("\n数据库中存在的表：")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        all_tables = cursor.fetchall()
        for table in all_tables:
            print(f"- {table[0]}")
            
finally:
    # 关闭连接
    conn.close()