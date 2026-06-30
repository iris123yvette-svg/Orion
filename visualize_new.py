import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import os

# 中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

TXT_PATH = r'C:\Users\34390\Desktop\当当图书分析结果.txt'
OUT_DIR  = r'C:\Users\34390\Desktop\可视化图表'

os.makedirs(OUT_DIR, exist_ok=True)

# ========== 读取txt ==========
def load_txt(path):
    with open(path, encoding='utf-8') as f:
        lines = f.readlines()

    job1, job2, job3 = {}, {}, {}
    mode = None

    for line in lines:
        s = line.strip()
        if 'Job1' in s:
            mode = 1; continue
        if 'Job2' in s:
            mode = 2; continue
        if 'Job3' in s:
            mode = 3; continue
        if s == '' or s.startswith('='):
            continue

        if mode == 1:
            # "  分类名   123"
            m = re.match(r'(.+?)\s+(\d+)$', s)
            if m:
                job1[m.group(1).strip()] = int(m.group(2))

        elif mode == 2:
            # "  分类名   均价: ¥12.34  (共123条)"
            m = re.match(r'(.+?)\s+均价:\s*¥([\d.]+)', s)
            if m:
                job2[m.group(1).strip()] = float(m.group(2))

        elif mode == 3:
            m = re.match(r'(.+?)\s+(\d+)$', s)
            if m:
                job3[m.group(1).strip()] = int(m.group(2))

    return job1, job2, job3

job1, job2, job3 = load_txt(TXT_PATH)

# 按数量排序
job1_sorted = sorted(job1.items(), key=lambda x: x[1], reverse=True)
cats   = [x[0] for x in job1_sorted]
counts = [x[1] for x in job1_sorted]

# job2按job1顺序排列
prices = [job2.get(c, 0) for c in cats]

job3_sorted = sorted(job3.items(), key=lambda x: x[1], reverse=True)[:10]
pub_names  = [x[0] for x in job3_sorted]
pub_counts = [x[1] for x in job3_sorted]

COLORS = plt.cm.Set3.colors

# ========== 图1：各分类图书数量饼图 ==========
fig, ax = plt.subplots(figsize=(10, 8))
wedges, texts, autotexts = ax.pie(
    counts, labels=cats, autopct='%1.1f%%',
    colors=COLORS[:len(cats)], startangle=140,
    pctdistance=0.82, labeldistance=1.05
)
for t in autotexts:
    t.set_fontsize(8)
ax.set_title('各分类图书数量占比', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '图1_分类数量饼图.png'), dpi=150, bbox_inches='tight')
plt.close()
print('图1 完成')

# ========== 图2：各分类图书数量柱状图 ==========
fig, ax = plt.subplots(figsize=(14, 6))
bars = ax.bar(cats, counts, color=COLORS[:len(cats)], edgecolor='white', width=0.6)
for bar, val in zip(bars, counts):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(counts)*0.01,
            str(val), ha='center', va='bottom', fontsize=8)
ax.set_title('各分类图书数量统计', fontsize=16, fontweight='bold')
ax.set_xlabel('图书分类', fontsize=12)
ax.set_ylabel('图书数量（册）', fontsize=12)
ax.tick_params(axis='x', rotation=30)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '图2_分类数量柱状图.png'), dpi=150, bbox_inches='tight')
plt.close()
print('图2 完成')

# ========== 图3：各分类平均价格横向柱状图 ==========
# 按均价排序
price_sorted = sorted(zip(cats, prices), key=lambda x: x[1])
p_cats   = [x[0] for x in price_sorted]
p_prices = [x[1] for x in price_sorted]

fig, ax = plt.subplots(figsize=(10, 8))
bars = ax.barh(p_cats, p_prices, color='steelblue', edgecolor='white', height=0.6)
for bar, val in zip(bars, p_prices):
    ax.text(val + 0.5, bar.get_y() + bar.get_height()/2,
            f'¥{val:.1f}', va='center', fontsize=9)
ax.set_title('各分类图书平均价格', fontsize=16, fontweight='bold')
ax.set_xlabel('平均价格（元）', fontsize=12)
ax.set_ylabel('图书分类', fontsize=12)
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '图3_分类均价横向柱状图.png'), dpi=150, bbox_inches='tight')
plt.close()
print('图3 完成')

# ========== 图4：出版社Top10横向柱状图 ==========
fig, ax = plt.subplots(figsize=(10, 7))
colors4 = plt.cm.Paired.colors[:len(pub_names)]
bars = ax.barh(pub_names[::-1], pub_counts[::-1], color=colors4, edgecolor='white', height=0.6)
for bar, val in zip(bars, pub_counts[::-1]):
    ax.text(val + max(pub_counts)*0.005, bar.get_y() + bar.get_height()/2,
            str(val), va='center', fontsize=9)
ax.set_title('出版社图书数量 Top10', fontsize=16, fontweight='bold')
ax.set_xlabel('图书数量（册）', fontsize=12)
ax.set_ylabel('出版社', fontsize=12)
ax.grid(axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '图4_出版社Top10.png'), dpi=150, bbox_inches='tight')
plt.close()
print('图4 完成')

# ========== 图5：分类数量与均价散点图 ==========
fig, ax = plt.subplots(figsize=(10, 7))
sc = ax.scatter(counts, prices, c=range(len(cats)),
                cmap='tab20', s=120, edgecolors='white', linewidths=0.8, alpha=0.85)
for i, cat in enumerate(cats):
    ax.annotate(cat, (counts[i], prices[i]),
                textcoords='offset points', xytext=(6, 4), fontsize=8)
ax.set_title('各分类图书数量与平均价格关系', fontsize=16, fontweight='bold')
ax.set_xlabel('图书数量（册）', fontsize=12)
ax.set_ylabel('平均价格（元）', fontsize=12)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, '图5_数量均价散点图.png'), dpi=150, bbox_inches='tight')
plt.close()
print('图5 完成')

print(f'\n全部完成！图表已保存至: {OUT_DIR}')
