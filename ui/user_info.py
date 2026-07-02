"""侧边栏：用户信息卡 + 充值 + 退出"""
import streamlit as st
import database


def render():
    user = st.session_state.user
    # 刷新余额
    user = database.get_user(user["id"])
    st.session_state.user = user

    # 用户信息卡片
    st.subheader(f"👤 {user['username']}")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("账户余额", f"{user['balance']:.2f} 元")
    with col2:
        st.caption("")  # 占位对齐

    # 充值
    with st.expander("💳 充值"):
        recharge_amount = st.number_input(
            "充值金额", min_value=0.01, step=10.0, format="%.2f", key="recharge_amount"
        )
        if st.button("确认充值", use_container_width=True):
            success, msg = database.recharge(user["id"], recharge_amount)
            if success:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    # 退出登录
    if st.button("🚪 退出登录", use_container_width=True):
        st.session_state.clear()
        st.rerun()
