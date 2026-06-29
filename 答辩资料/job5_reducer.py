# -*- coding: utf-8 -*-
"""
MapReduce Job 5: 图书热度分析 Reducer
输出各档的统计信息：档位、图书数量、总评论数、均价、最高价、最低价
"""
import sys
from collections import defaultdict

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

# tier -> (count, total_price, min_price, max_price)
tier_stats = defaultdict(lambda: [0, 0.0, float('inf'), 0.0])
tier_names = {
    'hot': '热门图书(≥10万评论)',
    'high': '高评论(1-10万)',
    'medium': '中评论(1千-1万)',
    'low': '低评论(1-1千)',
    'zero': '零评论'
}

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split('\t')
    if len(parts) == 2:
        tier, price_str = parts
        try:
            price = float(price_str)
            tier_stats[tier][0] += 1
            tier_stats[tier][1] += price
            if price < tier_stats[tier][2]:
                tier_stats[tier][2] = price
            if price > tier_stats[tier][3]:
                tier_stats[tier][3] = price
        except:
            continue

# 按评论量从高到低输出
order = ['hot', 'high', 'medium', 'low', 'zero']
for tier in order:
    if tier in tier_stats:
        cnt, total, mn, mx = tier_stats[tier]
        avg = total / cnt if cnt > 0 else 0
        name = tier_names.get(tier, tier)
        print(f'{name}\t{cnt}\t{avg:.2f}\t{mn:.2f}\t{mx:.2f}')
