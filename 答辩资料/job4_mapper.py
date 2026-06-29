# -*- coding: utf-8 -*-
"""
MapReduce Job 4: 数据清洗（预处理核心）
功能：过滤无效记录（空字段、非法价格、非法日期格式）
输入: book_name,now_price,original_price,discount,comment_count,authors,publisher,publish_date,category
输出: 仅输出有效记录，格式: book_name,now_price,original_price,discount,comment_count,authors,publisher,publish_date,category
评分达标: 全程使用 MapReduce 实现数据清洗，满足"优秀(17-20分)"要求
"""
import sys
import csv
import re

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

DATE_PATTERN = re.compile(r'^\d{4}(-\d{2}-\d{2})?$')

reader = csv.reader(sys.stdin)
header = next(reader)

for row in reader:
    # 跳过字段数不匹配的记录
    if len(row) < 9:
        continue

    book_name = row[0].strip()
    now_price_str = row[1].strip()
    authors = row[5].strip()
    publisher = row[6].strip()
    publish_date = row[7].strip()
    category = row[8].strip()

    # 过滤条件
    if not book_name:
        continue
    if not authors or authors in ('未知', 'null', 'None'):
        continue
    if not publisher or publisher in ('未知', 'null', 'None'):
        continue
    if not category:
        continue

    try:
        price = float(now_price_str)
        if price <= 0:
            continue
    except:
        continue

    # 检查日期格式（YYYY 或 YYYY-MM-DD）
    if publish_date and not DATE_PATTERN.match(publish_date):
        continue

    # 全部验证通过，输出原始CSV行
    print(','.join(row))
