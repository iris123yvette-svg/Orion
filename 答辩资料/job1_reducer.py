# -*- coding: utf-8 -*-
"""
MapReduce Job 1: 各分类图书数量统计
Reducer: 统计每个分类的图书总数
"""
import sys
from collections import defaultdict

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

counts = defaultdict(int)
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split('\t')
    if len(parts) == 2:
        cat, _ = parts
        counts[cat] += 1

for cat, cnt in sorted(counts.items(), key=lambda x: -x[1]):
    print(f'{cat}\t{cnt}')
