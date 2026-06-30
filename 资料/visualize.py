import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'WenQuanYi Micro Hei']
plt.rcParams['axes.unicode_minus'] = False

CSV_PATH = r"C:\Users\34390\Desktop\dangdang_project\dangdang_books_final.csv"
df = pd.read_csv(CSV_PATH, encoding='utf-8-sig')

print(f"读取数据: {len(df)} 条")

# 图1: 分类分布饼图（Top 10）
fig1, ax1 = plt.subplots(figsize=(10, 7))
cat_counts = df['category'].value_counts().head(10)
colors = plt.cm.Set3(range(len(cat_counts)))
wedges, texts, autotexts = ax1.pie(
    cat_counts.values,
    labels=cat_counts.index,
    autopct='%1.1f%%',
    colors=colors,
    startangle=90,
    pctdistance=0.75
)
for text in texts:
    text.set_fontsize(10)
for autotext in autotexts:
    autotext.set_fontsize(9)
ax1.set_title('各分类图书数量分布（Top 10）', fontsize=14, fontweight='bold', pad=15)
plt.tight_layout()
fig1.savefig(r"C:\Users\34390\Desktop\chart1_category_pie.png", dpi=120, bbox_inches='tight')
print("图1 已保存: chart1_category_pie.png")

# 图2: 各分类图书均价柱状图
fig2, ax2 = plt.subplots(figsize=(12, 6))
avg_price = df.groupby('category')['now_price'].mean().sort_values(ascending=False).head(15)
bars = ax2.bar(range(len(avg_price)), avg_price.values, color='#5470c6', edgecolor='white')
ax2.set_xticks(range(len(avg_price)))
ax2.set_xticklabels(avg_price.index, rotation=35, ha='right', fontsize=9)
ax2.set_ylabel('平均价格（元）', fontsize=11)
ax2.set_title('各分类图书平均价格（Top 15）', fontsize=14, fontweight='bold')
for i, (bar, val) in enumerate(zip(bars, avg_price.values)):
    ax2.text(i, val + 0.5, f'¥{val:.1f}', ha='center', va='bottom', fontsize=8)
ax2.grid(axis='y', alpha=0.3)
plt.tight_layout()
fig2.savefig(r"C:\Users\34390\Desktop\chart2_avg_price.png", dpi=120, bbox_inches='tight')
print("图2 已保存: chart2_avg_price.png")

# 图3: 出版社 Top10
fig3, ax3 = plt.subplots(figsize=(10, 6))
pub_counts = df['publisher'].value_counts().head(10).sort_values(ascending=True)
bars3 = ax3.barh(range(len(pub_counts)), pub_counts.values, color='#91cc75', edgecolor='white')
ax3.set_yticks(range(len(pub_counts)))
ax3.set_yticklabels(pub_counts.index, fontsize=9)
ax3.set_xlabel('图书数量', fontsize=11)
ax3.set_title('出版社图书数量 Top10', fontsize=14, fontweight='bold')
for i, (bar, val) in enumerate(zip(bars3, pub_counts.values)):
    ax3.text(val + 5, i, str(val), va='center', fontsize=9)
ax3.grid(axis='x', alpha=0.3)
plt.tight_layout()
fig3.savefig(r"C:\Users\34390\Desktop\chart3_publisher_top10.png", dpi=120, bbox_inches='tight')
print("图3 已保存: chart3_publisher_top10.png")

#  图4: 评论数量分档
fig4, ax4 = plt.subplots(figsize=(10, 6))
bins = [0, 1, 100, 1000, 10000, float('inf')]
labels = ['0', '1-100', '100-1000', '1000-1万', '1万+']
df['comment_group'] = pd.cut(
    df['comment_count'].fillna(0).astype(float),
    bins=bins,
    labels=labels,
    right=False
)
group_counts = df['comment_group'].value_counts().reindex(labels)
x = range(len(labels))
bars4 = ax4.bar(x, group_counts.values, color='#ff7c4c', edgecolor='white', label='图书数量')
ax4.set_xticks(x)
ax4.set_xticklabels(labels)
ax4.set_ylabel('图书数量（本）', fontsize=11)
ax4.set_xlabel('评论数量区间', fontsize=11)
ax4.set_title('图书评论数量分档统计', fontsize=14, fontweight='bold')
for i, val in enumerate(group_counts.values):
    ax4.text(i, val + 50, str(val), ha='center', fontsize=10)
ax4.grid(axis='y', alpha=0.3)
ax4.legend()
plt.tight_layout()
fig4.savefig(r"C:\Users\34390\Desktop\chart4_comment_tier.png", dpi=120, bbox_inches='tight')
print("图4 已保存: chart4_comment_tier.png")

# 图5: 价格区间面积图 
fig5, ax5 = plt.subplots(figsize=(10, 6))
price_bins = [0, 10, 20, 30, 50, 80, 100, 200, 500, 1000, float('inf')]
price_labels = ['0-10', '10-20', '20-30', '30-50', '50-80',
                '80-100', '100-200', '200-500', '500-1000', '1000+']
df['price_group'] = pd.cut(
    df['now_price'].fillna(0).astype(float),
    bins=price_bins,
    labels=price_labels,
    right=False
)
price_counts = df['price_group'].value_counts().reindex(price_labels)
ax5.fill_between(range(len(price_counts)), price_counts.values, alpha=0.4, color='#5470c6')
ax5.plot(range(len(price_counts)), price_counts.values, 'o-', color='#5470c6', linewidth=2, markersize=6)
ax5.set_xticks(range(len(price_labels)))
ax5.set_xticklabels(price_labels, fontsize=10)
ax5.set_ylabel('图书数量（本）', fontsize=11)
ax5.set_xlabel('价格区间（元）', fontsize=11)
ax5.set_title('图书价格区间分布', fontsize=14, fontweight='bold')
for i, val in enumerate(price_counts.values):
    ax5.text(i, val + 100, str(val), ha='center', fontsize=9)
ax5.grid(alpha=0.3)
plt.tight_layout()
fig5.savefig(r"C:\Users\34390\Desktop\chart5_price_dist.png", dpi=120, bbox_inches='tight')
print("图5 已保存: chart5_price_dist.png")

print("\n=== 全部完成！ ===")
print("图片保存在 C:\\Users\\34390\\Desktop\\")
plt.show()
