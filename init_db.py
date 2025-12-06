import sqlite3
import hashlib
import datetime

# 创建数据库连接
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 创建用户表
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT DEFAULT 'user',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

# 创建数据仓库表
cursor.execute('''
CREATE TABLE IF NOT EXISTS data_repository (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'pending'
)
''')

# 创建爬虫规则表
cursor.execute('''
CREATE TABLE IF NOT EXISTS crawl_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL,
    title_xpath TEXT NOT NULL,
    content_xpath TEXT NOT NULL,
    headers TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')

# 创建采集详细内容表
cursor.execute('''
CREATE TABLE IF NOT EXISTS crawl_content (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    repository_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    url TEXT NOT NULL,
    domain TEXT NOT NULL,
    crawled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL,
    FOREIGN KEY (repository_id) REFERENCES data_repository(id)
)
''')

# 创建默认管理员用户
admin_username = 'admin'
admin_password = 'admin888'
# 对密码进行MD5加密
hashed_password = hashlib.md5(admin_password.encode()).hexdigest()

# 检查是否已存在管理员用户
cursor.execute("SELECT * FROM users WHERE username = ?", (admin_username,))
admin_user = cursor.fetchone()

if not admin_user:
    cursor.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        (admin_username, hashed_password, 'admin')
    )
    print("默认管理员用户已创建: admin/admin888")
else:
    print("管理员用户已存在")

# 提交更改并关闭连接
conn.commit()
conn.close()

print("数据库初始化完成")