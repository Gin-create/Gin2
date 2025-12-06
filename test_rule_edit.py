import requests
import json

# 测试规则编辑功能
BASE_URL = 'http://127.0.0.1:5000'

def test_rule_edit():
    # 创建一个会话
    session = requests.Session()
    
    # 首先获取登录页面，获取任何可能的Cookie
    login_page = session.get(f'{BASE_URL}/')
    print(f'获取登录页面状态码: {login_page.status_code}')
    print(f'初始Cookie数量: {len(session.cookies)}')
    
    # 登录
    login_data = {
        'username': 'admin',
        'password': 'password'
    }
    login_response = session.post(f'{BASE_URL}/login', data=login_data, allow_redirects=True)
    print(f'登录状态码: {login_response.status_code}')
    print(f'登录后Cookie数量: {len(session.cookies)}')
    print(f'Cookie: {session.cookies}')
    
    # 获取规则列表
    rules_response = session.get(f'{BASE_URL}/api/rule_management')
    print(f'获取规则列表状态码: {rules_response.status_code}')
    
    if rules_response.status_code == 200:
        rules_data = rules_response.json()
        print(f'规则列表响应: {rules_data}')
        
        if rules_data['success'] and rules_data['rules']:
            # 获取第一个规则的ID
            rule_id = rules_data['rules'][0]['id']
            print(f'测试编辑规则ID: {rule_id}')
            
            # 尝试获取单个规则详情（模拟编辑功能）
            single_rule_response = session.get(f'{BASE_URL}/api/rule_management/{rule_id}')
            print(f'获取单个规则详情状态码: {single_rule_response.status_code}')
            print(f'单个规则详情响应: {single_rule_response.json()}')
        else:
            print('没有找到规则，创建一个新规则用于测试')
            # 创建一个测试规则
            new_rule = {
                'name': '测试规则',
                'url': 'http://example.com',
                'title_xpath': '//h1',
                'content_xpath': '//div[@class="content"]',
                'category': '测试'
            }
            create_response = session.post(f'{BASE_URL}/api/rule_management', json=new_rule)
            print(f'创建规则状态码: {create_response.status_code}')
            print(f'创建规则响应: {create_response.json()}')
            
            if create_response.status_code == 200:
                create_data = create_response.json()
                if create_data['success']:
                    rule_id = create_data['rule']['id']
                    print(f'创建的规则ID: {rule_id}')
                    
                    # 尝试获取单个规则详情
                    single_rule_response = session.get(f'{BASE_URL}/api/rule_management/{rule_id}')
                    print(f'获取单个规则详情状态码: {single_rule_response.status_code}')
                    print(f'单个规则详情响应: {single_rule_response.json()}')
    
    # 测试更新规则
    if 'rule_id' in locals():
        update_data = {
            'name': '更新后的测试规则',
            'url': 'http://example.com/updated',
            'title_xpath': '//h1[@class="title"]',
            'content_xpath': '//div[@class="updated-content"]',
            'category': '更新测试'
        }
        update_response = session.put(f'{BASE_URL}/api/rule_management/{rule_id}', json=update_data)
        print(f'更新规则状态码: {update_response.status_code}')
        print(f'更新规则响应: {update_response.json()}')

if __name__ == '__main__':
    test_rule_edit()