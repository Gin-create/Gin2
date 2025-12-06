import sqlite3

# 连接数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询当前深度采集的内容（前5条）
cursor.execute('''
    SELECT id, title, url, domain, content 
    FROM crawl_content 
    WHERE status = 'success' 
    ORDER BY crawled_at DESC 
    LIMIT 5
''')

rows = cursor.fetchall()

# 显示结果
print('当前深度采集的内容（前5条）：')
print('=' * 100)
for row in rows:
    print(f'ID: {row[0]}')
    print(f'标题: {row[1]}')
    print(f'URL: {row[2]}')
    print(f'域名: {row[3]}')
    print(f'内容预览: {row[4][:200]}...')  # 只显示前200个字符作为预览
    print('-' * 100)

# 查询总数
cursor.execute('SELECT COUNT(*) FROM crawl_content WHERE status = "success"')
total = cursor.fetchone()[0]
print(f'\n总计成功采集内容: {total} 条')

# 关闭连接
conn.close()