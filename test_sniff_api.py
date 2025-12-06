import requests
import json

# 1. 登录获取会话
login_url = 'http://127.0.0.1:5000/login'
sniff_url = 'http://127.0.0.1:5000/api/sniff'

# 登录数据
login_data = {
    'username': 'admin',
    'password': 'admin888'
}

# 创建会话对象来保持cookie
session = requests.Session()

print("=== 登录测试 ===")
login_response = session.post(login_url, data=login_data, allow_redirects=True)
print(f"登录状态码: {login_response.status_code}")
print(f"登录后URL: {login_response.url}")
print(f"会话Cookies: {session.cookies.get_dict()}")

# 2. 测试嗅探功能
print("\n=== 嗅探功能测试 ===")

# 测试用例: 主要测试我们关心的情况
test_urls = [
    'baidu',           # 不完整域名
    'baidu.com',       # 完整域名但无协议
    'https://baidu.com' # 完整URL
]

for test_url in test_urls:
    try:
        print(f"\n测试URL: {test_url}")
        sniff_response = session.post(sniff_url, json={'url': test_url})
        print(f"状态码: {sniff_response.status_code}")
        
        if sniff_response.status_code == 200:
            result = sniff_response.json()
            if result.get('success'):
                print(f"成功! 处理后的URL: {result['data'].get('url')}")
                print(f"标题: {result['data'].get('title', 'N/A')[:50]}...")
            else:
                print(f"失败: {result.get('error', '未知错误')}")
        else:
            error_data = sniff_response.json()
            print(f"失败: {error_data.get('error', '未知错误')}")
            
    except Exception as e:
        print(f"异常: {str(e)}")
        import traceback
        traceback.print_exc()

print("\n=== 测试结束 ===")
