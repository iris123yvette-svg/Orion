# -*- coding: utf-8 -*-
"""
当当图书数据分析 - Python Matplotlib 可视化
依赖: pip install matplotlib pandas
运行后同时弹出5张图表窗口
"""
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False

# ---- 读取数据 ----
CSV_PATH = r'C:\Users\34390\Desktop\dangdang_project\dangdang_books_final.csv'

try:
    df = pd.read_csv(CSV_PATH, encoding='utf-8-sig')
except Exception:
    try:
        df = pd.read_csv(CSV_PATH, encoding='utf-8')
    except Exception as e:
        print(f'无法读取CSV文件: {e}')
        exit(1)

print(f'读取数据: {len(df)} 条')

# ---- 评论分档 ----
def get_tier(c):
    if c == 0: return '零评论(=0)'
    elif c <= 1000: return '低评论(1~1k)'
    elif c <= 10000: return '中评论(1k~1w)'
    elif c <= 100000: return '高评论(1w~10w)'
    else: return '热门(≥10w)'

df['comment_tier'] = df['comment_count'].apply(get_tier)
tier_order = ['零评论(=0)', '低评论(1~1k)', '中评论(1k~1w)', '高评论(1w~10w)', '热门(≥10w)']
tier_stats = df.groupby('comment_tier').agg(
    count=('comment_count', 'count'),
    avg_price=('now_price', 'mean')
).reindex(tier_order)

# ---- 价格区间 ----
bins = [0, 20, 40, 60, 80, 100, 200, 500, 10000]
labels_bins = ['0~20', '20~40', '40~60', '60~80', '80~100', '100~200', '200~500', '≥500']
df['price_bin'] = pd.cut(df['now_price'], bins=bins, labels=labels_bins, right=False)
price_dist = df['price_bin'].value_counts().reindex(labels_bins).fillna(0)

# ==================== 图1: 分类图书数量分布（Top 10 饼图）====================
fig1, ax1 = plt.subplots(figsize=(10, 8))
cat_counts = df['category'].value_counts().head(10)
colors = plt.cm.Set3(range(len(cat_counts)))
wedges, texts, autotexts = ax1.pie(
    cat_counts.values, labels=cat_counts.index,
    autopct='%1.1f%%', colors=colors, startangle=90,
    textprops={'fontsize': 10}
)
ax1.set_title('图书分类分布 Top 10（Pie Chart）', fontsize=14, fontweight='bold')
fig1.tight_layout()

# ==================== 图2: 各分类图书均价对比（柱状图）====================
fig2, ax2 = plt.subplots(figsize=(12, 6))
price_by_cat = df.groupby('category')['now_price'].agg(['mean', 'count'])
price_by_cat = price_by_cat[price_by_cat['count'] >= 100].sort_values('mean', ascending=False)
bars2 = ax2.bar(price_by_cat.index, price_by_cat['mean'], color='steelblue', edgecolor='white')
ax2.set_xlabel('分类', fontsize=11)
ax2.set_ylabel('均价（元）', fontsize=11)
ax2.set_title('各分类图书均价对比（Bar Chart）', fontsize=14, fontweight='bold')
ax2.tick_params(axis='x', rotation=45)
for bar, val in zip(bars2, price_by_cat['mean']):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f'{val:.1f}', ha='center', va='bottom', fontsize=8)
fig2.tight_layout()

# ==================== 图3: 出版社图书数量 Top 10（横向柱状图）====================
fig3, ax3 = plt.subplots(figsize=(10, 6))
pub_counts = df['publisher'].value_counts().head(10).sort_values()
bars3 = ax3.barh(pub_counts.index, pub_counts.values, color='coral', edgecolor='white')
ax3.set_xlabel('图书数量（条）', fontsize=11)
ax3.set_title('出版社图书数量 Top 10（Horizontal Bar）', fontsize=14, fontweight='bold')
for bar, val in zip(bars3, pub_counts.values):
    ax3.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2,
             str(val), ha='left', va='center', fontsize=9)
fig3.tight_layout()

# ==================== 图4: 评论量分档统计（分组柱状图）====================
fig4, ax4 = plt.subplots(figsize=(10, 6))
x = range(len(tier_order))
width = 0.35
ax4.bar([i - width/2 for i in x], tier_stats['count'], width,
        label='图书数量', color='seagreen')
ax4_twin = ax4.twinx()
ax4_twin.bar([i + width/2 for i in x], tier_stats['avg_price'], width,
             label='均价(元)', color='orange')
ax4.set_xticks(x)
ax4.set_xticklabels(tier_order, rotation=15)
ax4.set_ylabel('图书数量（条）', color='seagreen', fontsize=11)
ax4_twin.set_ylabel('均价（元）', color='orange', fontsize=11)
ax4.set_title('评论量分档统计（Grouped Bar）', fontsize=14, fontweight='bold')
lines1, labels1 = ax4.get_legend_handles_labels()
lines2, labels2 = ax4_twin.get_legend_handles_labels()
ax4.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
fig4.tight_layout()

# ==================== 图5: 价格区间分布（面积图）====================
fig5, ax5 = plt.subplots(figsize=(10, 6))
ax5.fill_between(range(len(price_dist)), price_dist.values, alpha=0.4, color='purple')
ax5.plot(range(len(price_dist)), price_dist.values, 'o-', color='purple', linewidth=2)
ax5.set_xticks(range(len(price_dist)))
ax5.set_xticklabels(labels_bins, rotation=30)
ax5.set_xlabel('价格区间（元）', fontsize=11)
ax5.set_ylabel('图书数量（条）', fontsize=11)
ax5.set_title('图书价格区间分布（Area Chart）', fontsize=14, fontweight='bold')
for i, v in enumerate(price_dist.values):
    if v > 0:
        ax5.text(i, v + 100, str(int(v)), ha='center', va='bottom', fontsize=9)
fig5.tight_layout()

# ==================== 一次性弹出5张图 ====================
print('\n准备弹出5张图表窗口...')
plt.show()
