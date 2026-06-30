# -*- coding: utf-8 -*-
"""
当当网图书数据采集爬虫
从头实现的干净版本，支持多分类翻页爬取
"""
import csv
import random
import time
import requests
from bs4 import BeautifulSoup

# ============ 配置 ============
CSV_FILE = r'C:\Users\34390\Desktop\dangdang_books.csv'
HEADERS_LIST = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
]
BASE_URL = 'https://search.dangdang.com/'

# 爬取分类列表（名称, 当当分类ID, 每分类目标页数）
BATCH = [
    ('xiaoshuo',  '01.10.00.00.00.00', 1000),
    ('wenxue',    '01.10.00.00.00.00', 1000),
    ('keji',      '01.10.00.00.00.00', 1000),
    ('meishi',    '01.10.00.00.00.00', 1000),
    ('meirong',   '01.11.00.00.00.00', 1000),
    ('lvyou',     '01.12.00.00.00.00', 1000),
    ('lishi',     '01.09.00.00.00.00', 1000),
    ('qinggan',   '01.38.00.00.00.00', 1000),
    ('sanwen',    '01.54.00.00.00.00', 1000),
    ('shenghuo',  '05.00.00.00.00.00', 1000),
]

MAX_RETRIES = 3        # 每次请求最大重试次数
REQUEST_INTERVAL = 1.2  # 请求间隔（秒）


# ============ 工具函数 ============
def get_headers():
    """随机选取一个 User-Agent"""
    return {'User-Agent': random.choice(HEADERS_LIST)}


def fetch_page(path_id, page):
    """
    请求单页内容
    path_id : 当当分类路径，如 '01.10.00.00.00.00'
    page    : 页码（从1开始）
    """
    params = {
        'category_path': path_id,
        'page_index': str(page),
    }
    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(
                BASE_URL,
                params=params,
                headers=get_headers(),
                timeout=15
            )
            # 当当网页面编码为 gb2312/gbk
            resp.encoding = 'gb2312'
            if resp.status_code == 200 and len(resp.text) > 500:
                return resp.text
        except Exception as e:
            print(f'  [请求失败] 第{attempt+1}次重试 - {e}')
            time.sleep(3)
    return None


def parse_books(html, category):
    """
    解析单页图书列表
    返回图书字典列表
    """
    books = []
    soup = BeautifulSoup(html, 'html.parser')
    items = soup.select('ul.list_shop li')

    if not items:
        # 尝试备用选择器
        items = soup.select('li.line')
    if not items:
        items = soup.select('div.line')

    for item in items:
        # ---- 书名 ----
        name_tag = (
            item.select_one('a.title') or
            item.select_one('a[title]') or
            item.select_one('a')
        )
        book_name = name_tag.get('title', '').strip() if name_tag else ''
        if not book_name:
            continue

        # ---- 价格 ----
        price_tag = item.select_one('span.search_now_price')
        now_price = price_tag.get_text(strip=True).replace('¥', '').replace('元', '') if price_tag else ''

        # ---- 划线价（原价）----
        price_tag2 = item.select_one('span.search_pre_price')
        old_price = price_tag2.get_text(strip=True).replace('¥', '').replace('元', '') if price_tag2 else ''

        # ---- 折扣 ----
        discount_tag = item.select_one('span.search_discount')
        discount = discount_tag.get_text(strip=True) if discount_tag else ''

        # ---- 评论数 ----
        comment_tag = item.select_one('a.search_comment_num')
        comment_count = comment_tag.get_text(strip=True).replace('条评论', '').replace('条', '') if comment_tag else '0'

        # ---- 作者 & 出版社 & 出版日期（在同一行）----
        info_tag = item.select_one('p.search_book_author')
        author = ''
        publisher = ''
        publish_date = ''

        if info_tag:
            texts = info_tag.get_text(separator='|').split('|')
            for t in texts:
                t = t.strip()
                if not t:
                    continue
                # 作者：以"/"开头的通常是作者
                if t.startswith('/'):
                    author = t.lstrip('/').strip()
                # 出版社：包含"出版社"字样
                elif '出版社' in t:
                    publisher = t.replace('出版社', '').strip() + '出版社'
                # 出版日期：年份在1900-2030之间
                elif any(str(y) in t for y in range(2010, 2030)):
                    publish_date = t.strip()

        books.append({
            'book_name':    book_name,
            'now_price':    now_price,
            'old_price':    old_price,
            'discount':     discount,
            'comment_count': comment_count,
            'author':       author,
            'publisher':    publisher,
            'publish_date': publish_date,
            'category':     category,
        })

    return books


def save_to_csv(book, csv_file):
    """追加单条记录到 CSV"""
    fieldnames = ['book_name', 'now_price', 'old_price', 'discount',
                  'comment_count', 'author', 'publisher', 'publish_date', 'category']
    file_exists = __import__('os').path.exists(csv_file)
    with open(csv_file, 'a', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(book)


# ============ 主爬取逻辑 ============
def crawl_category(name, path_id, max_pages):
    """
    爬取单个分类
    name      : 分类中文名
    path_id   : 当当分类路径
    max_pages : 最大爬取页数
    """
    total_saved = 0
    empty_pages = 0   # 连续空页数（用于提前结束）

    for page in range(1, max_pages + 1):
        print(f'  [{name}] 第 {page}/{max_pages} 页 ...', end=' ')
        html = fetch_page(path_id, page)

        if html is None:
            print('请求失败')
            empty_pages += 1
            if empty_pages >= 3:
                print(f'  [{name}] 连续3页失败，切换分类')
                break
            continue

        books = parse_books(html, name)
        page_saved = 0

        for book in books:
            save_to_csv(book, CSV_FILE)
            page_saved += 1
            total_saved += 1

        if page_saved == 0:
            empty_pages += 1
            print('0 条（空页）')
            if empty_pages >= 3:
                print(f'  [{name}] 已无更多数据，结束')
                break
        else:
            empty_pages = 0
            print(f'获取 {page_saved} 条')

        # 请求间隔，避免被封
        time.sleep(REQUEST_INTERVAL + random.uniform(0, 0.8))

    print(f'  [{name}] 完成，累计获取 {total_saved} 条\n')
    return total_saved


# ============ 入口 ============
if __name__ == '__main__':
    print('=' * 50)
    print('当当网图书数据采集')
    print('=' * 50)

    # 初始化 CSV（清空旧数据）
    with open(CSV_FILE, 'w', newline='', encoding='utf-8-sig') as f:
        pass
    print(f'CSV 文件已初始化: {CSV_FILE}\n')

    grand_total = 0

    for name, path_id, max_pages in BATCH:
        print(f'>> 开始爬取: {name}  (分类ID={path_id}, 最大页数={max_pages})')
        count = crawl_category(name, path_id, max_pages)
        grand_total += count

    print('=' * 50)
    print(f'全部完成！累计采集: {grand_total} 条')
    print(f'数据保存至: {CSV_FILE}')
    print('=' * 50)
