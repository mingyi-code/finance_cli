"""侧边栏：添加账目表单（v2：余额校验 + 自动扣减）"""
import streamlit as st
import database
from ui import CATEGORIES


def render():
    st.subheader("📝 添加账目")
    user = st.session_state.user
    st.caption(f"余额：{user['balance']:.2f} 元")

    with st.form("add_form", clear_on_submit=True):
        amount = st.number_input("金额", min_value=0.01, step=0.01, format="%.2f")
        category = st.selectbox("分类", CATEGORIES)
        date = st.date_input("日期")
        note = st.text_input("备注", placeholder="选填")

        submitted = st.form_submit_button("提交", use_container_width=True)

        if submitted:
            if amount <= 0:
                st.error("金额必须大于 0")
            elif amount > user["balance"]:
                st.error(f"余额不足！当前余额 {user['balance']:.2f} 元，本次消费 {amount:.2f} 元")
            else:
                success, msg = database.add_transaction(
                    user_id=user["id"],
                    amount=amount,
                    category=category,
                    date=str(date),
                    note=note.strip(),
                )
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
