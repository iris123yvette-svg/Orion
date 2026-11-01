"""
BoardGameGeek 数据可视化交互式大屏
数据来源: BGG Top Ranked Board Games
技术栈: Streamlit + Plotly
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(
    page_title="BoardGameGeek 数据可视化",
    page_icon="🎲",
    layout="wide"
)

st.title("🎲 BoardGameGeek 桌游数据可视化大屏")
st.markdown("数据来源：BGG Top Ranked Board Games")


@st.cache_data
def load_data():
    df = pd.read_csv("boardgame_ratings.csv")
    df = df[(df["year"] >= 1950) & (df["year"] <= 2021)]
    return df


df = load_data()

# ========== 侧边栏筛选器 ==========
st.sidebar.header("🔧 筛选条件")

year_range = st.sidebar.slider(
    "发行年份范围",
    int(df["year"].min()),
    int(df["year"].max()),
    (1990, 2021),
)

min_users = st.sidebar.number_input(
    "最低评分人数", min_value=0, max_value=int(df["users_rated"].max()),
    value=0, step=100
)

rating_range = st.sidebar.slider(
    "平均评分范围", 0.0, 10.0, (0.0, 10.0), step=0.1
)

filtered = df[
    (df["year"] >= year_range[0])
    & (df["year"] <= year_range[1])
    & (df["users_rated"] >= min_users)
    & (df["average"] >= rating_range[0])
    & (df["average"] <= rating_range[1])
]

st.sidebar.metric("筛选后数据量", f"{len(filtered):,} 条")

# ========== 侧边栏搜索 ==========
st.sidebar.divider()
st.sidebar.header("🔎 桌游搜索")
search_term = st.sidebar.text_input("输入桌游名称关键词")
if search_term:
    results = filtered[filtered["name"].str.contains(search_term, case=False, na=False)]
    st.sidebar.write(f"找到 {len(results)} 款桌游")
    if len(results) > 0:
        st.sidebar.dataframe(
            results[["name", "year", "average", "rank"]].head(20),
            hide_index=True
        )

# ========== KPI 指标卡 ==========
col1, col2, col3, col4 = st.columns(4)
col1.metric("桌游总数", f"{len(filtered):,}")
col2.metric("平均评分", f"{filtered['average'].mean():.2f}")
col3.metric("最高评分", f"{filtered['average'].max():.2f}")
col4.metric("总评分人次", f"{filtered['users_rated'].sum():,}")

st.divider()

# ========== 图1: 每年发行数量柱状图 ==========
st.subheader("📊 每年桌游发行数量")

yearly_count = filtered.groupby("year").size().reset_index(name="count")

fig1 = px.bar(
    yearly_count, x="year", y="count",
    labels={"year": "年份", "count": "发行数量"},
    color_discrete_sequence=["#4C72B0"],
)
fig1.update_layout(bargap=0.1, height=400)
st.plotly_chart(fig1, use_container_width=True)

# ========== 图2: 每年平均评分趋势折线图 ==========
st.subheader("📈 每年平均评分趋势")

yearly_avg = filtered.groupby("year")["average"].mean().reset_index()

fig2 = px.line(
    yearly_avg, x="year", y="average",
    labels={"year": "年份", "average": "平均评分"},
    markers=True,
    color_discrete_sequence=["#DD8452"],
)
fig2.update_layout(yaxis_range=[4, 8], height=400)
st.plotly_chart(fig2, use_container_width=True)

# ========== 图3: 双轴图 — 发行数量 + 平均评分 ==========
st.subheader("📊📈 发行数量与评分趋势对比（双轴图）")

fig3 = go.Figure()
fig3.add_trace(go.Bar(
    x=yearly_count["year"], y=yearly_count["count"],
    name="发行数量", marker_color="#4C72B0", opacity=0.6,
    yaxis="y"
))
fig3.add_trace(go.Scatter(
    x=yearly_avg["year"], y=yearly_avg["average"],
    name="平均评分", line=dict(color="#DD8452", width=2.5),
    mode="lines+markers", marker=dict(size=4),
    yaxis="y2"
))
fig3.update_layout(
    yaxis=dict(title="发行数量", titlefont=dict(color="#4C72B0")),
    yaxis2=dict(title="平均评分", titlefont=dict(color="#DD8452"),
                overlaying="y", side="right", range=[4, 8]),
    legend=dict(x=0.01, y=0.99),
    height=450,
)
st.plotly_chart(fig3, use_container_width=True)

# ========== 图4: 评分分布直方图 ==========
st.subheader("📉 评分分布")

fig4 = px.histogram(
    filtered, x="average", nbins=50,
    labels={"average": "平均评分", "count": "数量"},
    color_discrete_sequence=["#55A868"],
)
mean_val = filtered["average"].mean()
fig4.add_vline(x=mean_val, line_dash="dash", line_color="red",
               annotation_text=f"均值: {mean_val:.2f}")
fig4.update_layout(height=400)
st.plotly_chart(fig4, use_container_width=True)

# ========== 图5: Top N 最高评分桌游排行 ==========
st.subheader("🏆 最高评分桌游排行")

top_n = st.slider("显示 Top N", 10, 50, 20)
top_games = filtered.nlargest(top_n, "average")[["name", "year", "average", "users_rated"]]

fig5 = px.bar(
    top_games, x="average", y="name", orientation="h",
    labels={"average": "平均评分", "name": "桌游名称"},
    color="average", color_continuous_scale="Viridis",
    hover_data=["year", "users_rated"],
)
fig5.update_layout(
    yaxis=dict(autorange="reversed"),
    height=max(400, top_n * 25),
    xaxis_range=[top_games["average"].min() - 0.3, top_games["average"].max() + 0.1],
)
st.plotly_chart(fig5, use_container_width=True)

# ========== 图6: 散点图 — 评分人数 vs 平均评分 ==========
st.subheader("🔍 评分人数 vs 平均评分（散点图）")

fig6 = px.scatter(
    filtered, x="users_rated", y="average",
    color="year", log_x=True,
    labels={"users_rated": "评分人数", "average": "平均评分", "year": "年份"},
    hover_name="name",
    opacity=0.4,
    color_continuous_scale="Viridis",
)
fig6.update_layout(height=500)
st.plotly_chart(fig6, use_container_width=True)

# ========== 图7: 年代分组箱线图 ==========
st.subheader("📦 不同年代评分分布（箱线图）")

decade_df = filtered.copy()
decade_df["decade"] = (decade_df["year"] // 10) * 10
decade_df["decade_label"] = decade_df["decade"].astype(str) + "s"

fig7 = px.box(
    decade_df, x="decade_label", y="average",
    labels={"decade_label": "年代", "average": "平均评分"},
    color="decade_label",
)
fig7.update_layout(height=450, showlegend=False)
st.plotly_chart(fig7, use_container_width=True)

# ========== 底部数据表 ==========
st.subheader("📋 数据明细")
st.dataframe(
    filtered[["name", "year", "rank", "average", "bayes_average", "users_rated"]]
    .sort_values("rank")
    .reset_index(drop=True),
    use_container_width=True,
    height=400,
)

st.caption("数据清洗：过滤异常年份（保留 1950-2021），去除 year=3500 等脏数据")
