import requests
import json

# 创建会话
session = requests.Session()

# 登录
login_data = {'username': 'admin', 'password': 'admin888'}
login_response = session.post('http://127.0.0.1:5000/login', data=login_data, allow_redirects=True)

# 测试嗅探功能
test_url = 'baidu'
print(f"测试URL: {test_url}")

# 发送请求
sniff_response = session.post('http://127.0.0.1:5000/api/sniff', json={'url': test_url})

# 输出结果
print(f"状态码: {sniff_response.status_code}")
print(f"响应内容: {sniff_response.text}")

# 将响应保存到文件
with open('sniff_test_result.txt', 'w', encoding='utf-8') as f:
    f.write(f"测试URL: {test_url}\n")
    f.write(f"状态码: {sniff_response.status_code}\n")
    f.write(f"响应内容: {sniff_response.text}\n")

print("\n测试结果已保存到 sniff_test_result.txt 文件")
