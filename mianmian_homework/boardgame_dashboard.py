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
    # 数据清洗：过滤异常年份（原始数据含 year=3500 等脏数据）
    df = df[(df["year"] >= 1950) & (df["year"] <= 2021)]
    return df


df = load_data()

st.write(f"数据加载完成，共 {len(df):,} 条有效记录")
st.dataframe(df.head(10))
