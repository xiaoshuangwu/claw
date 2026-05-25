"""
自助记账工具 v2.0 - Flask 后端
新增：多账户体系、预算管理、周期账单
"""

import os
import io
import sqlite3
import datetime
import calendar
from functools import wraps

from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), "accounting.db")


# ============================================================
# 数据库初始化
# ============================================================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            icon TEXT DEFAULT '📋',
            sort_order INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL CHECK(type IN ('cash','bank','credit','ewallet')),
            icon TEXT DEFAULT '💳',
            initial_balance REAL DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            type TEXT NOT NULL CHECK(type IN ('income','expense','transfer_out','transfer_in')),
            category_id INTEGER NOT NULL,
            account_id INTEGER,
            to_account_id INTEGER,
            description TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        );

        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (category_id) REFERENCES categories(id),
            UNIQUE(category_id, month)
        );

        CREATE TABLE IF NOT EXISTS recurring_templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            amount REAL NOT NULL CHECK(amount > 0),
            category_id INTEGER NOT NULL,
            account_id INTEGER,
            description TEXT DEFAULT '',
            frequency TEXT NOT NULL CHECK(frequency IN ('daily','weekly','monthly','yearly')),
            frequency_day INTEGER DEFAULT 1,
            start_date TEXT,
            end_date TEXT,
            last_generated TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (category_id) REFERENCES categories(id),
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        );

        CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions(date);
        CREATE INDEX IF NOT EXISTS idx_txn_category ON transactions(category_id);
        CREATE INDEX IF NOT EXISTS idx_txn_account ON transactions(account_id);
        CREATE INDEX IF NOT EXISTS idx_budgets_month ON budgets(month);
        CREATE INDEX IF NOT EXISTS idx_recurring_active ON recurring_templates(is_active);
    """)

    # 插入默认账户
    existing_accounts = conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
    if existing_accounts == 0:
        default_accounts = [
            ("现金", "cash", "💵", 0),
            ("储蓄卡", "bank", "🏦", 20000),
            ("信用卡", "credit", "💳", 0),
            ("微信/支付宝", "ewallet", "📱", 5000),
        ]
        conn.executemany(
            "INSERT INTO accounts (name, type, icon, initial_balance) VALUES (?,?,?,?)",
            default_accounts
        )

    # 插入默认分类
    default_categories = [
        ("工资", "income", "💰", 1),
        ("奖金", "income", "🎁", 2),
        ("投资收益", "income", "📈", 3),
        ("兼职", "income", "💼", 4),
        ("其他收入", "income", "📋", 5),
        ("餐饮", "expense", "🍜", 1),
        ("交通", "expense", "🚗", 2),
        ("购物", "expense", "🛒", 3),
        ("住房", "expense", "🏠", 4),
        ("娱乐", "expense", "🎮", 5),
        ("医疗", "expense", "🏥", 6),
        ("教育", "expense", "📚", 7),
        ("通讯", "expense", "📱", 8),
        ("其他支出", "expense", "📋", 9),
    ]
    existing = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    if existing == 0:
        conn.executemany(
            "INSERT INTO categories (name, type, icon, sort_order) VALUES (?,?,?,?)",
            default_categories
        )

    conn.commit()

    # 列迁移：确保旧表有 account_id 列
    existing_cols = [r[1] for r in conn.execute("PRAGMA table_info(transactions)").fetchall()]
    if "account_id" not in existing_cols:
        conn.execute("ALTER TABLE transactions ADD COLUMN account_id INTEGER")
    if "to_account_id" not in existing_cols:
        conn.execute("ALTER TABLE transactions ADD COLUMN to_account_id INTEGER")

    conn.commit()
    conn.close()


init_db()


# ============================================================
# 辅助：自动生成周期账单
# ============================================================
def generate_recurring():
    """检查所有活跃周期模板，生成到期交易"""
    conn = get_db()
    today = datetime.date.today().isoformat()
    templates = conn.execute(
        "SELECT * FROM recurring_templates WHERE is_active=1 AND (end_date IS NULL OR end_date >= ?)",
        (today,)
    ).fetchall()

    generated = 0
    for tpl in templates:
        freq = tpl["frequency"]
        freq_day = tpl["frequency_day"] or 1
        last_gen = tpl["last_generated"]
        start_date = tpl["start_date"] or tpl["created_at"][:10]

        # 计算当前周期内应生成的日期列表
        dates_to_gen = []
        cursor_date = datetime.date.today()
        earliest = datetime.date.today() - datetime.timedelta(days=7)

        if freq == "daily":
            d = max(datetime.date.fromisoformat(start_date), earliest)
            while d <= cursor_date:
                dates_to_gen.append(d.isoformat())
                d += datetime.timedelta(days=1)
        elif freq == "weekly":
            d = max(datetime.date.fromisoformat(start_date), earliest)
            while d <= cursor_date:
                if d.isoweekday() == freq_day:  # 1=Mon..7=Sun
                    dates_to_gen.append(d.isoformat())
                d += datetime.timedelta(days=1)
        elif freq == "monthly":
            d = max(datetime.date.fromisoformat(start_date), earliest)
            while d <= cursor_date:
                last_day = calendar.monthrange(d.year, d.month)[1]
                actual_day = min(freq_day, last_day)
                candidate = d.replace(day=actual_day)
                if earliest <= candidate <= cursor_date:
                    dates_to_gen.append(candidate.isoformat())
                d = (d.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
        elif freq == "yearly":
            d = max(datetime.date.fromisoformat(start_date), earliest)
            while d <= cursor_date:
                try:
                    candidate = d.replace(month=max(1, min(12, freq_day // 100 or 1)),
                                          day=max(1, min(28, freq_day % 100 or 1)))
                except ValueError:
                    candidate = d.replace(month=1, day=1)
                if earliest <= candidate <= cursor_date:
                    dates_to_gen.append(candidate.isoformat())
                d = d.replace(year=d.year + 1)

        # 过滤已生成的
        if last_gen:
            dates_to_gen = [dt for dt in dates_to_gen if dt > last_gen]

        for dt in dates_to_gen:
            conn.execute(
                "INSERT INTO transactions (date, amount, type, category_id, account_id, description) VALUES (?,?,?,?,?,?)",
                (dt, tpl["amount"], tpl["type"], tpl["category_id"],
                 tpl["account_id"], tpl["description"] or "")
            )
            generated += 1

        if dates_to_gen:
            conn.execute("UPDATE recurring_templates SET last_generated=? WHERE id=?",
                         (max(dates_to_gen), tpl["id"]))

    conn.commit()
    conn.close()
    return generated


# ============================================================
# 分类管理 API
# ============================================================
@app.route("/api/categories", methods=["GET"])
def get_categories():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM categories ORDER BY type, sort_order"
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/categories", methods=["POST"])
def add_category():
    data = request.json
    try:
        conn = get_db()
        cur = conn.execute(
            "INSERT INTO categories (name, type, icon, sort_order) VALUES (?,?,?,?)",
            (data["name"], data["type"], data.get("icon", "📋"), data.get("sort_order", 0))
        )
        conn.commit()
        cat_id = cur.lastrowid
        conn.close()
        return jsonify({"id": cat_id, "message": "分类添加成功"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "分类名已存在"}), 400


@app.route("/api/categories/<int:cat_id>", methods=["PUT"])
def update_category(cat_id):
    data = request.json
    conn = get_db()
    conn.execute(
        "UPDATE categories SET name=?, icon=?, sort_order=? WHERE id=?",
        (data.get("name"), data.get("icon"), data.get("sort_order"), cat_id)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "分类已更新"})


@app.route("/api/categories/<int:cat_id>", methods=["DELETE"])
def delete_category(cat_id):
    conn = get_db()
    cnt = conn.execute("SELECT COUNT(*) FROM transactions WHERE category_id=?", (cat_id,)).fetchone()[0]
    if cnt > 0:
        conn.close()
        return jsonify({"error": "该分类下存在交易记录，无法删除"}), 400
    conn.execute("DELETE FROM budgets WHERE category_id=?", (cat_id,))
    conn.execute("DELETE FROM recurring_templates WHERE category_id=?", (cat_id,))
    conn.execute("DELETE FROM categories WHERE id=?", (cat_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "分类已删除"})


# ============================================================
# 账户管理 API
# ============================================================
@app.route("/api/accounts", methods=["GET"])
def get_accounts():
    conn = get_db()
    accounts = conn.execute("SELECT * FROM accounts ORDER BY id").fetchall()
    result = []
    for a in accounts:
        a = dict(a)
        # 计算实际余额 = 初始余额 + 收入 - 支出 + 转入 - 转出
        income = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE account_id=? AND type='income'", (a["id"],)
        ).fetchone()[0]
        expense = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE account_id=? AND type='expense'", (a["id"],)
        ).fetchone()[0]
        transfer_in = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE to_account_id=? AND type='transfer_out'", (a["id"],)
        ).fetchone()[0]
        transfer_out = conn.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE account_id=? AND type='transfer_out'", (a["id"],)
        ).fetchone()[0]
        a["balance"] = round(a["initial_balance"] + income - expense + transfer_in - transfer_out, 2)
        result.append(a)
    conn.close()
    return jsonify(result)


@app.route("/api/accounts", methods=["POST"])
def add_account():
    data = request.json
    try:
        conn = get_db()
        cur = conn.execute(
            "INSERT INTO accounts (name, type, icon, initial_balance) VALUES (?,?,?,?)",
            (data["name"], data["type"], data.get("icon", "💳"), data.get("initial_balance", 0))
        )
        conn.commit()
        acc_id = cur.lastrowid
        conn.close()
        return jsonify({"id": acc_id, "message": "账户添加成功"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "账户名已存在"}), 400


@app.route("/api/accounts/<int:acc_id>", methods=["PUT"])
def update_account(acc_id):
    data = request.json
    conn = get_db()
    conn.execute(
        "UPDATE accounts SET name=?, icon=? WHERE id=?",
        (data.get("name"), data.get("icon"), acc_id)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "账户已更新"})


@app.route("/api/accounts/<int:acc_id>", methods=["DELETE"])
def delete_account(acc_id):
    conn = get_db()
    cnt = conn.execute("SELECT COUNT(*) FROM transactions WHERE account_id=?", (acc_id,)).fetchone()[0]
    cnt2 = conn.execute("SELECT COUNT(*) FROM transactions WHERE to_account_id=?", (acc_id,)).fetchone()[0]
    if cnt > 0 or cnt2 > 0:
        conn.close()
        return jsonify({"error": "该账户下有交易记录，无法删除"}), 400
    conn.execute("DELETE FROM accounts WHERE id=?", (acc_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "账户已删除"})


@app.route("/api/accounts/transfer", methods=["POST"])
def transfer():
    """账户间转账"""
    data = request.json
    date_val = data.get("date", datetime.date.today().isoformat())
    amount = abs(float(data["amount"]))
    from_account_id = data["from_account_id"]
    to_account_id = data["to_account_id"]
    description = data.get("description", "转账")

    if from_account_id == to_account_id:
        return jsonify({"error": "不能转账到同一账户"}), 400

    conn = get_db()
    # 转出记录
    conn.execute(
        "INSERT INTO transactions (date, amount, type, category_id, account_id, to_account_id, description) VALUES (?,?,?,?,?,?,?)",
        (date_val, amount, "transfer_out", 1, from_account_id, to_account_id, description)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "转账成功"}), 201


# ============================================================
# 交易记录 API
# ============================================================
@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    conn = get_db()
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 50, type=int)
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    txn_type = request.args.get("type")
    category_id = request.args.get("category_id", type=int)
    account_id = request.args.get("account_id", type=int)
    keyword = request.args.get("keyword")

    conditions = []
    params = []

    if date_from:
        conditions.append("t.date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("t.date <= ?")
        params.append(date_to)
    if txn_type:
        if txn_type == "transfer":
            conditions.append("t.type IN ('transfer_out','transfer_in')")
        else:
            conditions.append("t.type = ?")
            params.append(txn_type)
    if category_id:
        conditions.append("t.category_id = ?")
        params.append(category_id)
    if account_id:
        conditions.append("(t.account_id = ? OR t.to_account_id = ?)")
        params.append(account_id)
        params.append(account_id)
    if keyword:
        conditions.append("t.description LIKE ?")
        params.append(f"%{keyword}%")

    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    count_sql = f"SELECT COUNT(*) FROM transactions t{where}"
    total = conn.execute(count_sql, params).fetchone()[0]

    offset = (page - 1) * per_page
    data_sql = f"""
        SELECT t.*, c.name AS category_name, c.icon AS category_icon,
               a.name AS account_name, a.icon AS account_icon,
               a2.name AS to_account_name, a2.icon AS to_account_icon
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN accounts a ON t.account_id = a.id
        LEFT JOIN accounts a2 ON t.to_account_id = a2.id
        {where}
        ORDER BY t.date DESC, t.id DESC
        LIMIT ? OFFSET ?
    """
    rows = conn.execute(data_sql, params + [per_page, offset]).fetchall()
    conn.close()

    return jsonify({
        "items": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page
    })


@app.route("/api/transactions", methods=["POST"])
def add_transaction():
    data = request.json
    items = data if isinstance(data, list) else [data]
    conn = get_db()
    for item in items:
        conn.execute(
            "INSERT INTO transactions (date, amount, type, category_id, account_id, description) VALUES (?,?,?,?,?,?)",
            (item["date"], abs(float(item["amount"])), item["type"],
             item["category_id"], item.get("account_id"), item.get("description", ""))
        )
    conn.commit()
    conn.close()
    return jsonify({"message": f"成功添加 {len(items)} 条记录"}), 201


@app.route("/api/transactions/<int:txn_id>", methods=["PUT"])
def update_transaction(txn_id):
    data = request.json
    conn = get_db()
    conn.execute(
        "UPDATE transactions SET date=?, amount=?, type=?, category_id=?, account_id=?, description=? WHERE id=?",
        (data["date"], abs(float(data["amount"])), data["type"],
         data["category_id"], data.get("account_id"), data.get("description", ""), txn_id)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "记录已更新"})


@app.route("/api/transactions/<int:txn_id>", methods=["DELETE"])
def delete_transaction(txn_id):
    conn = get_db()
    conn.execute("DELETE FROM transactions WHERE id=?", (txn_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "记录已删除"})


# ============================================================
# 统计分析 API
# ============================================================
@app.route("/api/stats/summary", methods=["GET"])
def stats_summary():
    conn = get_db()
    month = request.args.get("month", datetime.date.today().strftime("%Y-%m"))

    row = conn.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type='income' THEN amount ELSE 0 END),0) AS income,
            COALESCE(SUM(CASE WHEN type='expense' THEN amount ELSE 0 END),0) AS expense,
            COALESCE(SUM(CASE WHEN type='transfer_out' THEN amount ELSE 0 END),0) AS transfer,
            COUNT(CASE WHEN type IN ('income','expense') THEN 1 END) AS total_count
        FROM transactions
        WHERE strftime('%Y-%m', date) = ?
    """, (month,)).fetchone()

    daily_avg = 0
    if row["expense"] > 0:
        days = datetime.date.today().day
        if month != datetime.date.today().strftime("%Y-%m"):
            days = 30
        daily_avg = round(row["expense"] / days, 2)

    # 净资产
    acc_result = conn.execute(
        "SELECT COALESCE(SUM(initial_balance),0) AS total_init FROM accounts"
    ).fetchone()
    total_init = acc_result["total_init"]
    all_income = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='income'").fetchone()[0]
    all_expense = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE type='expense'").fetchone()[0]
    net_worth = round(total_init + all_income - all_expense, 2)

    result = dict(row)
    result["balance"] = round(row["income"] - row["expense"], 2)
    result["daily_avg"] = daily_avg
    result["month"] = month
    result["net_worth"] = net_worth

    conn.close()
    return jsonify(result)


