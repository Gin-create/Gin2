import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_login():
    print("===== 登录功能测试 =====")
    
    # 创建会话对象
    session = requests.Session()
    
    # 1. 发送GET请求获取登录页面
    print("\n1. 发送GET请求获取登录页面:")
    get_response = session.get(f'{BASE_URL}/login')
    print(f"状态码: {get_response.status_code}")
    print(f"响应头: {get_response.headers}")
    print(f"初始Cookie: {session.cookies}")
    
    # 2. 发送POST请求登录
    print("\n2. 发送POST请求登录:")
    login_data = {
        'username': 'admin',
        'password': 'password123'
    }
    
    login_response = session.post(f'{BASE_URL}/login', data=login_data, allow_redirects=True)
    print(f"登录状态码: {login_response.status_code}")
    print(f"响应头: {login_response.headers}")
    print(f"登录后Cookie: {session.cookies}")
    print(f"Cookie数量: {len(session.cookies)}")
    
    for cookie in session.cookies:
        print(f"  - Cookie名称: {cookie.name}, 值: {cookie.value}, 路径: {cookie.path}")
    
    # 3. 尝试访问受保护的API
    print("\n3. 尝试访问受保护的API:")
    api_response = session.get(f'{BASE_URL}/api/rule_management')
    print(f"API状态码: {api_response.status_code}")
    print(f"API响应: {json.dumps(api_response.json(), ensure_ascii=False, indent=2)}")
    
    # 4. 尝试直接访问dashboard页面
    print("\n4. 尝试直接访问dashboard页面:")
    dashboard_response = session.get(f'{BASE_URL}/dashboard')
    print(f"Dashboard状态码: {dashboard_response.status_code}")
    print(f"是否包含'欢迎'字样: {'欢迎' in dashboard_response.text}")
    
    print("\n===== 登录功能测试完成 =====")

if __name__ == "__main__":
    test_login()
