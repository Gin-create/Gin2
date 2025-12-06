#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3

# 连接到数据库
conn = sqlite3.connect('data/liaowang.db')
cursor = conn.cursor()

# 查询数据仓库中的数据
print('数据仓库中的数据:')
print('-' * 50)

try:
    cursor.execute('SELECT id, keyword FROM data_repository LIMIT 10')
    rows = cursor.fetchall()
    
    if rows:
        for row in rows:
            print(f'ID: {row[0]}, 关键词: {row[1]}')
    else:
        print('数据仓库中没有数据')
        
    # 查询crawl_content表中的数据
    print('\ncrawl_content表中的数据:')
    print('-' * 50)
    cursor.execute('SELECT id, repository_id FROM crawl_content LIMIT 10')
    content_rows = cursor.fetchall()
    
    if content_rows:
        for row in content_rows:
            print(f'ID: {row[0]}, repository_id: {row[1]}')
    else:
        print('crawl_content表中没有数据')
        
except sqlite3.Error as e:
    print(f'查询出错: {e}')

# 关闭连接
conn.close()