@app.route("/api/stats/category", methods=["GET"])
def stats_category():
    conn = get_db()
    month = request.args.get("month", datetime.date.today().strftime("%Y-%m"))
    txn_type = request.args.get("type", "expense")

    rows = conn.execute("""
        SELECT c.id, c.name, c.icon,
               COALESCE(SUM(t.amount),0) AS total,
               COUNT(t.id) AS count
        FROM categories c
        LEFT JOIN transactions t ON c.id = t.category_id
            AND strftime('%Y-%m', t.date) = ?
            AND t.type = ?
        WHERE c.type = ?
        GROUP BY c.id
        ORDER BY total DESC
    """, (month, txn_type, txn_type)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/stats/trend", methods=["GET"])
def stats_trend():
    conn = get_db()
    rows = conn.execute("""
        SELECT strftime('%Y-%m', date) AS month,
               SUM(CASE WHEN type='income' THEN amount ELSE 0 END) AS income,
               SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) AS expense
        FROM transactions
        WHERE date >= date('now','-11 months','start of month')
        GROUP BY month
        ORDER BY month
    """).fetchall()
    conn.close()

    months, income_data, expense_data = [], [], []
    for r in rows:
        months.append(r["month"])
        income_data.append(round(r["income"], 2))
        expense_data.append(round(r["expense"], 2))

    return jsonify({"months": months, "income": income_data, "expense": expense_data})


# ============================================================
# 预算管理 API
# ============================================================
@app.route("/api/budgets", methods=["GET"])
def get_budgets():
    conn = get_db()
    month = request.args.get("month", datetime.date.today().strftime("%Y-%m"))
    rows = conn.execute("""
        SELECT b.*, c.name AS category_name, c.icon AS category_icon
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.month = ?
        ORDER BY b.amount DESC
    """, (month,)).fetchall()

    result = []
    for r in rows:
        r = dict(r)
        # 获取该分类本月实际支出
        actual = conn.execute("""
            SELECT COALESCE(SUM(amount),0) FROM transactions
            WHERE category_id=? AND type='expense' AND strftime('%Y-%m', date)=?
        """, (r["category_id"], month)).fetchone()[0]
        r["actual"] = round(actual, 2)
        r["remain"] = round(r["amount"] - actual, 2)
        r["percent"] = round(actual / r["amount"] * 100, 1) if r["amount"] > 0 else 0
        result.append(r)

    conn.close()
    return jsonify(result)


@app.route("/api/budgets", methods=["POST"])
def add_budget():
    data = request.json
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO budgets (category_id, month, amount) VALUES (?,?,?)",
            (data["category_id"], data["month"], data["amount"])
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "预算设置成功"}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "该分类本月已有预算"}), 400


