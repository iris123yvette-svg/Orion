# -*- coding: utf-8 -*-
"""
MapReduce Job 2: 各分类价格统计（均值、最值）
Mapper: 输出 <category, now_price>
输入: book_name,now_price,original_price,discount,comment_count,authors,publisher,publish_date,category
"""
import sys
import csv

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

reader = csv.reader(sys.stdin)
header = next(reader)  # 跳过表头

for row in reader:
    if len(row) >= 9:
        category = row[8].strip()
        price_str = row[1].strip()
        try:
            price = float(price_str)
            if price > 0 and category:
                print(f'{category}\t{price}')
        except:
            continue
