import requests
import json
from bs4 import BeautifulSoup

# 测试修复后的嗅探功能

def test_sniff_function():
    # 测试URL
    url_to_sniff = "https://www.baidu.com"
    
    # 服务器地址
    base_url = "http://127.0.0.1:5000"
    
    # 创建会话
    session = requests.Session()
    
    try:
        # 1. 获取登录页面，获取CSRF令牌
        login_page = session.get(f"{base_url}/login")
        soup = BeautifulSoup(login_page.text, 'html.parser')
        
        # 查找CSRF令牌
        csrf_token = None
        for input_tag in soup.find_all('input'):
            if input_tag.get('name') == 'csrf_token':
                csrf_token = input_tag.get('value')
                break
        
        print(f"获取到CSRF令牌: {csrf_token}")
        
        # 2. 登录
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        # 如果找到CSRF令牌，添加到登录数据中
        if csrf_token:
            login_data['csrf_token'] = csrf_token
        
        login_response = session.post(f"{base_url}/login", data=login_data)
        print(f"登录状态码: {login_response.status_code}")
        
        # 3. 检查是否成功登录（重定向到/backend）
        if login_response.history and login_response.history[0].status_code == 302:
            print("登录成功！")
            
            # 4. 调用嗅探API
            sniff_data = {
                "url": url_to_sniff,
                "csrf_token": csrf_token or "test"
            }
            
            sniff_response = session.post(f"{base_url}/api/sniff", json=sniff_data)
            print(f"\n嗅探API状态码: {sniff_response.status_code}")
            print(f"嗅探API响应: {sniff_response.text}")
            
            if sniff_response.status_code == 200:
                sniff_result = sniff_response.json()
                print("\n嗅探成功！")
                print(f"标题XPath: {sniff_result.get('title_xpath')}")
                print(f"内容XPath: {sniff_result.get('content_xpath')}")
                return True
            else:
                print("\n嗅探失败！")
                return False
        else:
            print("登录失败！")
            print(f"登录响应: {login_response.text}")
            return False
            
    except Exception as e:
        print(f"测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始测试嗅探功能...")
    success = test_sniff_function()
    print(f"\n测试{'成功' if success else '失败'}")
