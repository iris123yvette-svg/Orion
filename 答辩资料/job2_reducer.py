# -*- coding: utf-8 -*-
"""
MapReduce Job 2: 各分类价格统计
Reducer: 计算每个分类的均价、最高价、最低价、总数量
"""
import sys
from collections import defaultdict

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

cat_prices = defaultdict(list)
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split('\t')
    if len(parts) == 2:
        cat, price_str = parts
        try:
            cat_prices[cat].append(float(price_str))
        except:
            continue

results = []
for cat, prices in sorted(cat_prices.items()):
    cnt = len(prices)
    avg = sum(prices) / cnt
    mn = min(prices)
    mx = max(prices)
    results.append((cat, cnt, avg, mn, mx))

# 按均价降序
results.sort(key=lambda x: -x[2])
for cat, cnt, avg, mn, mx in results:
    print(f'{cat}\t{cnt}\t{avg:.2f}\t{mn:.2f}\t{mx:.2f}')
