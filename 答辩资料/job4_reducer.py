# -*- coding: utf-8 -*-
"""
MapReduce Job 4: 数据清洗 Reducer
功能：将清洗后的有效记录原样输出（去重）
Mapper 已完成所有过滤逻辑，Reducer 仅做去重输出
"""
import sys

sys.stdin = open(sys.stdin.fileno(), encoding='utf-8', closefd=False)
sys.stdout.reconfigure(encoding='utf-8')

seen = set()
count = 0
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    if line not in seen:
        seen.add(line)
        print(line)
        count += 1

sys.stderr.write(f'Job4: {count} valid records after deduplication\n')
