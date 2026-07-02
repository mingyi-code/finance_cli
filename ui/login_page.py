"""登录/注册页面"""
import streamlit as st
import database


def render():
    st.markdown("<h1 style='text-align:center'>💰 记账工具</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:gray'>请登录或注册</p>", unsafe_allow_html=True)

    # 切换登录/注册
    if "login_mode" not in st.session_state:
        st.session_state.login_mode = "login"  # login 或 register

    col_center = st.columns([1, 2, 1])  # 居中
    with col_center[1]:
        if st.session_state.login_mode == "login":
            _render_login()
        else:
            _render_register()


def _render_login():
    """登录表单"""
    with st.form("login_form"):
        username = st.text_input("用户名")
        password = st.text_input("密码", type="password")
        submitted = st.form_submit_button("登录", use_container_width=True)

        if submitted:
            user = database.login_user(username, password)
            if user:
                st.session_state.user = user
                st.session_state.login_mode = "login"  # 重置
                st.rerun()
            else:
                st.error("用户名或密码错误")

    st.button("没有账号？去注册", on_click=_switch_to_register, use_container_width=True)


def _render_register():
    """注册表单"""
    with st.form("register_form"):
        username = st.text_input("用户名")
        password = st.text_input("密码（至少3位）", type="password")
        confirm = st.text_input("确认密码", type="password")
        submitted = st.form_submit_button("注册", use_container_width=True)

        if submitted:
            if password != confirm:
                st.error("两次密码不一致")
            else:
                success, msg = database.register_user(username, password)
                if success:
                    st.success(msg)
                    st.session_state.login_mode = "login"
                    st.rerun()
                else:
                    st.error(msg)

    st.button("已有账号？去登录", on_click=_switch_to_login, use_container_width=True)


def _switch_to_register():
    st.session_state.login_mode = "register"


def _switch_to_login():
    st.session_state.login_mode = "login"
