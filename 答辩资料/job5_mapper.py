# -*- coding: utf-8 -*-
"""
MapReduce Job 5: 图书热度分析（评论量分档统计）
功能：按评论数分档，统计各档的图书数量、均价、总评论数
分档标准：
  - 热门图书（hot）:    评论数 >= 100000
  - 高评论（high）:     10000 <= 评论数 < 100000
  - 中评论（medium）:   1000  <= 评论数 < 10000
  - 低评论（low）:      1     <= 评论数 < 1000
  - 零评论（zero）:     评论数 == 0
输入: book_name,now_price,original_price,discount,comment_count,authors,publisher,publish_date,category
"""
import sys
import csv

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

def get_tier(comment_str):
    try:
        n = int(comment_str.strip())
        if n >= 100000:
            return 'hot'
        elif n >= 10000:
            return 'high'
        elif n >= 1000:
            return 'medium'
        elif n >= 1:
            return 'low'
        else:
            return 'zero'
    except:
        return 'zero'

reader = csv.reader(sys.stdin)
header = next(reader)

for row in reader:
    if len(row) >= 5:
        comment_str = row[4].strip()
        price_str = row[1].strip()
        try:
            price = float(price_str)
            tier = get_tier(comment_str)
            print(f'{tier}\t{price}')
        except:
            continue
