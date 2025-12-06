import requests
import json

# 测试单条采集功能
def test_crawl_single():
    url = "http://localhost:5000/api/crawl_single"
    headers = {
        "Content-Type": "application/json"
    }
    data = {
        "id": 40  # 使用数据库中存在的ID
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print("单条采集测试结果:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

# 测试批量采集功能
def test_crawl_batch():
    url = "http://localhost:5000/api/crawl_batch"
    headers = {
        "Content-Type": "application/json"
    }
    data = {
        "ids": [40, 41]  # 使用数据库中存在的ID
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    print("批量采集测试结果:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")
    print()

# 运行测试
if __name__ == "__main__":
    print("开始测试采集功能...")
    test_crawl_single()
    test_crawl_batch()
    print("测试完成！")