import sqlite3

# 连接到数据库
db_path = 'data/liaowang.db'

print(f"正在连接数据库: {db_path}")
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查看crawl_content表结构
    print("\ncrawl_content表结构:")
    cursor.execute('PRAGMA table_info(crawl_content)')
    columns = cursor.fetchall()
    for col in columns:
        print(col)
    
    # 查看表中的一些数据示例
    print("\n表中部分数据示例:")
    cursor.execute('SELECT * FROM crawl_content LIMIT 2')
    sample_data = cursor.fetchall()
    for row in sample_data:
        print(row)
        print(f"列数: {len(row)}")
    
    # 关闭连接
    conn.close()
    print("\n数据库连接已关闭")
    
except sqlite3.Error as e:
    print(f"数据库错误: {e}")
