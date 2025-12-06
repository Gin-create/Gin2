import requests
import json
import time

# 测试配置
BASE_URL = 'http://127.0.0.1:5000'
LOGIN_URL = f'{BASE_URL}/login'
SNIFF_URL = f'{BASE_URL}/api/sniff'
SAVE_RULE_URL = f'{BASE_URL}/api/save_rule'

# 默认登录账号
DEFAULT_USERNAME = 'admin'
DEFAULT_PASSWORD = 'admin888'

# 测试URL列表
test_urls = [
    'https://www.baidu.com',
    'https://www.bing.com',
    'https://www.sina.com.cn'
]

def test_login():
    """测试登录功能"""
    print("=== 测试登录功能 ===")
    session = requests.Session()
    
    # 提交登录表单
    login_data = {
        'username': DEFAULT_USERNAME,
        'password': DEFAULT_PASSWORD
    }
    
    response = session.post(LOGIN_URL, data=login_data)
    
    # 检查是否登录成功（通过是否重定向到dashboard判断）
    if '/dashboard' in response.url:
        print("✓ 登录成功")
        return session
    else:
        print("✗ 登录失败")
        return None

def test_sniff_api(session, test_url):
    """测试嗅探API功能"""
    print(f"\n=== 测试嗅探API: {test_url} ===")
    
    sniff_data = {
        'url': test_url,
        'csrf_token': 'test'  # 模拟CSRF token
    }
    
    response = session.post(SNIFF_URL, json=sniff_data)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        try:
            result = response.json()
            print(json.dumps(result, ensure_ascii=False, indent=2))
            
            if result.get('success'):
                print("✓ 嗅探API调用成功")
                return result['data']
            else:
                print(f"✗ 嗅探API调用失败: {result.get('error')}")
                return None
        except json.JSONDecodeError:
            print(f"✗ 响应不是有效的JSON格式: {response.text}")
            return None
    else:
        print(f"✗ 嗅探API调用失败，状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        return None

def test_save_rule_api(session, rule_data):
    """测试保存规则API功能"""
    print(f"\n=== 测试保存规则API ===")
    
    # 添加规则名称
    rule_data['rule_name'] = f"测试规则_{int(time.time())}"
    
    response = session.post(SAVE_RULE_URL, json=rule_data)
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code == 200:
        try:
            result = response.json()
            print(json.dumps(result, ensure_ascii=False, indent=2))
            
            if result.get('success'):
                print("✓ 保存规则API调用成功")
                return True
            else:
                print(f"✗ 保存规则API调用失败: {result.get('error')}")
                return False
        except json.JSONDecodeError:
            print(f"✗ 响应不是有效的JSON格式: {response.text}")
            return False
    else:
        print(f"✗ 保存规则API调用失败，状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        return False

def main():
    """主测试函数"""
    print("智能瞭望数据分析处理系统 - 嗅探功能测试")
    print("=" * 60)
    
    # 测试登录
    session = test_login()
    if not session:
        print("登录失败，无法继续测试")
        return
    
    # 测试嗅探和保存规则功能
    for test_url in test_urls:
        print(f"\n" + "=" * 60)
        print(f"测试URL: {test_url}")
        print("=" * 60)
        
        # 测试嗅探API
        sniff_result = test_sniff_api(session, test_url)
        
        if sniff_result:
            # 测试保存规则API
            test_save_rule_api(session, sniff_result)
        
        # 测试间隔，避免请求过于频繁
        time.sleep(2)
    
    print(f"\n" + "=" * 60)
    print("所有测试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()