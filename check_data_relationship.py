import sqlite3

# 连接到数据库
db_path = 'data/liaowang.db'

print(f"正在连接数据库: {db_path}")
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查看data_repository表结构
    print("\ndata_repository表结构:")
    cursor.execute('PRAGMA table_info(data_repository)')
    for col in cursor.fetchall():
        print(col)
    
    # 查看crawl_rules表结构
    print("\ncrawl_rules表结构:")
    cursor.execute('PRAGMA table_info(crawl_rules)')
    for col in cursor.fetchall():
        print(col)
    
    # 查看是否有rule_id字段
    cursor.execute('SELECT COUNT(*) FROM data_repository WHERE rule_id IS NOT NULL LIMIT 5')
    rule_count = cursor.fetchone()[0]
    print(f"\ndata_repository表中有 {rule_count} 条数据绑定了规则")
    
    # 查看规则名称字段
    cursor.execute('SELECT id, name, domain FROM crawl_rules LIMIT 5')
    rules = cursor.fetchall()
    print("\ncrawl_rules表中的规则示例:")
    for rule in rules:
        print(rule)
    
    conn.close()
    print("\n数据库连接已关闭")
    
except sqlite3.Error as e:
    print(f"数据库错误: {e}")
