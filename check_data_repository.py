import sqlite3

# 连接到数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询数据仓库内容（前5条）
cursor.execute('SELECT id, keyword, content, source, created_at, status FROM data_repository ORDER BY created_at DESC LIMIT 5')
rows = cursor.fetchall()

print('当前数据仓库内容（前5条）：')
for row in rows:
    print(row)

# 关闭连接
conn.close()