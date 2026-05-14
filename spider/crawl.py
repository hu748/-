# 导入requests库，用于发送HTTP请求
import requests
# 导入BeautifulSoup库，用于解析HTML页面
from bs4 import BeautifulSoup
# 导入pandas库，用于数据处理和CSV导出
import pandas as pd
# 导入os模块，用于文件路径操作
import os
# 导入datetime模块，用于生成时间戳
from datetime import datetime

# 定义数据存储目录，获取上一级目录下的data文件夹
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
# 创建数据目录，如果已存在则不报错
os.makedirs(DATA_DIR, exist_ok=True)


# 定义爬取HackerNews新闻的函数
def crawl_news():
    # 设置目标网站URL
    url = 'https://news.ycombinator.com/'
    # 设置请求头，模拟浏览器访问防止被拦截
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    # 发送GET请求获取网页内容
    response = requests.get(url, headers=headers)
    # 使用BeautifulSoup解析HTML，使用html.parser解析器
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 初始化空列表存储爬取的数据
    items = []
    # 遍历所有class为athing的tr标签（每条新闻）
    for tr in soup.find_all('tr', class_='athing'):
        try:
            # 查找标题元素
            title_elem = tr.find('span', class_='titleline')
            # 如果找到标题元素
            if title_elem:
                # 查找标题中的链接
                link = title_elem.find('a')
                # 如果找到链接
                if link:
                    # 获取链接文本（新闻标题），去除首尾空白
                    title = link.get_text(strip=True)
                    # 获取链接地址，默认为空字符串
                    href = link.get('href', '')
                    # 将数据添加到列表中
                    items.append({
                        'title': title,
                        'url': href,
                        'source': 'HackerNews',
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    })
        except:
            # 出现异常时跳过当前条目，继续处理下一条
            continue
    
    # 将数据列表转换为pandas DataFrame
    df = pd.DataFrame(items)
    # 构造CSV文件名，包含时间戳
    filename = os.path.join(DATA_DIR, f'news_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    # 将DataFrame保存为CSV文件，不保存索引，使用utf-8-sig编码
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    # 返回字典格式的数据和文件路径
    return df.to_dict('records'), filename


# 定义爬取名言的函数
def crawl_quotes():
    # 设置目标网站URL
    url = 'https://quotes.toscrape.com/'
    # 设置请求头，模拟浏览器访问
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    # 发送GET请求获取网页内容
    response = requests.get(url, headers=headers)
    # 使用BeautifulSoup解析HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 初始化空列表存储爬取的数据
    items = []
    # 遍历所有class为quote的div标签（每条名言）
    for div in soup.find_all('div', class_='quote'):
        try:
            # 获取名言文本，去除首尾空白
            text = div.find('span', class_='text').get_text(strip=True)
            # 获取作者名，去除首尾空白
            author = div.find('small', class_='author').get_text(strip=True)
            # 获取所有标签并提取文本
            tags = [tag.get_text(strip=True) for tag in div.find_all('a', class_='tag')]
            # 将数据添加到列表中，标签用逗号连接
            items.append({
                'quote': text,
                'author': author,
                'tags': ', '.join(tags),
                'source': 'QuotesToScrape',
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        except:
            # 出现异常时跳过当前条目
            continue
    
    # 将数据列表转换为pandas DataFrame
    df = pd.DataFrame(items)
    # 构造CSV文件名，包含时间戳
    filename = os.path.join(DATA_DIR, f'quotes_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    # 将DataFrame保存为CSV文件
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    # 返回字典格式的数据和文件路径
    return df.to_dict('records'), filename


# 定义爬取书籍的函数
def crawl_books():
    # 设置目标网站URL
    url = 'https://books.toscrape.com/'
    # 设置请求头，模拟浏览器访问
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    # 发送GET请求获取网页内容
    response = requests.get(url, headers=headers)
    # 使用BeautifulSoup解析HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 初始化空列表存储爬取的数据
    items = []
    # 遍历所有class为product_pod的article标签（每本书）
    for article in soup.find_all('article', class_='product_pod'):
        try:
            # 获取书籍标题，从h3标签下的a标签的title属性获取
            title = article.h3.a.get('title', '')
            # 获取价格文本，去除首尾空白
            price = article.find('p', class_='price_color').get_text(strip=True)
            # 获取评分，从p标签的class属性第二个元素获取
            rating = article.p.get('class', [''])[1] if article.p else ''
            # 将数据添加到列表中，价格去除英镑符号
            items.append({
                'title': title,
                'price': price.replace('£', ''),
                'rating': rating,
                'source': 'BooksToScrape',
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
        except:
            # 出现异常时跳过当前条目
            continue
    
    # 将数据列表转换为pandas DataFrame
    df = pd.DataFrame(items)
    # 构造CSV文件名，包含时间戳
    filename = os.path.join(DATA_DIR, f'books_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
    # 将DataFrame保存为CSV文件
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    # 返回字典格式的数据和文件路径
    return df.to_dict('records'), filename
