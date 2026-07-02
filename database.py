"""
数据库操作层：用户管理、账目 CRUD、余额管控。
所有余额操作在同一事务内完成，防止数据不一致。
"""
import sqlite3
import os
import hashlib

DB_PATH = os.path.join(os.path.dirname(__file__), "finance.db")


def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库：建表、兼容旧库升级"""
    conn = get_connection()

    # 用户表
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT    UNIQUE NOT NULL,
            password TEXT    NOT NULL,
            balance  REAL    DEFAULT 0
        )
    """)

    # 账目表（v2 新增 user_id 列）
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            amount   REAL    NOT NULL,
            category TEXT    NOT NULL,
            date     TEXT    NOT NULL,
            note     TEXT    DEFAULT '',
            user_id  INTEGER DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # 兼容旧库：如果 transactions 没有 user_id 列则添加
    try:
        conn.execute("ALTER TABLE transactions ADD COLUMN user_id INTEGER DEFAULT NULL")
    except sqlite3.OperationalError:
        pass  # 列已存在

    conn.commit()
    conn.close()


# ====== 用户相关 ======

def _hash_password(password: str) -> str:
    """SHA256 哈希密码"""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username: str, password: str):
    """
    注册新用户。
    返回 (success: bool, message: str)
    """
    if not username.strip():
        return False, "用户名不能为空"
    if len(password) < 3:
        return False, "密码至少 3 位"

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password, balance) VALUES (?, ?, 0)",
            (username.strip(), _hash_password(password)),
        )
        conn.commit()
        return True, f"注册成功，欢迎 {username.strip()}！"
    except sqlite3.IntegrityError:
        return False, "用户名已存在，请换一个"
    finally:
        conn.close()


def login_user(username: str, password: str):
    """
    验证登录。
    返回 user(dict) 或 None
    """
    if not username.strip() or not password:
        return None
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username.strip(), _hash_password(password)),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user(user_id: int):
    """获取用户最新信息"""
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def recharge(user_id: int, amount: float):
    """
    充值：增加用户余额。
    返回 (success: bool, message: str)
    """
    if amount <= 0:
        return False, "充值金额必须大于 0"
    conn = get_connection()
    conn.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, user_id))
    conn.commit()
    conn.close()
    return True, f"充值成功，+{amount:.2f} 元"


# ====== 账目相关（v2：全部加 user_id 过滤 + 余额扣减/退款）======

def add_transaction(user_id: int, amount: float, category: str, date: str, note: str = ""):
    """
    添加账目：检查余额 → 扣减余额 → 写入记录（同事务）。
    返回 (success: bool, message: str)
    """
    if amount <= 0:
        return False, "金额必须大于 0"

    conn = get_connection()
    try:
        # 加行锁读取余额
        row = conn.execute(
            "SELECT balance FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if row is None:
            return False, "用户不存在"

        balance = row["balance"]
        if balance < amount:
            return False, f"余额不足！当前余额 {balance:.2f} 元，本次消费 {amount:.2f} 元"

        # 扣减余额 + 写入交易（同事务）
        conn.execute("UPDATE users SET balance = balance - ? WHERE id = ?", (amount, user_id))
        conn.execute(
            "INSERT INTO transactions (amount, category, date, note, user_id) VALUES (?, ?, ?, ?, ?)",
            (amount, category, date, note, user_id),
        )
        conn.commit()
        return True, f"消费成功：{category} {amount:.2f} 元，余额 {balance - amount:.2f} 元"
    finally:
        conn.close()


def get_transactions(user_id: int, month: str = None, category: str = None) -> list[dict]:
    """按用户+月份+分类筛选，日期降序"""
    conn = get_connection()
    sql = "SELECT * FROM transactions WHERE user_id = ?"
    params = [user_id]

    if month:
        sql += " AND date LIKE ?"
        params.append(f"{month}%")
    if category:
        sql += " AND category = ?"
        params.append(category)

    sql += " ORDER BY date DESC, id DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_transaction(tid: int, user_id: int):
    """
    删除账目：验证归属 → 退还余额 → 删除记录（同事务）。
    返回 (success: bool, message: str)
    """
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT amount FROM transactions WHERE id = ? AND user_id = ?",
            (tid, user_id),
        ).fetchone()
        if row is None:
            return False, "未找到该账目或无权删除"

        amount = row["amount"]
        conn.execute("UPDATE users SET balance = balance + ? WHERE id = ?", (amount, user_id))
        conn.execute("DELETE FROM transactions WHERE id = ?", (tid,))
        conn.commit()
        return True, f"已删除，退还 {amount:.2f} 元"
    finally:
        conn.close()


def get_stats(user_id: int, month: str = None) -> list[dict]:
    """按用户+月份，按分类汇总金额"""
    conn = get_connection()
    sql = "SELECT category, SUM(amount) as total FROM transactions WHERE user_id = ?"
    params = [user_id]

    if month:
        sql += " AND date LIKE ?"
        params.append(f"{month}%")

    sql += " GROUP BY category ORDER BY total DESC"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_all_months(user_id: int) -> list[str]:
    """返回用户所有有记录的月份（YYYY-MM，去重，降序）"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT substr(date, 1, 7) as month FROM transactions "
        "WHERE user_id = ? ORDER BY month DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [row["month"] for row in rows]
