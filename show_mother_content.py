import sqlite3
import sys

# 连接到数据库
db_path = 'data/liaowang.db'

print(f"正在连接数据库: {db_path}")
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查询关于母亲的深度采集内容
    query = """
    SELECT id, title, url, domain, crawled_at, status, content 
    FROM crawl_content 
    WHERE title LIKE ? OR title LIKE ? OR title LIKE ?
    OR content LIKE ? OR content LIKE ? OR content LIKE ?
    ORDER BY crawled_at DESC
    LIMIT 5
    """
    
    keywords = ['%母亲%', '%妈妈%', '%母爱%', '%母亲%', '%妈妈%', '%母爱%']
    
    cursor.execute(query, keywords)
    results = cursor.fetchall()
    
    if results:
        print(f"\n找到 {len(results)} 条关于母亲的深度采集内容：")
        print("=" * 100)
        for idx, row in enumerate(results, 1):
            print(f"\n内容 {idx}:")
            print(f"ID: {row[0]}")
            print(f"标题: {row[1]}")
            print(f"来源链接: {row[2]}")
            print(f"域名: {row[3]}")
            print(f"时间戳: {row[4]}")
            print(f"状态: {row[5]}")
            
            # 显示部分内容（去除HTML标签和多余空白）
            content = row[6]
            # 简单的HTML标签去除
            import re
            clean_content = re.sub('<[^<]+?>', '', content)
            # 去除多余空白
            clean_content = ' '.join(clean_content.split())
            
            if clean_content:
                print(f"内容摘要: {clean_content[:200]}...")
            else:
                print("内容: (暂无内容)")
            
            print("-" * 100)
    else:
        print("\n未找到关于母亲的深度采集内容")
        
    # 关闭连接
    conn.close()
    print("\n数据库连接已关闭")
    
except sqlite3.Error as e:
    print(f"数据库错误: {e}")
    sys.exit(1)
