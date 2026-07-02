"""侧边栏：按 ID 删除账目（v2：验证归属 + 退还余额）"""
import streamlit as st
import database


def render():
    st.subheader("🗑 删除账目")
    user = st.session_state.user

    tid = st.number_input("要删除的 ID", min_value=1, step=1)
    if st.button("删除", use_container_width=True):
        success, msg = database.delete_transaction(tid, user["id"])
        if success:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)
