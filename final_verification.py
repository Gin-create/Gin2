import requests
import json

# 创建会话并登录
session = requests.Session()
login_response = session.post('http://127.0.0.1:5000/login', data={'username': 'admin', 'password': 'admin888'}, allow_redirects=True)

# 测试用户原始输入的"baidu"情况
print("=== 最终验证测试 ===")
print("测试用户原始输入: baidu")

# 发送嗅探请求
sniff_response = session.post('http://127.0.0.1:5000/api/sniff', json={'url': 'baidu'})

print(f"状态码: {sniff_response.status_code}")

if sniff_response.status_code == 200:
    result = sniff_response.json()
    if result.get('success'):
        print("✓ 嗅探成功!")
        print(f"输入URL: baidu")
        print(f"处理后的URL: {result['data'].get('url')}")
        print(f"获取的标题: {result['data'].get('title')}")
        print(f"域名: {result['data'].get('domain')}")
        print("\n🎉 Bug修复成功! 用户现在可以输入'baidu'这样的简短域名进行嗅探了。")
    else:
        print(f"✗ 嗅探失败: {result.get('error')}")
else:
    print(f"✗ 请求失败: {sniff_response.json().get('error')}")

print("\n=== 验证结束 ===")
