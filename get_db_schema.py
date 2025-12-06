import sqlite3
import sys

def get_table_schema(db_path):
    """获取数据库表结构信息"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表名
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("=" * 80)
        print(f"数据库文件: {db_path}")
        print(f"总表数: {len(tables)}")
        print("=" * 80)
        
        for table in tables:
            table_name = table[0]
            print(f"\n表名: {table_name}")
            print("-" * 50)
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            print("字段结构:")
            for col in columns:
                col_id, col_name, col_type, not_null, default_val, pk = col
                print(f"  {col_id}. {col_name} ({col_type})", end="")
                if not_null:
                    print(" NOT NULL", end="")
                if default_val is not None:
                    print(f" DEFAULT {default_val}", end="")
                if pk:
                    print(" PRIMARY KEY", end="")
                print()
            
            # 获取表的DDL
            cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            ddl = cursor.fetchone()
            if ddl and ddl[0]:
                print(f"\nDDL语句:")
                print(ddl[0])
            
            # 获取记录数
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n记录数: {count}")
            
            # 如果是深度采集相关的表，显示前几条记录
            if 'crawl' in table_name.lower() or 'content' in table_name.lower() or 'data' in table_name.lower():
                print("\n前5条记录示例:")
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
                rows = cursor.fetchall()
                for i, row in enumerate(rows):
                    print(f"  {i+1}. {row}")
        
        conn.close()
        
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    db_path = "data/liaowang.db"
    get_table_schema(db_path)