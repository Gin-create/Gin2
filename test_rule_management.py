import requests
import json
import time

# 测试基本URL
BASE_URL = "http://127.0.0.1:5000"

def test_rule_management():
    print("=== 规则库管理功能测试 ===")
    
    # 创建会话对象
    session = requests.Session()
    
    # 1. 测试登录功能
    print("\n1. 测试登录功能")
    login_data = {
        "username": "admin",
        "password": "password123"
    }
    
    # 发送GET请求获取登录页面，确保会话开始
    session.get(f"{BASE_URL}/login")
    
    # 发送POST请求登录
    login_response = session.post(f"{BASE_URL}/login", data=login_data, allow_redirects=True)
    print(f"登录状态码: {login_response.status_code}")
    
    # 查看会话中的cookie
    print(f"会话Cookie: {session.cookies}")
    print(f"Cookie数量: {len(session.cookies)}")
    for cookie in session.cookies:
        print(f"  - Cookie名称: {cookie.name}, 值: {cookie.value}, 路径: {cookie.path}")
    
    # 2. 测试获取规则列表
    print("\n2. 测试获取规则列表")
    rules_response = session.get(f"{BASE_URL}/api/rule_management")
    print(f"获取规则列表状态码: {rules_response.status_code}")
    if rules_response.status_code == 200:
        rules_data = rules_response.json()
        print(f"规则列表获取成功: {rules_data['success']}")
        if rules_data['success']:
            print(f"当前规则数量: {len(rules_data['rules'])}")
            for rule in rules_data['rules']:
                print(f"  - 规则ID: {rule['id']}, 名称: {rule['name']}, URL: {rule['url']}")
    
    # 3. 测试创建新规则
    print("\n3. 测试创建新规则")
    new_rule_data = {
        "name": "测试规则",
        "url": "https://example.com",
        "title_xpath": "//h1",
        "content_xpath": "//div[@class='content']",
        "description": "这是一个测试规则",
        "category": "测试"
    }
    create_response = session.post(f"{BASE_URL}/api/rule_management", 
                                   json=new_rule_data)
    print(f"创建规则状态码: {create_response.status_code}")
    if create_response.status_code == 200:
        create_data = create_response.json()
        print(f"规则创建成功: {create_data['success']}")
        if create_data['success']:
            created_rule_id = create_data['rule']['id']
            print(f"创建的规则ID: {created_rule_id}")
    
    # 4. 测试获取单个规则详情
    print("\n4. 测试获取单个规则详情")
    if 'created_rule_id' in locals():
        rule_detail_response = session.get(f"{BASE_URL}/api/rule_management/{created_rule_id}")
        print(f"获取规则详情状态码: {rule_detail_response.status_code}")
        if rule_detail_response.status_code == 200:
            rule_detail = rule_detail_response.json()
            print(f"规则详情获取成功: {rule_detail['success']}")
            if rule_detail['success']:
                print(f"规则详情: {json.dumps(rule_detail['rule'], indent=2, ensure_ascii=False)}")
    
    # 5. 测试更新规则
    print("\n5. 测试更新规则")
    if 'created_rule_id' in locals():
        update_rule_data = {
            "name": "更新后的测试规则",
            "url": "https://example.com/updated",
            "title_xpath": "//h2",
            "content_xpath": "//div[@class='updated-content']",
            "description": "这是一个更新后的测试规则",
            "category": "测试更新"
        }
        update_response = session.put(f"{BASE_URL}/api/rule_management/{created_rule_id}", 
                                      json=update_rule_data)
        print(f"更新规则状态码: {update_response.status_code}")
        if update_response.status_code == 200:
            update_data = update_response.json()
            print(f"规则更新成功: {update_data['success']}")
    
    # 6. 测试复制规则
    print("\n6. 测试复制规则")
    if 'created_rule_id' in locals():
        copy_response = session.post(f"{BASE_URL}/api/rule_management/{created_rule_id}/copy")
        print(f"复制规则状态码: {copy_response.status_code}")
        if copy_response.status_code == 200:
            copy_data = copy_response.json()
            print(f"规则复制成功: {copy_data['success']}")
            if copy_data['success']:
                copied_rule_id = copy_data['rule']['id']
                print(f"复制的规则ID: {copied_rule_id}")
    
    # 7. 再次获取规则列表，确认操作结果
    print("\n7. 再次获取规则列表，确认操作结果")
    rules_response = session.get(f"{BASE_URL}/api/rule_management")
    if rules_response.status_code == 200:
        rules_data = rules_response.json()
        print(f"规则列表获取成功: {rules_data['success']}")
        if rules_data['success']:
            print(f"当前规则数量: {len(rules_data['rules'])}")
            for rule in rules_data['rules']:
                print(f"  - 规则ID: {rule['id']}, 名称: {rule['name']}, URL: {rule['url']}")
    
    # 8. 测试删除规则（清理测试数据）
    print("\n8. 测试删除规则（清理测试数据）")
    if 'created_rule_id' in locals():
        delete_response = session.delete(f"{BASE_URL}/api/rule_management/{created_rule_id}")
        print(f"删除原规则状态码: {delete_response.status_code}")
        if delete_response.status_code == 200:
            delete_data = delete_response.json()
            print(f"原规则删除成功: {delete_data['success']}")
    
    if 'copied_rule_id' in locals():
        delete_response = session.delete(f"{BASE_URL}/api/rule_management/{copied_rule_id}")
        print(f"删除复制规则状态码: {delete_response.status_code}")
        if delete_response.status_code == 200:
            delete_data = delete_response.json()
            print(f"复制规则删除成功: {delete_data['success']}")
    
    # 9. 最终检查规则列表
    print("\n9. 最终检查规则列表")
    rules_response = session.get(f"{BASE_URL}/api/rule_management")
    if rules_response.status_code == 200:
        rules_data = rules_response.json()
        print(f"规则列表获取成功: {rules_data['success']}")
        if rules_data['success']:
            print(f"最终规则数量: {len(rules_data['rules'])}")
    
    print("\n=== 规则库管理功能测试完成 ===")

if __name__ == "__main__":
    test_rule_management()