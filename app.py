from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import hashlib
from datetime import datetime, timedelta
import sys
import os
import requests
from html.parser import HTMLParser
import json
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import re

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入百度爬虫模块
from baidu_spider import baidu_search

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # 用于session加密
app.config['SESSION_TYPE'] = 'filesystem'  # 确保会话存储在文件系统中
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)

# 数据库连接函数
def get_db_connection():
    conn = sqlite3.connect('data/liaowang.db')
    conn.row_factory = sqlite3.Row
    return conn

# 登录页面
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # 对密码进行MD5加密
        hashed_password = hashlib.md5(password.encode()).hexdigest()
        
        # 连接数据库
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, hashed_password)).fetchone()
        conn.close()
        
        if user:
            # 将用户信息存入session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='用户名或密码错误')
    
    return render_template('login.html')

# 注销功能
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('role', None)
    return redirect(url_for('login'))

# 后台主页
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'])

# 深度采集内容管理页面
@app.route('/crawl_content')
def crawl_content_management():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('crawl_content.html', username=session['username'])

# 百度爬虫API
@app.route('/api/crawl', methods=['POST'])
def crawl():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    keyword = request.json.get('keyword', '')
    if not keyword:
        return jsonify({'error': '请提供搜索关键词'}), 400
    
    try:
        # 调用百度爬虫
        results = baidu_search(keyword)
        if results:
            return jsonify({'success': True, 'data': results, 'keyword': keyword})
        else:
            return jsonify({'error': '爬虫获取数据失败'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 保存数据到数据库API
@app.route('/api/save_data', methods=['POST'])
def save_data():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json.get('data', [])
    if not data:
        return jsonify({'error': '请提供要保存的数据'}), 400
    
    conn = get_db_connection()
    try:
        for item in data:
            conn.execute(
                'INSERT INTO data_repository (keyword, content, source) VALUES (?, ?, ?)',
                (item['keyword'], item['content'], item.get('source', 'baidu'))
            )
        conn.commit()
        return jsonify({'success': True, 'message': '数据保存成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# 获取数据仓库API
@app.route('/api/data_repository', methods=['GET'])
def get_data_repository():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    keyword = request.args.get('keyword', '')
    date = request.args.get('date', '')
    
    conn = get_db_connection()
    query = '''
        SELECT dr.*, cr.name as rule_name, cr.id as rule_id
        FROM data_repository dr
        LEFT JOIN crawl_rules cr ON dr.rule_id = cr.id
        WHERE 1=1
    '''
    params = []
    
    if keyword:
        query += ' AND dr.keyword LIKE ?'
        params.append(f'%{keyword}%')
    
    if date:
        query += ' AND DATE(dr.created_at) = ?'
        params.append(date)
    
    query += ' ORDER BY dr.created_at DESC'
    
    data = conn.execute(query, params).fetchall()
    conn.close()
    
    # 转换为JSON格式
    result = []
    for item in data:
        result.append({
            'id': item['id'],
            'keyword': item['keyword'],
            'content': item['content'],
            'source': item['source'],
            'created_at': item['created_at'],
            'status': item['status'],
            'rule_id': item['rule_id'],
            'rule_name': item['rule_name']
        })
    
    return jsonify({'success': True, 'data': result})

# 采集单条数据API
@app.route('/api/crawl_single', methods=['POST'])
def crawl_single():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data_id = request.json.get('id')
    if not data_id:
        return jsonify({'error': '请提供数据ID'}), 400
    
    try:
        conn = get_db_connection()
        
        # 获取要采集的数据
        data_item = conn.execute('SELECT * FROM data_repository WHERE id = ?', (data_id,)).fetchone()
        if not data_item:
            conn.close()
            return jsonify({'error': '数据不存在'}), 404
        
        # 从内容中提取URL
        import re
        url_match = re.search(r'链接: (https?://[^\n]+)', data_item['content'])
        if not url_match:
            conn.close()
            return jsonify({'error': '无法从内容中提取URL'}), 400
        
        url = url_match.group(1)
        domain = None
        try:
            from urllib.parse import urlparse
            parsed_url = urlparse(url)
            domain = parsed_url.hostname
        except:
            conn.close()
            return jsonify({'error': 'URL格式无效'}), 400
        
        # 执行采集
        import requests
        from bs4 import BeautifulSoup
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.baidu.com/',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Pragma': 'no-cache'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # 处理编码问题
        if response.encoding == 'ISO-8859-1':
            # 尝试自动检测编码
            response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找匹配的采集规则
        rules = conn.execute('SELECT * FROM crawl_rules WHERE domain = ?', (domain,)).fetchall()
        
        title = ''
        content = ''
        
        if rules:
            # 使用第一个匹配的规则进行采集
            rule = rules[0]
            
            # 提取标题
            if rule['title_xpath'].startswith('//'):
                # 使用XPath提取
                try:
                    from lxml import etree
                    tree = etree.HTML(response.text.encode(response.encoding))
                    title_elements = tree.xpath(rule['title_xpath'])
                    if title_elements:
                        title = title_elements[0].text_content().strip()
                except ImportError:
                    # lxml模块不可用，跳过XPath提取
                    pass
                except Exception:
                    # 其他XPath提取错误，跳过
                    pass
            else:
                # 使用CSS选择器提取
                try:
                    title_element = soup.select_one(rule['title_xpath'])
                    if title_element:
                        title = title_element.get_text(strip=True)
                except Exception:
                    # CSS选择器提取错误，跳过
                    pass
            
            # 提取内容
            if rule['content_xpath'].startswith('//'):
                # 使用XPath提取
                try:
                    from lxml import etree
                    tree = etree.HTML(response.text.encode(response.encoding))
                    content_elements = tree.xpath(rule['content_xpath'])
                    if content_elements:
                        content = content_elements[0].text_content().strip()
                except ImportError:
                    # lxml模块不可用，跳过XPath提取
                    pass
                except Exception:
                    # 其他XPath提取错误，跳过
                    pass
            else:
                # 使用CSS选择器提取
                try:
                    content_element = soup.select_one(rule['content_xpath'])
                    if content_element:
                        content = content_element.get_text(separator='\n', strip=True)
                except Exception:
                    # CSS选择器提取错误，跳过
                    pass
        else:
            # 没有找到规则，使用智能解析器
            parser = SmartContentParser(response.text, url)
            title = parser.title
            content = parser.content
        
        if not title:
            title = data_item['keyword']
        
        # 保存采集结果
        cursor = conn.execute(
            'INSERT INTO crawl_content (repository_id, title, content, url, domain, crawled_at, status) VALUES (?, ?, ?, ?, ?, datetime(), ?)',
            (data_id, title, content, url, domain, 'success')
        )
        crawl_id = cursor.lastrowid
        
        # 更新data_repository的状态
        conn.execute('UPDATE data_repository SET status = ? WHERE id = ?', ('crawled', data_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'data': {
            'id': crawl_id,
            'title': title,
            'content': content,
            'url': url,
            'domain': domain,
            'status': 'success'
        }})
        
    except Exception as e:
        try:
            conn.close()
        except:
            pass
        return jsonify({'error': str(e)}), 500

# 采集多条数据API
@app.route('/api/crawl_batch', methods=['POST'])
def crawl_batch():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data_ids = request.json.get('ids', [])
    if not data_ids or not isinstance(data_ids, list):
        return jsonify({'error': '请提供有效的数据ID列表'}), 400
    
    results = {
        'success_count': 0,
        'failed_count': 0,
        'details': []
    }
    
    conn = get_db_connection()
    
    for data_id in data_ids:
        try:
            # 获取要采集的数据
            data_item = conn.execute('SELECT * FROM data_repository WHERE id = ?', (data_id,)).fetchone()
            if not data_item:
                results['failed_count'] += 1
                results['details'].append({
                    'id': data_id,
                    'status': 'failed',
                    'error': '数据不存在'
                })
                continue
            
            # 从内容中提取URL
            import re
            url_match = re.search(r'链接: (https?://[^\n]+)', data_item['content'])
            if not url_match:
                results['failed_count'] += 1
                results['details'].append({
                    'id': data_id,
                    'status': 'failed',
                    'error': '无法从内容中提取URL'
                })
                continue
            
            url = url_match.group(1)
            domain = None
            try:
                from urllib.parse import urlparse
                parsed_url = urlparse(url)
                domain = parsed_url.hostname
            except:
                results['failed_count'] += 1
                results['details'].append({
                    'id': data_id,
                    'status': 'failed',
                    'error': 'URL格式无效'
                })
                continue
            
            # 执行采集
            import requests
            from bs4 import BeautifulSoup
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # 处理编码问题
            if response.encoding == 'ISO-8859-1':
                # 尝试自动检测编码
                response.encoding = response.apparent_encoding
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 查找匹配的采集规则
            rules = conn.execute('SELECT * FROM crawl_rules WHERE domain = ?', (domain,)).fetchall()
            
            title = ''
            content = ''
            
            if rules:
                # 使用第一个匹配的规则进行采集
                rule = rules[0]
                
                # 提取标题
                if rule['title_xpath'].startswith('//'):
                    # 使用XPath提取
                    try:
                        from lxml import etree
                        tree = etree.HTML(response.text.encode(response.encoding))
                        title_elements = tree.xpath(rule['title_xpath'])
                        if title_elements:
                            title = title_elements[0].text_content().strip()
                    except ImportError:
                        # lxml模块不可用，跳过XPath提取
                        pass
                    except Exception:
                        # 其他XPath提取错误，跳过
                        pass
                else:
                    # 使用CSS选择器提取
                    try:
                        title_element = soup.select_one(rule['title_xpath'])
                        if title_element:
                            title = title_element.get_text(strip=True)
                    except Exception:
                        # CSS选择器提取错误，跳过
                        pass
                
                # 提取内容
                if rule['content_xpath'].startswith('//'):
                    # 使用XPath提取
                    try:
                        from lxml import etree
                        tree = etree.HTML(response.text.encode(response.encoding))
                        content_elements = tree.xpath(rule['content_xpath'])
                        if content_elements:
                            content = content_elements[0].text_content().strip()
                    except ImportError:
                        # lxml模块不可用，跳过XPath提取
                        pass
                    except Exception:
                        # 其他XPath提取错误，跳过
                        pass
                else:
                    # 使用CSS选择器提取
                    try:
                        content_element = soup.select_one(rule['content_xpath'])
                        if content_element:
                            content = content_element.get_text(separator='\n', strip=True)
                    except Exception:
                        # CSS选择器提取错误，跳过
                        pass
            else:
                # 没有找到规则，使用智能解析器
                parser = SmartContentParser(response.text, url)
                title = parser.title
                content = parser.content
            
            if not title:
                title = data_item['keyword']
            
            # 保存采集结果
            conn.execute(
                'INSERT INTO crawl_content (repository_id, title, content, url, domain, crawled_at, status) VALUES (?, ?, ?, ?, ?, datetime(), ?)',
                (data_id, title, content, url, domain, 'success')
            )
            
            # 更新data_repository的状态
            conn.execute('UPDATE data_repository SET status = ? WHERE id = ?', ('crawled', data_id))
            
            results['success_count'] += 1
            results['details'].append({
                'id': data_id,
                'status': 'success',
                'title': title,
                'url': url
            })
            
        except Exception as e:
            results['failed_count'] += 1
            results['details'].append({
                'id': data_id,
                'status': 'failed',
                'error': str(e)
            })
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'results': results})

# 获取采集结果API
@app.route('/api/crawl_results', methods=['GET'])
def get_crawl_results():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    data = conn.execute('SELECT * FROM crawl_content ORDER BY crawled_at DESC').fetchall()
    conn.close()
    
    # 转换为JSON格式
    result = []
    for item in data:
        result.append({
            'id': item['id'],
            'repository_id': item['repository_id'],
            'title': item['title'],
            'content': item['content'],
            'url': item['url'],
            'domain': item['domain'],
            'crawled_at': item['crawled_at'],
            'status': item['status']
        })
    
    return jsonify({'success': True, 'data': result})

# 获取单条数据API
@app.route('/api/data_repository/<int:id>', methods=['GET'])
def get_single_data(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    data = conn.execute('SELECT * FROM data_repository WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if data:
        return jsonify({'success': True, 'data': {
            'id': data['id'],
            'keyword': data['keyword'],
            'content': data['content'],
            'source': data['source'],
            'created_at': data['created_at'],
            'status': data['status']
        }})
    else:
        return jsonify({'error': '数据不存在'}), 404

# 智能内容解析器
class SmartContentParser:
    def __init__(self, html, url):
        self.soup = BeautifulSoup(html, 'html.parser')
        self.url = url
        self.domain = urlparse(url).netloc
        self.title = self.extract_title()
        self.content = self.extract_content()
        self.title_xpath = self.guess_title_xpath()
        self.content_xpath = self.guess_content_xpath()
    
    # 提取标题（优先级规则）
    def extract_title(self):
        title_candidates = []
        
        # 1. 优先从meta标签提取（Open Graph和Twitter Card）
        meta_og_title = self.soup.find('meta', property='og:title')
        if meta_og_title and meta_og_title.get('content'):
            title_candidates.append(meta_og_title.get('content').strip())
        
        meta_twitter_title = self.soup.find('meta', property='twitter:title')
        if meta_twitter_title and meta_twitter_title.get('content'):
            title_candidates.append(meta_twitter_title.get('content').strip())
        
        meta_title = self.soup.find('meta', attrs={'name': 'title'})
        if meta_title and meta_title.get('content'):
            title_candidates.append(meta_title.get('content').strip())
        
        # 2. 从h1-h3标签提取
        for tag in ['h1', 'h2', 'h3']:
            heading = self.soup.find(tag)
            if heading and heading.text.strip():
                title_candidates.append(heading.text.strip())
        
        # 3. 从传统title标签提取
        title_tag = self.soup.find('title')
        if title_tag and title_tag.text.strip():
            title_candidates.append(title_tag.text.strip())
        
        # 4. 从页面logo或品牌标识提取
        logo = self.soup.find('div', class_=re.compile(r'logo|brand|title|header', re.IGNORECASE))
        if logo and logo.text.strip():
            title_candidates.append(logo.text.strip())
        
        # 过滤空字符串并返回第一个有效标题
        for title in title_candidates:
            if title and len(title) > 1:
                # 去除可能的站点名称后缀（如 " - 网站名称"）
                if ' - ' in title and len(title.split(' - ')[0]) > 5:
                    return title.split(' - ')[0]
                elif ' | ' in title and len(title.split(' | ')[0]) > 5:
                    return title.split(' | ')[0]
                return title
        
        return '无标题'
    
    # 提取主要内容（优先级规则）
    def extract_content(self):
        # 内容区域候选标签
        content_candidates = []
        
        # 1. 优先从meta标签提取描述
        meta_og_desc = self.soup.find('meta', property='og:description')
        if meta_og_desc and meta_og_desc.get('content'):
            content_candidates.append(meta_og_desc.get('content').strip())
        
        meta_twitter_desc = self.soup.find('meta', property='twitter:description')
        if meta_twitter_desc and meta_twitter_desc.get('content'):
            content_candidates.append(meta_twitter_desc.get('content').strip())
        
        meta_desc = self.soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            content_candidates.append(meta_desc.get('content').strip())
        
        # 2. 从语义化标签提取
        for tag in ['article', 'main', 'content']:
            element = self.soup.find(tag)
            if element:
                content_candidates.append(self.clean_content(element))
        
        # 3. 从常见内容容器提取
        common_content_selectors = [
            'div[class*="article"]',
            'div[class*="content"]',
            'div[class*="main"]',
            'div[class*="post"]',
            'div[class*="entry"]',
            'div[class*="body"]',
            '#content',
            '#main',
            '#article',
            '#post'
        ]
        
        for selector in common_content_selectors:
            # 使用正则表达式匹配class或id
            pattern = re.compile(selector.replace('[class*="', '').replace('"\]', ''), re.IGNORECASE)
            element = self.soup.find('div', class_=pattern) or self.soup.find('div', id=pattern)
            if element:
                content = self.clean_content(element)
                if len(content) > 100:  # 确保内容足够长
                    content_candidates.append(content)
        
        # 4. 从body标签提取（最后手段）
        body = self.soup.find('body')
        if body:
            content_candidates.append(self.clean_content(body))
        
        # 返回最长的有效内容
        valid_contents = [c for c in content_candidates if c and len(c) > 50]
        if valid_contents:
            # 按内容长度排序，返回最长的
            valid_contents.sort(key=lambda x: len(x), reverse=True)
            return valid_contents[0]
        
        return '无内容'
    
    # 清理内容（过滤无关元素）
    def clean_content(self, element):
        # 创建副本避免修改原文档
        element_copy = element
        
        # 需要移除的元素类型
        remove_tags = [
            'script', 'style', 'noscript', 'iframe', 'object', 'embed',
            'header', 'footer', 'nav', 'aside', 'menu', 'form',
            'div[class*="ad"]', 'div[class*="advertisement"]',
            'div[class*="sidebar"]', 'div[class*="comment"]',
            'div[class*="share"]', 'div[class*="social"]',
            'div[class*="related"]', 'div[class*="recommend"]'
        ]
        
        # 移除广告和导航等无关元素
        for tag in remove_tags:
            if '[' in tag:  # 处理class选择器
                class_name = tag.replace('div[class*="', '').replace('"\]', '')
                pattern = re.compile(class_name, re.IGNORECASE)
                for el in element_copy.find_all('div', class_=pattern):
                    el.decompose()
            else:
                for el in element_copy.find_all(tag):
                    el.decompose()
        
        # 提取文本并清理
        text = element_copy.get_text(separator='\n', strip=True)
        
        # 去除多余的空行和空白字符
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'\s{2,}', ' ', text)
        
        # 去除可能的垃圾内容
        text = self.remove_garbage_content(text)
        
        return text.strip()
    
    # 移除垃圾内容
    def remove_garbage_content(self, text):
        garbage_patterns = [
            r'广告.*\n',
            r'免责声明.*\n',
            r'版权所有.*\n',
            r'本文来源.*\n',
            r'分享到.*\n',
            r'相关推荐.*\n',
            r'阅读全文.*\n',
            r'返回首页.*\n',
            r'上一篇.*\n',
            r'下一篇.*\n',
            r'\d{4}-\d{2}-\d{2}.*\n',  # 日期行
            r'\s*\|\s*',  # 分隔符
        ]
        
        for pattern in garbage_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        return text
    
    # 猜测标题的XPath（简化版）
    def guess_title_xpath(self):
        # 基于提取到的标题，尝试找到对应的XPath
        if not self.title:
            return '//title'
        
        # 检查h1标签
        h1 = self.soup.find('h1')
        if h1 and h1.text.strip() == self.title:
            return '//h1'
        
        # 检查h2标签
        h2 = self.soup.find('h2')
        if h2 and h2.text.strip() == self.title:
            return '//h2'
        
        # 检查meta标签
        meta_og = self.soup.find('meta', property='og:title', content=self.title)
        if meta_og:
            return '//meta[@property="og:title"]'
        
        # 默认返回title标签
        return '//title'
    
    # 猜测内容的XPath（简化版）
    def guess_content_xpath(self):
        # 尝试找到主要内容区域的XPath
        
        # 检查article标签
        article = self.soup.find('article')
        if article:
            return '//article'
        
        # 检查main标签
        main = self.soup.find('main')
        if main:
            return '//main'
        
        # 检查常见内容容器
        common_containers = ['article', 'content', 'main', 'post', 'entry', 'body']
        for container in common_containers:
            element = self.soup.find('div', class_=re.compile(container, re.IGNORECASE))
            if element:
                return f'//div[contains(@class, "{container}")]'
        
        # 默认返回body标签
        return '//body'

# 自动规则绑定辅助函数
def auto_bind_rules(domain):
    try:
        conn = get_db_connection()
        
        # 获取该域名的所有规则
        rules = conn.execute('SELECT id, rule_name FROM crawl_rules WHERE domain = ?', (domain,)).fetchall()
        
        if rules:
            # 为所有未绑定规则的数据自动绑定第一个匹配的规则
            conn.execute(
                'UPDATE data_repository SET rule_id = ?, rule_name = ? WHERE rule_id IS NULL AND source LIKE ?',
                (rules[0]['id'], rules[0]['rule_name'], f'%{domain}%')
            )
            conn.commit()
        
        conn.close()
    except Exception as e:
        print(f"自动绑定规则失败: {e}")

# 嗅探功能API
@app.route('/api/sniff', methods=['POST'])
def sniff():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    url = request.json.get('url', '')
    if not url:
        return jsonify({'error': '请提供要嗅探的URL'}), 400
    
    try:
        # 检查并修复URL格式
        if not url.startswith(('http://', 'https://')):
            # 添加默认的https协议
            url = 'https://' + url
        
        # 检查域名是否完整，尝试补全常见域名
        parsed_url = urlparse(url)
        
        # 如果域名不包含点，可能是省略了顶级域名
        if parsed_url.netloc and '.' not in parsed_url.netloc:
            # 尝试添加常见的顶级域名
            common_tlds = ['.com', '.cn', '.org', '.net']
            original_domain = parsed_url.netloc
            
            # 先尝试知名网站的完整域名
            known_domains = {
                'baidu': 'baidu.com',
                'google': 'google.com',
                'yahoo': 'yahoo.com',
                'bing': 'bing.com',
                'github': 'github.com',
                'stackoverflow': 'stackoverflow.com'
            }
            
            if original_domain in known_domains:
                # 使用已知的完整域名
                full_domain = known_domains[original_domain]
            else:
                # 对于未知域名，尝试添加.com
                full_domain = original_domain + '.com'
            
            # 重建URL
            url = f"{parsed_url.scheme}://{full_domain}{parsed_url.path}{parsed_url.query}{parsed_url.fragment}"
        
        # 发送请求获取网页内容
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = response.apparent_encoding
        
        # 使用智能内容解析器
        parser = SmartContentParser(response.text, url)
        title = parser.title
        content = parser.content
        title_xpath = parser.title_xpath
        content_xpath = parser.content_xpath
        
        # 提取域名
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        
        return jsonify({
            'success': True,
            'data': {
                'url': url,
                'domain': domain,
                'title': title,
                'content': content,
                'title_xpath': title_xpath,
                'content_xpath': content_xpath,
                'headers': dict(response.headers)
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/save_rule', methods=['POST'])
def save_rule():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json
    domain = data.get('domain', '')
    rule_name = data.get('rule_name', '')
    title_xpath = data.get('title_xpath', '')
    content_xpath = data.get('content_xpath', '')
    headers = data.get('headers', {})
    
    if not domain or not title_xpath or not content_xpath:
        return jsonify({'error': '缺少必要参数'}), 400
    
    try:
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO crawl_rules (domain, rule_name, title_xpath, content_xpath, headers) VALUES (?, ?, ?, ?, ?)',
            (domain, rule_name, title_xpath, content_xpath, json.dumps(headers))
        )
        conn.commit()
        conn.close()
        
        # 自动为该域名的未绑定数据绑定规则
        auto_bind_rules(domain)
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取规则列表API
@app.route('/api/rule_management', methods=['GET'])
def get_rules():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    rules = conn.execute('SELECT * FROM crawl_rules ORDER BY created_at DESC').fetchall()
    conn.close()
    
    # 转换为JSON格式
    result = []
    for rule in rules:
        result.append({
            'id': rule['id'],
            'name': rule['rule_name'],  # 这里需要和前端保持一致
            'url': rule['domain'],       # 这里需要和前端保持一致
            'title_xpath': rule['title_xpath'],
            'content_xpath': rule['content_xpath'],
            'headers': json.loads(rule['headers']) if rule['headers'] else {},
            'created_at': rule['created_at'],
            'updated_at': rule['updated_at'],
            'description': '',          # 添加默认值以匹配前端期望
            'category': ''              # 添加默认值以匹配前端期望
        })
    
    return jsonify({'success': True, 'rules': result})  # 修改为'rules'以匹配前端期望

# 创建规则API
@app.route('/api/rule_management', methods=['POST'])
def create_rule():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json
    name = data.get('name', '')
    url = data.get('url', '')
    title_xpath = data.get('title_xpath', '')
    content_xpath = data.get('content_xpath', '')
    description = data.get('description', '')  # 前端提供但数据库未使用
    category = data.get('category', '')        # 前端提供但数据库未使用
    headers = data.get('headers', {})
    
    if not name or not url:
        return jsonify({'error': '缺少必要参数'}), 400
    
    try:
        conn = get_db_connection()
        cursor = conn.execute(
            'INSERT INTO crawl_rules (domain, rule_name, title_xpath, content_xpath, headers) VALUES (?, ?, ?, ?, ?)',
            (url, name, title_xpath, content_xpath, json.dumps(headers))
        )
        conn.commit()
        rule_id = cursor.lastrowid
        conn.close()
        
        # 自动为该域名的未绑定数据绑定规则
        auto_bind_rules(url)
        
        # 返回创建的规则
        return jsonify({
            'success': True,
            'rule': {
                'id': rule_id,
                'name': name,
                'url': url,
                'title_xpath': title_xpath,
                'content_xpath': content_xpath,
                'headers': headers,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'description': description,
                'category': category
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取单个规则详情API
@app.route('/api/rule_management/<int:id>', methods=['GET'])
def get_rule(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    rule = conn.execute('SELECT * FROM crawl_rules WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if not rule:
        return jsonify({'error': '规则不存在'}), 404
    
    return jsonify({
        'success': True,
        'rule': {
            'id': rule['id'],
            'name': rule['rule_name'],
            'url': rule['domain'],
            'title_xpath': rule['title_xpath'],
            'content_xpath': rule['content_xpath'],
            'headers': json.loads(rule['headers']) if rule['headers'] else {},
            'created_at': rule['created_at'],
            'updated_at': rule['updated_at'],
            'description': '',
            'category': ''
        }
    })

# 更新规则API
@app.route('/api/rule_management/<int:rule_id>', methods=['PUT'])
def update_rule(rule_id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json
    # 同时支持两种参数名称（为了兼容性）
    domain = data.get('domain', '') or data.get('url', '')
    rule_name = data.get('rule_name', '') or data.get('name', '')
    title_xpath = data.get('title_xpath', '')
    content_xpath = data.get('content_xpath', '')
    headers = data.get('headers', {})
    
    if not domain or not title_xpath or not content_xpath:
        return jsonify({'error': '缺少必要参数'}), 400
    
    try:
        conn = get_db_connection()
        # 检查规则是否存在
        existing_rule = conn.execute('SELECT * FROM crawl_rules WHERE id = ?', (rule_id,)).fetchone()
        if not existing_rule:
            conn.close()
            return jsonify({'error': '规则不存在'}), 404
        
        conn.execute(
            'UPDATE crawl_rules SET domain = ?, rule_name = ?, title_xpath = ?, content_xpath = ?, headers = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (domain, rule_name, title_xpath, content_xpath, json.dumps(headers), rule_id)
        )
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取所有可用规则API（用于规则绑定）
@app.route('/api/available_rules', methods=['GET'])
def get_available_rules():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    rules = conn.execute('SELECT id, rule_name, domain FROM crawl_rules ORDER BY created_at DESC').fetchall()
    conn.close()
    
    # 转换为JSON格式
    result = []
    for rule in rules:
        result.append({
            'id': rule['id'],
            'name': rule['rule_name'],
            'domain': rule['domain']
        })
    
    return jsonify({'success': True, 'rules': result})

# 更新数据规则绑定API
@app.route('/api/data_repository/<int:item_id>/update_rule', methods=['PUT'])
def update_data_rule(item_id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json
    rule_id = data.get('rule_id')
    
    try:
        conn = get_db_connection()
        
        if rule_id:
            # 获取规则信息
            rule = conn.execute('SELECT id, rule_name FROM crawl_rules WHERE id = ?', (rule_id,)).fetchone()
            if not rule:
                conn.close()
                return jsonify({'error': '规则不存在'}), 404
            
            # 更新数据的规则绑定
            conn.execute(
                'UPDATE data_repository SET rule_id = ?, rule_name = ? WHERE id = ?',
                (rule_id, rule['rule_name'], item_id)
            )
        else:
            # 取消规则绑定
            conn.execute(
                'UPDATE data_repository SET rule_id = NULL, rule_name = NULL WHERE id = ?',
                (item_id,)
            )
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 删除规则API
@app.route('/api/rule_management/<int:rule_id>', methods=['DELETE'])
def delete_rule(rule_id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        # 检查规则是否存在
        existing_rule = conn.execute('SELECT * FROM crawl_rules WHERE id = ?', (rule_id,)).fetchone()
        if not existing_rule:
            conn.close()
            return jsonify({'error': '规则不存在'}), 404
        
        conn.execute('DELETE FROM crawl_rules WHERE id = ?', (rule_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 批量删除规则API
@app.route('/api/rule_management/batch_delete', methods=['DELETE'])
def batch_delete_rules():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        rule_ids = request.json.get('rule_ids', [])
        if not rule_ids or not isinstance(rule_ids, list):
            return jsonify({'error': '请提供有效的规则ID列表'}), 400
        
        conn = get_db_connection()
        # 批量删除规则
        conn.execute('DELETE FROM crawl_rules WHERE id IN ({})'.format(','.join('?' for _ in rule_ids)), rule_ids)
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'deleted_count': len(rule_ids)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 复制规则API
@app.route('/api/rule_management/<int:rule_id>/copy', methods=['POST'])
def copy_rule(rule_id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        # 获取原规则
        existing_rule = conn.execute('SELECT * FROM crawl_rules WHERE id = ?', (rule_id,)).fetchone()
        if not existing_rule:
            conn.close()
            return jsonify({'error': '规则不存在'}), 404
        
        # 复制规则，添加"_copy"后缀
        new_rule_name = f"{existing_rule['rule_name']}_copy" if existing_rule['rule_name'] else f"{existing_rule['domain']}_copy"
        
        cursor = conn.execute(
            'INSERT INTO crawl_rules (domain, rule_name, title_xpath, content_xpath, headers) VALUES (?, ?, ?, ?, ?)',
            (existing_rule['domain'], new_rule_name, existing_rule['title_xpath'], existing_rule['content_xpath'], existing_rule['headers'])
        )
        conn.commit()
        new_rule_id = cursor.lastrowid
        conn.close()
        
        return jsonify({'success': True, 'rule_id': new_rule_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取深采内容列表API
@app.route('/api/details_management', methods=['GET'])
def get_details_management():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        query = 'SELECT * FROM crawl_content ORDER BY crawled_at DESC'
        content_list = conn.execute(query).fetchall()
        conn.close()
        
        # 转换为JSON格式
        result = []
        for item in content_list:
            result.append({
                'id': item['id'],
                'repository_id': item['repository_id'],
                'title': item['title'],
                'content': item['content'],
                'url': item['url'],
                'domain': item['domain'],
                'crawled_at': item['crawled_at'],
                'status': item['status']
            })
        
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 获取深采内容详情API
@app.route('/api/details_management/<int:id>', methods=['GET'])
def get_details_by_id(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        item = conn.execute('SELECT * FROM crawl_content WHERE id = ?', (id,)).fetchone()
        conn.close()
        
        if not item:
            return jsonify({'error': '内容不存在'}), 404
        
        # 转换为JSON格式
        result = {
            'id': item['id'],
            'repository_id': item['repository_id'],
            'title': item['title'],
            'content': item['content'],
            'url': item['url'],
            'domain': item['domain'],
            'crawled_at': item['crawled_at'],
            'status': item['status']
        }
        
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 修改深采内容API
@app.route('/api/details_management/<int:id>', methods=['PUT'])
def update_details(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json
    title = data.get('title', '')
    content = data.get('content', '')
    status = data.get('status', '')
    
    try:
        conn = get_db_connection()
        # 检查内容是否存在
        existing_item = conn.execute('SELECT * FROM crawl_content WHERE id = ?', (id,)).fetchone()
        if not existing_item:
            conn.close()
            return jsonify({'error': '内容不存在'}), 404
        
        # 更新内容
        update_fields = []
        update_params = []
        
        if title:
            update_fields.append('title = ?')
            update_params.append(title)
        if content:
            update_fields.append('content = ?')
            update_params.append(content)
        if status:
            update_fields.append('status = ?')
            update_params.append(status)
        
        if not update_fields:
            return jsonify({'error': '没有提供要更新的字段'}), 400
        
        # 构建UPDATE查询
        query = f"UPDATE crawl_content SET {', '.join(update_fields)} WHERE id = ?"
        update_params.append(id)
        conn.execute(query, update_params)
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 删除深采内容API
@app.route('/api/details_management/<int:id>', methods=['DELETE'])
def delete_details(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        # 检查内容是否存在
        existing_item = conn.execute('SELECT * FROM crawl_content WHERE id = ?', (id,)).fetchone()
        if not existing_item:
            conn.close()
            return jsonify({'error': '内容不存在'}), 404
        
        conn.execute('DELETE FROM crawl_content WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 深度采集内容管理API - 获取内容列表（带筛选）
@app.route('/api/crawl_content', methods=['GET'])
def get_crawl_content():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        keyword = request.args.get('keyword', '')
        domain = request.args.get('domain', '')
        status = request.args.get('status', '')
        date = request.args.get('date', '')
        
        conn = get_db_connection()
        
        # 构建查询条件
        query = 'SELECT * FROM crawl_content WHERE 1=1'
        params = []
        
        if keyword:
            query += ' AND (title LIKE ? OR content LIKE ?)'
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        if domain:
            query += ' AND domain LIKE ?'
            params.append(f'%{domain}%')
        
        if status:
            query += ' AND status = ?'
            params.append(status)
        
        if date:
            query += ' AND DATE(crawled_at) = ?'
            params.append(date)
        
        query += ' ORDER BY crawled_at DESC'
        
        content_list = conn.execute(query, params).fetchall()
        conn.close()
        
        # 转换为JSON格式
        result = []
        for item in content_list:
            result.append({
                'id': item['id'],
                'data_repository_id': item['repository_id'],
                'title': item['title'],
                'content': item['content'],
                'url': item['url'],
                'domain': item['domain'],
                'created_at': item['crawled_at'],
                'status': item['status']
            })
        
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 深度采集内容管理API - 获取单个内容详情
@app.route('/api/crawl_content/<int:id>', methods=['GET'])
def get_crawl_content_by_id(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        conn = get_db_connection()
        item = conn.execute('SELECT * FROM crawl_content WHERE id = ?', (id,)).fetchone()
        conn.close()
        
        if not item:
            return jsonify({'error': '内容不存在'}), 404
        
        # 转换为JSON格式
        result = {
            'id': item['id'],
            'data_repository_id': item['repository_id'],
            'title': item['title'],
            'content': item['content'],
            'url': item['url'],
            'domain': item['domain'],
            'created_at': item['crawled_at'],
            'status': item['status']
        }
        
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 深度采集内容管理API - 批量删除
@app.route('/api/crawl_content/delete', methods=['POST'])
def delete_crawl_content_batch():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    try:
        content_ids = request.json.get('ids', [])
        if not content_ids or not isinstance(content_ids, list):
            return jsonify({'error': '请提供有效的内容ID列表'}), 400
        
        conn = get_db_connection()
        
        # 批量删除内容
        placeholders = ','.join('?' * len(content_ids))
        conn.execute(f'DELETE FROM crawl_content WHERE id IN ({placeholders})', content_ids)
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'deleted_count': len(content_ids)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)