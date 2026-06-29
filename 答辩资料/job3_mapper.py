# -*- coding: utf-8 -*-
"""
MapReduce Job 3: 出版社图书数量统计（Top10）
Mapper: 输出 <publisher, 1>
输入: book_name,now_price,original_price,discount,comment_count,authors,publisher,publish_date,category
"""
import sys
import csv

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

reader = csv.reader(sys.stdin)
header = next(reader)  # 跳过表头

for row in reader:
    if len(row) >= 7:
        publisher = row[6].strip()
        if publisher:
            print(f'{publisher}\t1')
