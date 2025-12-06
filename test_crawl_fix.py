#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json

# 创建会话对象
session = requests.Session()

# 登录函数
def login():
    print("登录系统...")
    login_url = "http://localhost:5000/login"
    login_data = {
        "username": "admin",  # 默认用户名
        "password": "admin888"  # 默认密码（从数据库初始化文件中找到）
    }
    
    try:
        # 使用表单数据提交（application/x-www-form-urlencoded），而不是JSON
        response = session.post(login_url, data=login_data, allow_redirects=True)
        if response.status_code == 200 or response.url.endswith('/dashboard'):
            print("登录成功")
            return True
        else:
            print(f"登录失败，状态码: {response.status_code}")
            print(f"登录后URL: {response.url}")
            print(f"响应内容: {response.text[:500]}...")  # 只显示前500个字符
            return False
    except Exception as e:
        print(f"登录出错: {str(e)}")
        return False

# 测试单条采集功能
def test_crawl_single():
    print("\n测试单条采集功能...")
    url = "http://localhost:5000/api/crawl_single"
    headers = {"Content-Type": "application/json"}
    
    # 使用一个存在的数据ID进行测试
    data = {"id": 40}
    
    try:
        response = session.post(url, headers=headers, json=data)
        result = response.json()
        
        if response.status_code == 200:
            print("单条采集测试成功:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return True
        else:
            print(f"单条采集测试失败，状态码: {response.status_code}")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return False
    except Exception as e:
        print(f"单条采集测试出错: {str(e)}")
        return False

# 测试批量采集功能
def test_crawl_batch():
    print("\n测试批量采集功能...")
    url = "http://localhost:5000/api/crawl_batch"
    headers = {"Content-Type": "application/json"}
    
    # 使用存在的数据ID进行测试
    data = {"ids": [40, 41]}
    
    try:
        response = session.post(url, headers=headers, json=data)
        result = response.json()
        
        if response.status_code == 200:
            print("批量采集测试成功:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return True
        else:
            print(f"批量采集测试失败，状态码: {response.status_code}")
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return False
    except Exception as e:
        print(f"批量采集测试出错: {str(e)}")
        return False

if __name__ == "__main__":
    if login():
        test_crawl_single()
        # 批量采集测试暂时注释掉，因为输出可能被截断
        # test_crawl_batch()
    else:
        print("登录失败，无法进行测试")