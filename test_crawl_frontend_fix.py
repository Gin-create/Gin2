import requests
import json

def login():
    """登录并获取会话Cookie"""
    login_url = "http://localhost:5000/login"
    login_data = {
        "username": "admin",  # 数据库中存在的用户名
        "password": "admin"   # 常见的默认密码
    }
    
    session = requests.Session()
    response = session.post(login_url, data=login_data)
    
    if "dashboard" in response.text:
        print("登录成功！")
        return session
    else:
        print("登录失败！")
        return None

# 测试单条采集功能
def test_crawl_single(session):
    url = "http://localhost:5000/api/crawl_single"
    headers = {
        "Content-Type": "application/json"
    }
    data = {
        "id": 40  # 使用数据库中存在的ID
    }
    
    response = session.post(url, headers=headers, data=json.dumps(data))
    print("单条采集测试结果:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()
    return response.status_code == 200

# 测试批量采集功能
def test_crawl_batch(session):
    url = "http://localhost:5000/api/crawl_batch"
    headers = {
        "Content-Type": "application/json"
    }
    data = {
        "ids": [40, 41]  # 使用数据库中存在的ID
    }
    
    response = session.post(url, headers=headers, data=json.dumps(data))
    print("批量采集测试结果:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()
    return response.status_code == 200

# 运行测试
if __name__ == "__main__":
    print("开始测试采集功能...")
    session = login()
    
    if session:
        single_result = test_crawl_single(session)
        batch_result = test_crawl_batch(session)
        
        print("测试总结:")
        print(f"单条采集功能: {'正常' if single_result else '异常'}")
        print(f"批量采集功能: {'正常' if batch_result else '异常'}")
    
    print("测试完成！")