# -*- coding: utf-8 -*-
"""
MapReduce Job 1: 各分类图书数量统计
Mapper: 输出 <category, 1>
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
        if category:
            print(f'{category}\t1')
