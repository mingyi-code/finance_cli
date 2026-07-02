"""主区域：分类统计（柱状图 + 汇总表）"""
import streamlit as st
import plotly.express as px
import database


def render():
    st.subheader("📊 分类统计")
    user = st.session_state.user

    # 月份筛选
    months = database.get_all_months(user["id"])
    month_options = ["全部"] + months
    selected_month = st.selectbox("按月份筛选", month_options, key="stats_month")

    # 查询汇总数据
    month = None if selected_month == "全部" else selected_month
    stats = database.get_stats(user["id"], month=month)

    if not stats:
        st.info("暂无数据")
        return

    # 计算总金额和占比
    total = sum(row["total"] for row in stats)
    for row in stats:
        row["percent"] = f"{row['total'] / total * 100:.1f}%"

    # 柱状图
    fig = px.bar(
        stats,
        x="category",
        y="total",
        title=f"分类支出统计（{selected_month}）",
        labels={"category": "分类", "total": "金额(元)"},
        text_auto=".2f",
        color="category",
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # 汇总表
    st.caption("分类汇总明细")
    table_data = [
        {"分类": row["category"], "金额(元)": f"{row['total']:.2f}", "占比": row["percent"]}
        for row in stats
    ]
    table_data.append({"分类": "合计", "金额(元)": f"{total:.2f}", "占比": "100%"})
    st.dataframe(table_data, use_container_width=True, hide_index=True)