@app.route("/api/budgets/<int:budget_id>", methods=["PUT"])
def update_budget(budget_id):
    data = request.json
    conn = get_db()
    conn.execute("UPDATE budgets SET amount=? WHERE id=?", (data["amount"], budget_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "预算已更新"})


@app.route("/api/budgets/<int:budget_id>", methods=["DELETE"])
def delete_budget(budget_id):
    conn = get_db()
    conn.execute("DELETE FROM budgets WHERE id=?", (budget_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "预算已删除"})


# ============================================================
# 周期账单 API
# ============================================================
@app.route("/api/recurring", methods=["GET"])
def get_recurring():
    conn = get_db()
    rows = conn.execute("""
        SELECT r.*, c.name AS category_name, c.icon AS category_icon,
               a.name AS account_name, a.icon AS account_icon
        FROM recurring_templates r
        JOIN categories c ON r.category_id = c.id
        LEFT JOIN accounts a ON r.account_id = a.id
        ORDER BY r.is_active DESC, r.created_at DESC
    """).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/recurring", methods=["POST"])
def add_recurring():
    data = request.json
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO recurring_templates
           (name, type, amount, category_id, account_id, description, frequency, frequency_day, start_date, end_date, is_active)
           VALUES (?,?,?,?,?,?,?,?,?,?,1)""",
        (data["name"], data["type"], data["amount"], data["category_id"],
         data.get("account_id"), data.get("description", ""),
         data["frequency"], data.get("frequency_day", 1),
         data.get("start_date", datetime.date.today().isoformat()),
         data.get("end_date"))
    )
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return jsonify({"id": rid, "message": "周期账单创建成功"}), 201


@app.route("/api/recurring/<int:rid>", methods=["PUT"])
def update_recurring(rid):
    data = request.json
    conn = get_db()
    conn.execute(
        """UPDATE recurring_templates SET name=?, type=?, amount=?, category_id=?, account_id=?,
           description=?, frequency=?, frequency_day=?, start_date=?, end_date=?, is_active=? WHERE id=?""",
        (data["name"], data["type"], data["amount"], data["category_id"],
         data.get("account_id"), data.get("description", ""),
         data["frequency"], data.get("frequency_day", 1),
         data.get("start_date"), data.get("end_date"), data.get("is_active", 1), rid)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "周期账单已更新"})


@app.route("/api/recurring/<int:rid>", methods=["DELETE"])
def delete_recurring(rid):
    conn = get_db()
    conn.execute("DELETE FROM recurring_templates WHERE id=?", (rid,))
    conn.commit()
    conn.close()
    return jsonify({"message": "周期账单已删除"})


@app.route("/api/recurring/generate", methods=["POST"])
def trigger_recurring():
    """手动触发周期账单生成"""
    count = generate_recurring()
    return jsonify({"message": f"已生成 {count} 条周期账单", "generated": count})


# ============================================================
# Excel 导入（增强：支持账户列）
# ============================================================
@app.route("/api/import", methods=["POST"])
def import_excel():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "请上传文件"}), 400

    filename = file.filename.lower()
    transactions = []
    errors = []

    try:
        if filename.endswith(".csv"):
            import csv as csv_mod
            content = file.read().decode("utf-8-sig")
            reader = csv_mod.DictReader(io.StringIO(content))
            transactions = _parse_rows(list(reader), errors)

        elif filename.endswith(".xlsx"):
            wb = openpyxl.load_workbook(file, read_only=True)
            ws = wb.active
            headers = [str(c.value).strip() if c.value else "" for c in next(ws.iter_rows(min_row=1, max_row=1))]
            rows = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if any(c is not None for c in row):
                    rows.append(dict(zip(headers, [str(c) if c is not None else "" for c in row])))
            transactions = _parse_rows(rows, errors)
            wb.close()
        else:
            return jsonify({"error": "仅支持 .xlsx 和 .csv 格式"}), 400
    except Exception as e:
        return jsonify({"error": f"文件解析失败: {str(e)}"}), 400

    if not transactions:
        return jsonify({"error": "未识别到有效数据", "details": errors}), 400

    conn = get_db()
    inserted = 0
    for txn in transactions:
        try:
            conn.execute(
                "INSERT INTO transactions (date, amount, type, category_id, account_id, description) VALUES (?,?,?,?,?,?)",
                (txn["date"], abs(float(txn["amount"])),
                 txn["type"], txn["category_id"], txn.get("account_id"),
                 txn.get("description", ""))
            )
            inserted += 1
        except Exception as e:
            errors.append(f"日期={txn.get('date')}: {str(e)}")

    conn.commit()
    conn.close()

    return jsonify({
        "message": f"导入完成：成功 {inserted} 条",
        "inserted": inserted,
        "errors": errors
    })


def _parse_rows(rows, errors):
    conn = get_db()
    categories = {c["name"]: (c["id"], c["type"]) for c in conn.execute("SELECT id, name, type FROM categories").fetchall()}
    accounts = {a["name"]: a["id"] for a in conn.execute("SELECT id, name FROM accounts").fetchall()}
    conn.close()

    result = []
    col_map = {
        "date": ["日期", "date", "时间", "time"],
        "amount": ["金额", "amount", "sum", "数额"],
        "type": ["类型", "type", "收支类型", "收支"],
        "category": ["分类", "category", "类别", "cat"],
        "account": ["账户", "account", "支付账户", "支付方式"],
        "description": ["备注", "描述", "description", "desc", "说明", "note"],
    }

    for i, row in enumerate(rows):
        if not any(v for v in row.values()):
            continue

        norm = {k.lower().strip(): v for k, v in row.items()}
        date_val = _find_value(norm, col_map["date"])
        amount_val = _find_value(norm, col_map["amount"])
        type_val = _find_value(norm, col_map["type"])
        cat_val = _find_value(norm, col_map["category"])
        acc_val = _find_value(norm, col_map["account"])
        desc_val = _find_value(norm, col_map["description"])

        if not date_val or not amount_val:
            errors.append(f"第{i+2}行：缺少日期或金额")
            continue

        try:
            amount = abs(float(str(amount_val).replace(",", "").replace("¥", "").replace("￥", "")))
        except ValueError:
            errors.append(f"第{i+2}行：金额格式无效 - {amount_val}")
            continue

        if type_val:
            t = type_val.strip()
            txn_type = "income" if t in ("收入", "income", "收") else "expense"
        else:
            txn_type = "expense"

        try:
            raw = float(str(amount_val).replace(",", ""))
            if raw < 0:
                txn_type = "expense"
                amount = abs(raw)
        except ValueError:
            pass

        category_id = None
        if cat_val:
            cat_val_clean = cat_val.strip()
            if cat_val_clean in categories:
                category_id, cat_type = categories[cat_val_clean]

        if not category_id:
            default_name = "其他收入" if txn_type == "income" else "其他支出"
            category_id = categories.get(default_name, (None, None))[0] if default_name in categories else None

        if not category_id:
            # fallback to any matching type
            for cn, (cid, ct) in categories.items():
                if ct == txn_type:
                    category_id = cid
                    break

        if not category_id:
            errors.append(f"第{i+2}行：无匹配分类")
            continue

        account_id = None
        if acc_val:
            account_id = accounts.get(acc_val.strip())

        result.append({
            "date": date_val.strip(),
            "amount": amount,
            "type": txn_type,
            "category_id": category_id,
            "account_id": account_id,
            "description": desc_val.strip() if desc_val else ""
        })

    return result


def _find_value(norm_row, keys):
    for k in keys:
        if k in norm_row and norm_row[k]:
            return norm_row[k]
    return None


# ============================================================
# Excel 导出（增强：含账户列）
# ============================================================
@app.route("/api/export", methods=["GET"])
def export_excel():
    conn = get_db()
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    conditions, params = [], []
    if date_from:
        conditions.append("t.date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("t.date <= ?")
        params.append(date_to)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    rows = conn.execute(f"""
        SELECT t.date, c.name AS category, t.type, t.amount, t.description,
               a.name AS account_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN accounts a ON t.account_id = a.id
        {where}
        ORDER BY t.date DESC, t.id DESC
    """, params).fetchall()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "交易记录"

    header_font = Font(bold=True, size=12, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_align = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )
    income_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    expense_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")
    transfer_fill = PatternFill(start_color="D6EAF8", end_color="D6EAF8", fill_type="solid")

    headers = ["日期", "分类", "类型", "金额", "账户", "备注"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border

    for i, row in enumerate(rows, 2):
        if row["type"] == "transfer_out":
            type_cn = "转出"
            fill = transfer_fill
        elif row["type"] == "transfer_in":
            type_cn = "转入"
            fill = transfer_fill
        elif row["type"] == "income":
            type_cn = "收入"
            fill = income_fill
        else:
            type_cn = "支出"
            fill = expense_fill

        values = [row["date"], row["category"], type_cn, row["amount"], row["account_name"] or "", row["description"]]
        for col, v in enumerate(values, 1):
            cell = ws.cell(row=i, column=col, value=v)
            cell.border = thin_border
            cell.fill = fill
            if col == 4:
                cell.number_format = '#,##0.00'

    for i, w in enumerate([12, 14, 8, 14, 14, 30], 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # 月度汇总
    ws2 = wb.create_sheet("月度汇总")
    summary_rows = conn.execute("""
        SELECT strftime('%Y-%m', date) AS month,
               SUM(CASE WHEN type='income' THEN amount ELSE 0 END) AS income,
               SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) AS expense,
               COUNT(CASE WHEN type IN ('income','expense') THEN 1 END) AS cnt
        FROM transactions
        GROUP BY month
        ORDER BY month DESC
        LIMIT 12
    """).fetchall()

    # 账户汇总
    ws3 = wb.create_sheet("账户汇总")
    acc_rows = conn.execute("SELECT name, type, initial_balance FROM accounts").fetchall()
    conn.close()

    ws2_headers = ["月份", "收入", "支出", "结余", "笔数"]
    for col, h in enumerate(ws2_headers, 1):
        cell = ws2.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    for i, r in enumerate(summary_rows, 2):
        balance = r["income"] - r["expense"]
        for col, v in enumerate([r["month"], r["income"], r["expense"], balance, r["cnt"]], 1):
            cell = ws2.cell(row=i, column=col, value=v)
            cell.border = thin_border
            if col in (2, 3, 4):
                cell.number_format = '#,##0.00'

    for i, w in enumerate([12, 14, 14, 14, 10], 1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    # 账户汇总 Sheet
    ws3_headers = ["账户名称", "类型", "初始余额"]
    for col, h in enumerate(ws3_headers, 1):
        cell = ws3.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    for i, a in enumerate(acc_rows, 2):
        type_cn = {"cash": "现金", "bank": "储蓄卡", "credit": "信用卡", "ewallet": "电子钱包"}.get(a["type"], a["type"])
        for col, v in enumerate([a["name"], type_cn, a["initial_balance"]], 1):
            cell = ws3.cell(row=i, column=col, value=v)
            cell.border = thin_border

    for i, w in enumerate([16, 14, 14], 1):
        ws3.column_dimensions[get_column_letter(i)].width = w

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return send_file(
        output,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=f"记账数据_{datetime.date.today()}.xlsx"
    )


# ============================================================
# 系统 API
# ============================================================
@app.route("/api/system/init-recurring", methods=["POST"])
def init_recurring():
    """首次初始化：生成历史周期账单 + 设置默认预算"""
    conn = get_db()
    count = generate_recurring()

    # 为所有支出分类创建默认预算（如果没有的话）
    month = datetime.date.today().strftime("%Y-%m")
    expense_cats = conn.execute("SELECT id FROM categories WHERE type='expense'").fetchall()
    budget_count = 0
    for c in expense_cats:
        existing = conn.execute(
            "SELECT id FROM budgets WHERE category_id=? AND month=?", (c["id"], month)
        ).fetchone()
        if not existing:
            budget_count += 1
    conn.close()
    return jsonify({
        "message": f"初始化完成",
        "recurring_generated": count,
        "budgets_ready": budget_count
    })


# ============================================================
# 首页
# ============================================================
@app.route("/")
def index():
    # 每次访问首页自动检查周期账单
    generate_recurring()
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5200)
