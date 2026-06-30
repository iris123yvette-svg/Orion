#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度数据清洗 - 找出所有脏数据并清洗
"""

import csv
import re
import shutil

input_file = r'C:\Users\34390\Desktop\dangdang_project\dangdang_books_final.csv'
output_file = r'C:\Users\34390\Desktop\dangdang_project\dangdang_books_final.csv'

print("=" * 60)
print("深度数据清洗")
print("=" * 60)

with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

total = len(rows)
print(f"\n总记录数: {total}")

# 定义脏数据模式
dirty_patterns = {
    'hash': re.compile(r'^#+$'),           # ###########
    'unknown': re.compile(r'^未知'),        # 未知 / 未知日期
    'slash_only': re.compile(r'^/$'),       # 只有 /
    'fffd': re.compile(r'\ufffd'),          # U+FFFD 乱码
}

# 检查所有字段的问题
issues = []
for i, row in enumerate(rows):
    row_issues = []
    
    # 检查每个关键字段
    for field in ['book_name', 'now_price', 'authors', 'publisher', 'publish_date']:
        val = row.get(field, '').strip()
        
        # 空值
        if not val:
            row_issues.append(f"{field}=空")
            continue
        
        # 垃圾数据
        if dirty_patterns['hash'].search(val):
            row_issues.append(f"{field}={val}(垃圾)")
        
        if dirty_patterns['unknown'].search(val):
            row_issues.append(f"{field}={val}")
        
        if dirty_patterns['fffd'].search(val):
            row_issues.append(f"{field}含乱码")
    
    if row_issues:
        issues.append((i+1, row_issues))

print(f"\n发现 {len(issues)} 行有问题数据:")
for line_num, issue_list in issues[:30]:
    print(f"  行 {line_num}: {', '.join(issue_list)}")

if len(issues) > 30:
    print(f"  ... 还有 {len(issues)-30} 行")

# 清洗：丢弃任何有关键字段问题的行
cleaned_rows = []
removed_count = 0

for i, row in enumerate(rows):
    should_remove = False
    
    for field in ['book_name', 'now_price', 'authors', 'publisher', 'publish_date']:
        val = row.get(field, '').strip()
        
        # 空值 → 丢弃
        if not val:
            should_remove = True
            break
        
        # 垃圾数据 → 丢弃
        if dirty_patterns['hash'].search(val):
            should_remove = True
            break
        
        if dirty_patterns['unknown'].search(val):
            should_remove = True
            break
        
        if dirty_patterns['fffd'].search(val):
            should_remove = True
            break
    
    if should_remove:
        removed_count += 1
    else:
        cleaned_rows.append(row)

print(f"\n{'=' * 60}")
print("清洗结果:")
print(f"  原始: {total} 条")
print(f"  删除: {removed_count} 条 (含垃圾数据/空值/乱码)")
print(f"  保留: {len(cleaned_rows)} 条")

# 备份后保存
backup_file = input_file.replace('.csv', '_before_deep_clean.csv')
shutil.copy2(input_file, backup_file)

with open(output_file, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(cleaned_rows)

print(f"\n已保存: {output_file}")
print(f"备份: {backup_file}")

# 验证：再跑一次检查
print(f"\n{'=' * 60}")
print("验证清洗结果...")

with open(output_file, 'r', encoding='utf-8') as f:
    reader2 = csv.DictReader(f)
    rows2 = list(reader2)

verify_issues = 0
for i, row in enumerate(rows2):
    for field in ['book_name', 'now_price', 'authors', 'publisher', 'publish_date']:
        val = row.get(field, '').strip()
        if not val or dirty_patterns['hash'].search(val) or dirty_patterns['unknown'].search(val) or dirty_patterns['fffd'].search(val):
            verify_issues += 1

if verify_issues == 0:
    print(f"[OK] 清洗完成！{len(cleaned_rows)}条数据全部干净")
else:
    print(f"[WARN] 仍有 {verify_issues} 个问题待处理")
