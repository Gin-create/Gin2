import sqlite3
import re

# 连接到数据库
db_path = 'data/liaowang.db'

print("查询关于母亲的深度采集内容...")
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查询标题包含母亲或妈妈的内容
    query = """
    SELECT id, title, content 
    FROM crawl_content 
    WHERE title LIKE '%母亲%' OR title LIKE '%妈妈%'
    ORDER BY id DESC
    LIMIT 3
    """
    
    cursor.execute(query)
    results = cursor.fetchall()
    
    if results:
        print(f"\n找到 {len(results)} 条关于母亲的深度采集内容：")
        print("=" * 80)
        
        for idx, row in enumerate(results, 1):
            print(f"\n{'='*20} 内容 {idx} {'='*20}")
            print(f"ID: {row[0]}")
            print(f"标题: {row[1]}")
            print("\n内容摘要：")
            
            # 清理内容
            content = row[2]
            # 去除HTML标签
            clean_content = re.sub('<[^<]+?>', '', content)
            # 去除多余空白
            clean_content = ' '.join(clean_content.split())
            
            # 显示内容（最多500个字符）
            if len(clean_content) > 500:
                print(clean_content[:500] + "...")
                print(f"\n完整内容长度: {len(clean_content)} 字符")
            else:
                print(clean_content)
            
        print(f"\n{'='*80}")
        print("查询完成")
    else:
        print("未找到关于母亲的深度采集内容")
    
    # 关闭连接
    conn.close()
    
except sqlite3.Error as e:
    print(f"数据库错误: {e}")
