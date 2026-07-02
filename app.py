"""
记账工具 - 主入口
启动方式：streamlit run app.py
"""
import streamlit as st
import database
from ui import login_page, user_info, add_form, delete_form, list_view, stats_view

# 页面配置
st.set_page_config(
    page_title="记账工具",
    page_icon="💰",
    layout="wide",
)

# 初始化数据库
database.init_db()

# ===== 登录检查 =====
if "user" not in st.session_state or st.session_state.user is None:
    login_page.render()
    st.stop()  # 未登录时不渲染后续内容

# ===== 已登录 =====
user = st.session_state.user

# 侧边栏
with st.sidebar:
    st.title("💰 记账工具")
    user_info.render()
    st.divider()
    add_form.render()
    st.divider()
    delete_form.render()

# 主区域
tab1, tab2 = st.tabs(["📋 账目列表", "📊 分类统计"])
with tab1:
    list_view.render()
with tab2:
    stats_view.render()
