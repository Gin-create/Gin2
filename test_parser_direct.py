from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse

# 复制SmartContentParser类的实现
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
            pattern = re.compile(selector.replace('[class*="', '').replace('"]', ''), re.IGNORECASE)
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
                class_name = tag.replace('div[class*="', '').replace('"]', '')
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

# 测试HTML内容（模拟一个新闻页面）
test_html = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能内容分析技术的应用与发展 - 科技新闻网</title>
    <meta name="title" content="智能内容分析技术的应用与发展">
    <meta name="description" content="本文介绍了智能内容分析技术在各个领域的应用，以及未来的发展趋势。">
    <meta property="og:title" content="智能内容分析技术的应用与发展">
    <meta property="og:description" content="本文介绍了智能内容分析技术在各个领域的应用，以及未来的发展趋势。">
    <meta property="twitter:title" content="智能内容分析技术的应用与发展">
    <meta property="twitter:description" content="本文介绍了智能内容分析技术在各个领域的应用，以及未来的发展趋势。">
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 0; }
        header { background-color: #f0f0f0; padding: 20px; }
        .logo { font-size: 24px; font-weight: bold; }
        nav { background-color: #333; color: white; padding: 10px; }
        nav a { color: white; text-decoration: none; margin: 0 10px; }
        main { max-width: 800px; margin: 20px auto; padding: 0 20px; }
        h1 { color: #333; }
        .article-content { line-height: 1.6; }
        .ad { background-color: #ff0; padding: 10px; margin: 20px 0; }
        footer { background-color: #f0f0f0; padding: 20px; text-align: center; margin-top: 40px; }
    </style>
</head>
<body>
    <header>
        <div class="logo">科技新闻网</div>
    </header>
    <nav>
        <a href="/">首页</a>
        <a href="/news">新闻</a>
        <a href="/tech">科技</a>
        <a href="/about">关于我们</a>
    </nav>
    <main>
        <h1>智能内容分析技术的应用与发展</h1>
        <div class="article-content">
            <p>随着人工智能技术的不断发展，智能内容分析技术在各个领域的应用越来越广泛。</p>
            <p>智能内容分析技术可以帮助企业更好地理解用户需求，提高内容推荐的准确性，增强用户体验。</p>
            <p>在新闻媒体领域，智能内容分析技术可以自动识别新闻主题、情感倾向，帮助编辑快速筛选和整理新闻内容。</p>
            <p>在电商领域，智能内容分析技术可以分析用户评论，了解用户对产品的反馈，帮助企业改进产品和服务。</p>
            <p>在金融领域，智能内容分析技术可以分析市场新闻、社交媒体信息，帮助投资者做出更明智的投资决策。</p>
            <p>未来，随着深度学习技术的不断进步，智能内容分析技术的准确性和效率将进一步提高，应用领域也将更加广泛。</p>
        </div>
        <div class="ad">广告：人工智能培训课程，报名即送学习资料！</div>
    </main>
    <footer>
        <p>版权所有 © 2023 科技新闻网</p>
        <p>本文来源：科技新闻网 | 发布时间：2023-12-06</p>
        <p>分享到：微信 | 微博 | QQ空间</p>
    </footer>
    <script>
        // 一些JavaScript代码
        console.log("页面加载完成");
    </script>
</body>
</html>
'''

# 测试URL
test_url = 'https://www.example.com/news/ai-content-analysis'

print("测试智能内容分析器")
print("=" * 50)

# 创建解析器实例
parser = SmartContentParser(test_html, test_url)

# 输出测试结果
print(f"URL: {test_url}")
print(f"域名: {parser.domain}")
print(f"标题: {parser.title}")
print(f"标题XPath: {parser.title_xpath}")
print(f"内容: {parser.content}")
print(f"内容XPath: {parser.content_xpath}")

print("\n" + "=" * 50)
print("测试完成！")