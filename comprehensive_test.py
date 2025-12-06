import requests
import json
import time

# 创建会话
session = requests.Session()

# 登录
print("=== 登录测试 ===")
login_data = {'username': 'admin', 'password': 'admin888'}
login_response = session.post('http://127.0.0.1:5000/login', data=login_data, allow_redirects=True)
print(f"登录状态码: {login_response.status_code}")
print(f"登录后URL: {login_response.url}")
print(f"会话Cookies: {session.cookies.get_dict()}")

# 等待1秒，确保登录完成
time.sleep(1)

# 测试嗅探功能
print("\n=== 综合嗅探功能测试 ===")

test_cases = [
    # 不完整域名测试
    ('baidu', 'https://baidu.com', '百度一下，你就知道'),
    ('google', 'https://google.com', 'Google'),
    ('github', 'https://github.com', 'GitHub'),
    
    # 完整域名但无协议测试
    ('baidu.com', 'https://baidu.com', '百度一下，你就知道'),
    ('google.com', 'https://google.com', 'Google'),
    ('github.com', 'https://github.com', 'GitHub'),
    
    # 完整URL测试
    ('https://baidu.com', 'https://baidu.com', '百度一下，你就知道'),
    ('http://baidu.com', 'http://baidu.com', '百度一下，你就知道'),
    ('https://google.com', 'https://google.com', 'Google'),
]

passed_tests = 0
failed_tests = 0

for test_input, expected_url, expected_title_substr in test_cases:
    try:
        print(f"\n测试 #{passed_tests + failed_tests + 1}")
        print(f"输入URL: {test_input}")
        print(f"预期URL: {expected_url}")
        print(f"预期标题包含: {expected_title_substr}")
        
        # 发送嗅探请求
        sniff_response = session.post('http://127.0.0.1:5000/api/sniff', json={'url': test_input})
        print(f"状态码: {sniff_response.status_code}")
        
        if sniff_response.status_code == 200:
            result = sniff_response.json()
            if result.get('success'):
                actual_url = result['data'].get('url')
                actual_title = result['data'].get('title', '')
                
                print(f"实际URL: {actual_url}")
                print(f"实际标题: {actual_title}")
                
                # 验证结果
                if actual_url == expected_url and expected_title_substr in actual_title:
                    print("✓ 测试通过")
                    passed_tests += 1
                else:
                    print("✗ 测试失败")
                    failed_tests += 1
            else:
                print(f"✗ 失败: {result.get('error', '未知错误')}")
                failed_tests += 1
        else:
            error_data = sniff_response.json()
            print(f"✗ 失败: {error_data.get('error', '未知错误')}")
            failed_tests += 1
            
    except Exception as e:
        print(f"✗ 异常: {str(e)}")
        failed_tests += 1
    
    # 每个测试之间等待1秒，避免请求过于频繁
    time.sleep(1)

# 打印测试总结
print(f"\n=== 测试总结 ===")
print(f"总测试数: {len(test_cases)}")
print(f"通过测试: {passed_tests}")
print(f"失败测试: {failed_tests}")
print(f"通过率: {(passed_tests / len(test_cases)) * 100:.1f}%")

print("\n=== 测试结束 ===")
