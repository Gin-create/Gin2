import sqlite3

# 连接数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询crawl_rules表结构
cursor.execute("PRAGMA table_info(crawl_rules)")
columns = cursor.fetchall()

print("crawl_rules表结构:")
print("-" * 50)
print(f"{'ID':<5} {'名称':<20} {'类型':<20} {'是否为主键':<10}")
print("-" * 50)
for column in columns:
    is_pk = "是" if column[5] == 1 else "否"
    print(f"{column[0]:<5} {column[1]:<20} {column[2]:<20} {is_pk:<10}")

# 查询表中的数据示例
print("\n\ncrawl_rules表数据示例:")
print("-" * 50)
cursor.execute("SELECT * FROM crawl_rules LIMIT 5")
data = cursor.fetchall()
if data:
    # 获取列名
    cursor.execute("PRAGMA table_info(crawl_rules)")
    column_names = [column[1] for column in cursor.fetchall()]
    print(" | ".join(column_names))
    print("-" * 50)
    for row in data:
        print(" | ".join(str(item) for item in row))
else:
    print("表中没有数据")

# 关闭连接
conn.close()
