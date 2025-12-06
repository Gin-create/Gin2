import requests
import json

# 登录URL和API URL
login_url = 'http://localhost:5000/login'
sniff_url = 'http://localhost:5000/api/sniff'

# 创建会话对象（用于保持登录状态）
session = requests.Session()

# 登录凭证（从登录页面获取的默认密码）
login_data = {
    'username': 'admin',
    'password': 'admin888'
}

print("正在登录系统...")
# 发送登录请求（使用表单数据）
login_response = session.post(login_url, data=login_data, allow_redirects=True)

print(f"登录请求状态码: {login_response.status_code}")
print(f"登录请求URL: {login_response.url}")
print(f"登录请求Cookies: {session.cookies}")
print(f"登录请求响应头: {login_response.headers}")

if 'user_id' in session.cookies or login_response.url.endswith('/dashboard'):
    print("登录成功！")
    
    # 测试智能内容分析
    test_url = 'https://www.example.com'
    print(f"\n正在嗅探URL: {test_url}")
    sniff_data = {'url': test_url}
    sniff_response = session.post(sniff_url, json=sniff_data)
    
    print(f"请求状态码: {sniff_response.status_code}")
    if sniff_response.status_code == 200:
        print(f"响应内容: {sniff_response.text}")
    else:
        print(f"响应内容: {sniff_response.text}")
else:
    print(f"登录失败，状态码: {login_response.status_code}")
    print(f"响应内容: {login_response.text}")