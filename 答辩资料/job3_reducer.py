# -*- coding: utf-8 -*-
"""
MapReduce Job 3: 出版社图书数量统计
Reducer: 统计每个出版社的图书总数，按数量降序输出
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
        pub, _ = parts
        counts[pub] += 1

for pub, cnt in sorted(counts.items(), key=lambda x: -x[1]):
    print(f'{pub}\t{cnt}')
