import sqlite3

# 连接到数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 修改crawl_rules表，添加rule_name字段
try:
    cursor.execute('''
    ALTER TABLE crawl_rules 
    ADD COLUMN rule_name TEXT
    ''')
    print("成功添加rule_name字段到crawl_rules表")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("rule_name字段已存在")
    else:
        print(f"添加字段失败: {e}")

# 提交更改并关闭连接
conn.commit()
conn.close()