import sqlite3

# 连接数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询用户表
try:
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    
    print("用户表数据:")
    for user in users:
        print(f"ID: {user[0]}, 用户名: {user[1]}, 密码: {user[2]}, 角色: {user[3]}")
        
except Exception as e:
    print(f"查询失败: {e}")

# 关闭连接
conn.close()