"""主区域：账目列表（筛选 + 表格）"""
import streamlit as st
import database
from ui import CATEGORIES


def render():
    st.subheader("📋 账目列表")
    user = st.session_state.user

    # 筛选器
    months = database.get_all_months(user["id"])
    month_options = ["全部"] + months
    category_options = ["全部"] + CATEGORIES

    col1, col2 = st.columns(2)
    with col1:
        selected_month = st.selectbox("按月份筛选", month_options, key="list_month")
    with col2:
        selected_category = st.selectbox("按分类筛选", category_options, key="list_category")

    # 查询数据
    month = None if selected_month == "全部" else selected_month
    category = None if selected_category == "全部" else selected_category
    records = database.get_transactions(user["id"], month=month, category=category)

    # 渲染
    if not records:
        st.info("暂无账目记录，去侧边栏添加一条吧")
    else:
        for r in records:
            r["amount"] = f"{r['amount']:.2f}"
        st.dataframe(
            records,
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": "ID",
                "amount": "金额(元)",
                "category": "分类",
                "date": "日期",
                "note": "备注",
                "user_id": None,  # 隐藏 user_id 列
            },
        )
        st.caption(f"共 {len(records)} 条记录")
