import sqlite3

# 连接到数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询深度采集内容（前5条）
cursor.execute('SELECT id, title, url, domain, crawled_at, status FROM crawl_content ORDER BY crawled_at DESC LIMIT 5')
rows = cursor.fetchall()

print('当前深度采集内容（前5条）：')
for row in rows:
    print(row)

# 关闭连接
conn.close()