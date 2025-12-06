import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_rules_api():
    print("===== 测试规则管理API =====")
    
    # 1. 获取规则列表
    print("\n1. 获取规则列表:")
    try:
        response = requests.get(f'{BASE_URL}/api/rule_management')
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        # 保存当前规则数量，用于后续验证
        current_rules = response.json().get('rules', [])
        initial_rule_count = len(current_rules)
        print(f"当前规则数量: {initial_rule_count}")
    except Exception as e:
        print(f"获取规则列表失败: {e}")
        return
    
    # 2. 创建新规则
    print("\n2. 创建新规则:")
    new_rule = {
        'name': '测试规则',
        'url': 'https://example.com/test',
        'title_xpath': '//h1',
        'content_xpath': '//div[@class="content"]',
        'headers': {}  # 添加headers字段
    }
    
    try:
        response = requests.post(f'{BASE_URL}/api/rule_management', json=new_rule)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200:
            created_rule = response.json().get('rule', {})
            rule_id = created_rule.get('id')
            print(f"创建的规则ID: {rule_id}")
        else:
            print("创建规则失败")
            return
    except Exception as e:
        print(f"创建规则失败: {e}")
        return
    
    # 3. 再次获取规则列表，验证新规则是否创建成功
    print("\n3. 再次获取规则列表，验证新规则:")
    try:
        response = requests.get(f'{BASE_URL}/api/rule_management')
        print(f"状态码: {response.status_code}")
        updated_rules = response.json().get('rules', [])
        print(f"更新后规则数量: {len(updated_rules)}")
        print(f"规则创建验证: {'成功' if len(updated_rules) == initial_rule_count + 1 else '失败'}")
    except Exception as e:
        print(f"获取规则列表失败: {e}")
        return
    
    # 4. 更新规则
    print("\n4. 更新规则:")
    updated_rule = {
        'name': '更新后的测试规则',
        'url': 'https://example.com/updated',
        'title_xpath': '//h1[@class="main-title"]',
        'content_xpath': '//div[@class="main-content"]',
        'headers': {}  # 添加headers字段
    }
    
    try:
        response = requests.put(f'{BASE_URL}/api/rule_management/{rule_id}', json=updated_rule)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"更新规则失败: {e}")
        return
    
    # 5. 复制规则
    print("\n5. 复制规则:")
    try:
        response = requests.post(f'{BASE_URL}/api/rule_management/{rule_id}/copy')
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        if response.status_code == 200:
            copied_rule_id = response.json().get('rule_id')
            print(f"复制的规则ID: {copied_rule_id}")
    except Exception as e:
        print(f"复制规则失败: {e}")
        return
    
    # 6. 再次获取规则列表，验证复制是否成功
    print("\n6. 再次获取规则列表，验证复制:")
    try:
        response = requests.get(f'{BASE_URL}/api/rule_management')
        print(f"状态码: {response.status_code}")
        final_rules = response.json().get('rules', [])
        print(f"最终规则数量: {len(final_rules)}")
        print(f"规则复制验证: {'成功' if len(final_rules) == initial_rule_count + 2 else '失败'}")
    except Exception as e:
        print(f"获取规则列表失败: {e}")
        return
    
    # 7. 删除创建的规则
    print("\n7. 删除创建的规则:")
    try:
        # 删除原始规则
        response = requests.delete(f'{BASE_URL}/api/rule_management/{rule_id}')
        print(f"删除原始规则状态码: {response.status_code}")
        
        # 删除复制的规则
        response = requests.delete(f'{BASE_URL}/api/rule_management/{copied_rule_id}')
        print(f"删除复制规则状态码: {response.status_code}")
    except Exception as e:
        print(f"删除规则失败: {e}")
        return
    
    # 8. 最后获取规则列表，验证删除是否成功
    print("\n8. 最后获取规则列表，验证删除:")
    try:
        response = requests.get(f'{BASE_URL}/api/rule_management')
        print(f"状态码: {response.status_code}")
        final_rules = response.json().get('rules', [])
        print(f"最终规则数量: {len(final_rules)}")
        print(f"规则删除验证: {'成功' if len(final_rules) == initial_rule_count else '失败'}")
    except Exception as e:
        print(f"获取规则列表失败: {e}")
        return
    
    print("\n===== 规则管理API测试完成 =====")

if __name__ == "__main__":
    test_rules_api()
