import requests
import json

# 测试API功能
BASE_URL = 'http://127.0.0.1:5000'

# 测试获取规则列表
def test_get_rules():
    print("测试获取规则列表...")
    response = requests.get(f'{BASE_URL}/api/rule_management')
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.json()}')
    return response.json()

# 测试创建规则
def test_create_rule():
    print("\n测试创建规则...")
    new_rule = {
        'name': 'API测试规则',
        'url': 'http://example.com',
        'title_xpath': '//h1',
        'content_xpath': '//div[@class="content"]',
        'category': '测试'
    }
    response = requests.post(f'{BASE_URL}/api/rule_management', json=new_rule)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.json()}')
    return response.json()

# 测试获取单个规则
def test_get_single_rule(rule_id):
    print(f"\n测试获取单个规则 (ID: {rule_id})...")
    response = requests.get(f'{BASE_URL}/api/rule_management/{rule_id}')
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.json()}')
    return response.json()

# 测试更新规则
def test_update_rule(rule_id):
    print(f"\n测试更新规则 (ID: {rule_id})...")
    updated_rule = {
        'name': 'API更新测试规则',
        'url': 'http://updated.example.com',
        'title_xpath': '//h2',
        'content_xpath': '//div[@class="updated-content"]',
        'category': '更新测试'
    }
    response = requests.put(f'{BASE_URL}/api/rule_management/{rule_id}', json=updated_rule)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.json()}')
    return response.json()

# 测试删除规则
def test_delete_rule(rule_id):
    print(f"\n测试删除规则 (ID: {rule_id})...")
    response = requests.delete(f'{BASE_URL}/api/rule_management/{rule_id}')
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.json()}')
    return response.json()

# 主测试函数
def main():
    # 先获取当前规则列表
    test_get_rules()
    
    # 创建一个新规则
    create_result = test_create_rule()
    if create_result.get('success') and create_result.get('rule'):
        rule_id = create_result['rule']['id']
        
        # 获取单个规则
        test_get_single_rule(rule_id)
        
        # 更新规则
        test_update_rule(rule_id)
        
        # 获取更新后的规则
        test_get_single_rule(rule_id)
        
        # 最后删除规则
        test_delete_rule(rule_id)
        
        # 再次获取规则列表，确认删除
        test_get_rules()

if __name__ == '__main__':
    main()