"""
BoardGameGeek 数据可视化交互式大屏
数据来源: BGG Top Ranked Board Games
技术栈: Streamlit + Plotly
"""
import streamlit as st
import pandas as pd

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

# ========== KPI 指标卡 ==========
col1, col2, col3, col4 = st.columns(4)
col1.metric("桌游总数", f"{len(filtered):,}")
col2.metric("平均评分", f"{filtered['average'].mean():.2f}")
col3.metric("最高评分", f"{filtered['average'].max():.2f}")
col4.metric("总评分人次", f"{filtered['users_rated'].sum():,}")

st.divider()
st.info("图表即将添加...")
