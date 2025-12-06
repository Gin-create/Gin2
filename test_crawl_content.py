import requests
import json
import sqlite3

# 测试URL - 选择一个简单的网站
test_url = "http://example.com"

# 登录获取session
def login():
    login_url = "http://localhost:5000/login"
    login_data = {
        "username": "admin",
        "password": "admin888"
    }
    
    session = requests.Session()
    response = session.post(login_url, data=login_data)
    
    if response.status_code == 200:
        print("登录成功")
        return session
    else:
        print("登录失败")
        return None

# 测试深度采集功能
def test_crawl_content(session):
    # 首先，我们需要创建一个数据仓库条目
    data_repository_url = "http://localhost:5000/api/save_data"
    data_repository_data = {
        "data": [
            {
                "keyword": "测试网站",
                "content": f"链接: {test_url}",
                "source": "测试"
            }
        ]
    }
    
    response = session.post(data_repository_url, json=data_repository_data)
    if response.status_code == 200:
        result = response.json()
        if result["success"]:
            # 获取刚创建的数据ID
            conn = sqlite3.connect('data/liaowang.db')
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM data_repository WHERE keyword = "测试网站" ORDER BY id DESC LIMIT 1')
            data_id = cursor.fetchone()[0]
            conn.close()
            print(f"数据仓库条目创建成功，ID: {data_id}")
            
            # 然后，进行深度采集
            crawl_url = "http://localhost:5000/api/crawl_single"
            crawl_response = session.post(crawl_url, json={"id": data_id})
            
            if crawl_response.status_code == 200:
                crawl_result = crawl_response.json()
                if crawl_result["success"]:
                    print("深度采集成功")
                    print(f"采集结果:")
                    print(f"标题: {crawl_result['data']['title']}")
                    print(f"内容长度: {len(crawl_result['data']['content'])} 字符")
                    print(f"内容预览: {crawl_result['data']['content'][:200]}...")
                else:
                    print(f"深度采集失败: {crawl_result.get('error', '未知错误')}")
            else:
                print(f"深度采集请求失败，状态码: {crawl_response.status_code}")
        else:
            print(f"数据仓库条目创建失败: {result.get('error', '未知错误')}")
    else:
        print(f"数据仓库条目创建请求失败，状态码: {response.status_code}")

# 主函数
if __name__ == "__main__":
    print("测试深度采集功能")
    print("=" * 50)
    
    # 登录
    session = login()
    if session:
        # 测试深度采集
        test_crawl_content(session)