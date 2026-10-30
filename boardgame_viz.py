import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('boardgame_ratings.csv')

# 过滤异常年份（保留1950-2021，去掉3500之类的脏数据）
df = df[(df['year'] >= 1950) & (df['year'] <= 2021)]

# ========== 图1: 每年桌游发行数量 ==========
yearly_count = df.groupby('year').size().reset_index(name='count')

fig, ax = plt.subplots(figsize=(14, 6))
ax.bar(yearly_count['year'], yearly_count['count'], color='#4C72B0', alpha=0.85)
ax.set_xlabel('Year', fontsize=12)
ax.set_ylabel('Number of Board Games Released', fontsize=12)
ax.set_title('Board Game Releases by Year (1950-2021)', fontsize=14)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('fig1_releases_by_year.png', dpi=150)
plt.close()
print('fig1 done')

# ========== 图2: 每年平均评分趋势 ==========
yearly_avg = df.groupby('year')['average'].mean().reset_index()

fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(yearly_avg['year'], yearly_avg['average'], color='#DD8452', linewidth=2, marker='o', markersize=3)
ax.fill_between(yearly_avg['year'], yearly_avg['average'], alpha=0.15, color='#DD8452')
ax.set_xlabel('Year', fontsize=12)
ax.set_ylabel('Average Rating', fontsize=12)
ax.set_title('Average Board Game Rating by Year (1950-2021)', fontsize=14)
ax.set_ylim(4, 8)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('fig2_avg_rating_by_year.png', dpi=150)
plt.close()
print('fig2 done')

# ========== 图3: 发行数量 + 平均评分 双轴图 ==========
fig, ax1 = plt.subplots(figsize=(14, 6))
ax2 = ax1.twinx()

ax1.bar(yearly_count['year'], yearly_count['count'], color='#4C72B0', alpha=0.6, label='Releases')
ax2.plot(yearly_avg['year'], yearly_avg['average'], color='#DD8452', linewidth=2.5, marker='o', markersize=3, label='Avg Rating')

ax1.set_xlabel('Year', fontsize=12)
ax1.set_ylabel('Number of Releases', fontsize=12, color='#4C72B0')
ax2.set_ylabel('Average Rating', fontsize=12, color='#DD8452')
ax1.set_title('Board Game Releases and Ratings Over Time (1950-2021)', fontsize=14)
ax2.set_ylim(4, 8)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
ax1.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('fig3_combined.png', dpi=150)
plt.close()
print('fig3 done')

# ========== 图4: 评分分布直方图 ==========
fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(df['average'], bins=50, color='#55A868', alpha=0.8, edgecolor='white')
ax.set_xlabel('Average Rating', fontsize=12)
ax.set_ylabel('Frequency', fontsize=12)
ax.set_title('Distribution of Board Game Ratings', fontsize=14)
ax.axvline(df['average'].mean(), color='red', linestyle='--', linewidth=1.5, label=f"Mean: {df['average'].mean():.2f}")
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('fig4_rating_distribution.png', dpi=150)
plt.close()
print('fig4 done')

# ========== 图5: Top 20 最高评分桌游 ==========
top20 = df.nlargest(20, 'average')[['name', 'year', 'average', 'users_rated']].reset_index(drop=True)

fig, ax = plt.subplots(figsize=(12, 8))
bars = ax.barh(range(len(top20)), top20['average'], color='#8172B3', alpha=0.85)
ax.set_yticks(range(len(top20)))
ax.set_yticklabels([f"{row['name']} ({row['year']})" for _, row in top20.iterrows()], fontsize=9)
ax.set_xlabel('Average Rating', fontsize=12)
ax.set_title('Top 20 Highest Rated Board Games', fontsize=14)
ax.set_xlim(8.5, 10)
ax.invert_yaxis()
ax.grid(axis='x', alpha=0.3)
for i, v in enumerate(top20['average']):
    ax.text(v + 0.02, i, f'{v:.2f}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig('fig5_top20.png', dpi=150)
plt.close()
print('fig5 done')

# ========== 图6: 用户评分数 vs 平均评分 散点图 ==========
fig, ax = plt.subplots(figsize=(12, 7))
scatter = ax.scatter(df['users_rated'], df['average'], alpha=0.15, s=8, c=df['year'], cmap='viridis')
ax.set_xlabel('Number of Users Rated', fontsize=12)
ax.set_ylabel('Average Rating', fontsize=12)
ax.set_title('Users Rated vs Average Rating (colored by year)', fontsize=14)
ax.set_xscale('log')
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('Year')
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('fig6_scatter.png', dpi=150)
plt.close()
print('fig6 done')

print('\nAll 6 figures saved!')
print(f'Dataset: {len(df)} games, years {df["year"].min()}-{df["year"].max()}')
print(f'Mean rating: {df["average"].mean():.2f}, Median: {df["average"].median():.2f}')
