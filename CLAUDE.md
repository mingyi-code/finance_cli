# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Python Web 记账工具，技术栈 Streamlit + SQLite3 + Plotly。
v2 新增用户体系：登录/注册、个人余额、消费扣减、删除退款。

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py
```

## 架构

```
app.py              # 主入口：登录状态控制 + 侧边栏/主区域布局 + Tab 切换
database.py         # 数据层：用户管理、账目CRUD、余额管控（同事务）
ui/
├── __init__.py     # 共享常量 CATEGORIES
├── login_page.py   # 登录/注册页面（未登录时全屏显示）
├── user_info.py    # 侧边栏：用户信息卡 + 充值 + 退出
├── add_form.py     # 侧边栏添加账目（余额校验 → 扣减 → 写入）
├── delete_form.py  # 侧边栏删除账目（验证归属 → 退还余额 → 删除）
├── list_view.py    # 主区域账目列表（月份+分类筛选 + st.dataframe）
└── stats_view.py   # 主区域分类统计（Plotly 柱状图 + 汇总表）
```

**登录流程**：`app.py` 检查 `session_state.user` → 未登录渲染 `login_page`（`st.stop()`）→ 已登录渲染主页面。

**余额流转**：充值 → 消费前检查 → 同事务扣减+写入 → 删除时间事务退款+删除。

**数据库**：双表 `users(id, username, password, balance)` + `transactions(id, amount, category, date, note, user_id)`，密码 SHA256 哈希，文件 `finance.db` 自动创建。
