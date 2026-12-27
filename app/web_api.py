import hashlib
import hmac
import json
import math
import re
import time
import traceback
from datetime import date, timedelta
from urllib.parse import parse_qs, urlparse

from workers import Response

from app.allocation import allocate_income_remainder, get_monthly_budget_summary
from app.budget import get_monthly_report
from app.db import execute, execute_many, fetch_all, fetch_one, fetch_value, to_python
from app.payment_flow import get_current_balance, get_moscow_today, record_actual_payment
from app.payments import ensure_month_mandatory_payments, ensure_credit_tables
from app.rebalancing import (
    ensure_rebalancing_tables,
    get_category_limits_for_month,
    get_next_month,
    mark_stock_purchase,
    rebalance_next_month,
)
from app.parser import classify_mandatory_payment
from app.web_push import (
    WEB_PUSH_PUBLIC_KEY,
    save_push_subscription,
    send_test_web_push,
)


SESSION_COOKIE = "family_budget_session"
SESSION_SECONDS = 60 * 60 * 24 * 7
VALID_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
VALID_REQUEST_ID = re.compile(r"^[A-Za-z0-9_-]{8,80}$")


def _json(data, status=200, headers=None):
    response_headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }
    if headers:
        response_headers.update(headers)
    return Response(
        json.dumps(data, ensure_ascii=False, default=str),
        status=status,
        headers=response_headers,
    )


def _get_password(env):
    value = getattr(env, "WEB_APP_PASSWORD", None)
    if value is None or type(value).__name__ == "JsUndefined":
        return None
    value = str(value)
    return value if len(value) >= 12 else None


async def _get_database_user_id():
    user_id = await fetch_value(
        "SELECT id FROM users ORDER BY id LIMIT 1"
    )
    if user_id is None:
        raise ValueError(
            "В общей базе пока нет пользователя. Один раз запусти старого бота командой /start."
        )
    return int(user_id)


def _operation_id_from_result(result):
    result = to_python(result)
    if isinstance(result, dict):
        meta = result.get("meta") or {}
        if isinstance(meta, dict):
            return meta.get("last_row_id")
    return None


def _session_signature(password, expires):
    key = hashlib.sha256(("family-budget-web:" + password).encode("utf-8")).digest()
    return hmac.new(key, str(expires).encode("ascii"), hashlib.sha256).hexdigest()


def _cookie_value(request):
    header = request.headers.get("Cookie") or request.headers.get("cookie") or ""
    for part in header.split(";"):
        name, separator, value = part.strip().partition("=")
        if separator and name == SESSION_COOKIE:
            return value
    return ""


def _is_authorized(request, password):
    if not password:
        return False
    token = _cookie_value(request)
    expires_text, separator, signature = token.partition(".")
    if not separator or not expires_text.isdigit():
        return False
    expires = int(expires_text)
    if expires < int(time.time()):
        return False
    expected = _session_signature(password, expires)
    return hmac.compare_digest(signature, expected)


def _session_cookie(password):
    expires = int(time.time()) + SESSION_SECONDS
    signature = _session_signature(password, expires)
    value = f"{expires}.{signature}"
    return (
        f"{SESSION_COOKIE}={value}; Path=/; Max-Age={SESSION_SECONDS}; "
        "HttpOnly; Secure; SameSite=Strict"
    )


def _clear_cookie():
    return (
        f"{SESSION_COOKIE}=; Path=/; Max-Age=0; "
        "HttpOnly; Secure; SameSite=Strict"
    )


def _number(value, field_name="Сумма"):
    try:
        number = float(str(value).replace(" ", "").replace(",", "."))
    except (TypeError, ValueError):
        raise ValueError(f"{field_name}: введи число.")
    if not math.isfinite(number) or number < 0 or number > 1_000_000_000:
        raise ValueError(f"{field_name}: значение вне допустимого диапазона.")
    return round(number, 2)


async def _remove_known_duplicate_utility_expense():
    """Remove only the older of two duplicate October 2026 utility expenses."""
    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    cleanup_key = "cleanup_duplicate_utility_expense_2026_10_v3"
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        cleanup_key,
    ) == "done":
        return

    # SQLite LOWER() does not lowercase Cyrillic. Match common variants and
    # the displayed amount range because the UI rounds the amount to rubles.
    candidates = await fetch_all(
        """
        SELECT id, amount, operation_date
        FROM operations
        WHERE operation_type = 'expense'
          AND amount BETWEEN 18190 AND 18200
          AND substr(operation_date, 1, 7) = '2026-10'
          AND category_id IS NULL
          AND debt_id IS NULL
          AND (
              COALESCE(description, '') LIKE '%коммуналь%'
              OR COALESCE(description, '') LIKE '%Коммуналь%'
              OR COALESCE(description, '') LIKE '%КОММУНАЛЬ%'
          )
        ORDER BY operation_date DESC, id DESC
        LIMIT 2
        """
    )

    # If only one matching row remains, leave it alone but don't mark cleanup
    # as completed yet. If the duplicate is still there, it will be removed
    # the next time the dashboard is loaded.
    if len(candidates) < 2:
        return

    duplicate_id = candidates[1]["id"]
    await execute_many([
        (
            """
            DELETE FROM operations
            WHERE id = ?
              AND operation_type = 'expense'
            """,
            (duplicate_id,),
        ),
        (
            """
            INSERT OR REPLACE INTO bot_settings (key, value)
            VALUES (?, 'done')
            """,
            (cleanup_key,),
        ),
    ])


async def _move_coat_expense_to_clothing():
    """One-time, narrowly scoped reclassification requested on 2026-10-29."""
    migration_key = "reclassify_coat_expense_6999_2026_10_v1"

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )

    # Match the October expense by its current category and amount.
    # Keep its operation ID, date, amount and description unchanged.
    rows = await fetch_all(
        """
        SELECT o.id, o.category_id
        FROM operations o
        JOIN categories c ON c.id = o.category_id
        WHERE o.operation_type = 'expense'
          AND ABS(o.amount - 6999) < 0.005
          AND c.name = 'Личные покупки'
          AND o.operation_date >= '2026-10-01'
          AND o.operation_date < '2026-11-01'
        ORDER BY o.id
        """
    )

    # Never guess if the match is missing or ambiguous.
    if len(rows) != 1:
        print(
            "COAT_EXPENSE_RECLASSIFICATION_SKIPPED:",
            {"matches": len(rows)},
        )
        return

    clothing_category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = 'Одежда' AND is_active = 1"
    )
    if clothing_category_id is None:
        print("COAT_EXPENSE_RECLASSIFICATION_SKIPPED: clothing category missing")
        return

    operation_id = rows[0]["id"]
    source_category_id = rows[0]["category_id"]

    await execute(
        """
        UPDATE operations
        SET category_id = ?
        WHERE id = ?
          AND operation_type = 'expense'
          AND category_id = ?
          AND ABS(amount - 6999) < 0.005
          AND operation_date >= '2026-10-01'
          AND operation_date < '2026-11-01'
        """,
        clothing_category_id,
        operation_id,
        source_category_id,
    )

    updated = await fetch_one(
        """
        SELECT id
        FROM operations
        WHERE id = ?
          AND category_id = ?
          AND operation_type = 'expense'
          AND ABS(amount - 6999) < 0.005
        """,
        operation_id,
        clothing_category_id,
    )
    if not updated:
        print("COAT_EXPENSE_RECLASSIFICATION_FAILED:", operation_id)
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )
    print(
        "COAT_EXPENSE_RECLASSIFIED:",
        {"operation_id": operation_id, "amount": 6999, "category": "Одежда"},
    )


async def _record_october_mortgage_payment():
    """One-time user-requested mortgage payment dated 2026-10-31."""
    migration_key = "record_mortgage_payment_9400_2026_10_31_v1"

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )

    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    payments = await fetch_all(
        """
        SELECT mp.id, mp.payment_name, mp.status
        FROM mandatory_payments mp
        JOIN salary_events se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = 'Ипотека'
          AND mp.status != 'paid'
          AND substr(se.event_date, 1, 7) = '2026-10'
        ORDER BY mp.id
        """
    )

    # Do not guess if October contains zero or multiple unpaid mortgage rows.
    if len(payments) != 1:
        print(
            "OCTOBER_MORTGAGE_PAYMENT_SKIPPED:",
            {"matching_unpaid_payments": len(payments)},
        )
        return

    telegram_id = await fetch_value(
        """
        SELECT telegram_id
        FROM users
        WHERE telegram_id IS NOT NULL
        ORDER BY id
        LIMIT 1
        """
    )
    if telegram_id is None:
        print("OCTOBER_MORTGAGE_PAYMENT_SKIPPED: no linked user")
        return

    result = await record_actual_payment(
        payment_id=int(payments[0]["id"]),
        actual_amount=9400,
        telegram_id=int(telegram_id),
        operation_date="2026-10-31",
    )
    if not result or not result.get("success"):
        print(
            "OCTOBER_MORTGAGE_PAYMENT_FAILED:",
            json.dumps(result or {}, ensure_ascii=False),
        )
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )
    print(
        "OCTOBER_MORTGAGE_PAYMENT_RECORDED:",
        json.dumps(result, ensure_ascii=False),
    )


async def _record_november_mortgage_payment():
    """Record the user's November 2026 mortgage payment of 9400 RUB on Nov 29."""
    migration_key = "record_mortgage_payment_9400_2026_11_29_v1"

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    payments = await fetch_all(
        """
        SELECT mp.id, mp.status
        FROM mandatory_payments mp
        JOIN salary_events se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = 'Ипотека'
          AND substr(se.event_date, 1, 7) = '2026-11'
        ORDER BY mp.id
        """
    )
    if len(payments) != 1:
        print(
            "NOVEMBER_MORTGAGE_PAYMENT_SKIPPED:",
            {"matching_payments": len(payments)},
        )
        return

    payment = payments[0]
    if payment.get("status") == "paid":
        print("NOVEMBER_MORTGAGE_PAYMENT_SKIPPED: already paid")
        return

    telegram_id = await fetch_value(
        """
        SELECT telegram_id
        FROM users
        WHERE telegram_id IS NOT NULL
        ORDER BY id
        LIMIT 1
        """
    )
    if telegram_id is None:
        print("NOVEMBER_MORTGAGE_PAYMENT_SKIPPED: no linked user")
        return

    result = await record_actual_payment(
        payment_id=int(payment["id"]),
        actual_amount=9400,
        telegram_id=int(telegram_id),
        operation_date="2026-11-29",
    )
    if not result or not result.get("success"):
        print(
            "NOVEMBER_MORTGAGE_PAYMENT_FAILED:",
            json.dumps(result or {}, ensure_ascii=False),
        )
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )
    print(
        "NOVEMBER_MORTGAGE_PAYMENT_RECORDED:",
        json.dumps(result, ensure_ascii=False),
    )


async def _apply_november_category_limits():
    """Apply the user's explicit November 2026 category limits once."""
    month = "2026-11"
    migration_key = "manual_category_limits_2026_11_v2_home_2500"
    limits = {
        "Продукты": 35000,
        "Бензин": 15000,
        "Питомцы": 6000,
        "Дом и быт": 2500,
        "Развлечения и кафе": 4000,
        "Здоровье": 3000,
        "Подарки и праздники": 500,
        "Транспорт": 2500,
        "Красота": 5000,
        "Одежда": 4000,
        "Подписки": 1000,
    }

    await ensure_rebalancing_tables()
    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )

    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    rows = await fetch_all(
        """
        SELECT id, name
        FROM categories
        WHERE is_active = 1
        """
    )
    category_ids = {row["name"]: row["id"] for row in rows}
    missing = [name for name in limits if name not in category_ids]
    if missing:
        print(
            "NOVEMBER_CATEGORY_LIMITS_SKIPPED:",
            json.dumps({"missing_categories": missing}, ensure_ascii=False),
        )
        return

    statements = []
    for name, amount in limits.items():
        statements.append(
            (
                """
                INSERT INTO monthly_category_budgets (
                    month,
                    category_id,
                    monthly_limit,
                    source
                )
                VALUES (?, ?, ?, 'manual_override')
                ON CONFLICT(month, category_id)
                DO UPDATE SET
                    monthly_limit = excluded.monthly_limit,
                    source = excluded.source
                """,
                (month, category_ids[name], amount),
            )
        )

    await execute_many(statements)

    print(
        "NOVEMBER_CATEGORY_LIMITS_APPLIED:",
        json.dumps(
            {"month": month, "limits": limits, "total": sum(limits.values())},
            ensure_ascii=False,
        ),
    )


async def _move_686_expense_to_home():
    """Move the single 686 RUB expense from Clothing to Home and household."""
    migration_key = "reclassify_expense_686_to_home_2026_11_v1"

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    rows = await fetch_all(
        """
        SELECT o.id, o.category_id, o.amount, o.operation_date, o.description
        FROM operations o
        JOIN categories c ON c.id = o.category_id
        WHERE o.operation_type = 'expense'
          AND ABS(o.amount - 686) < 0.005
          AND c.name = 'Одежда'
        ORDER BY o.id
        """
    )

    # Move only an unambiguous match. If there are zero or several
    # 686 RUB Clothing expenses, leave all operations unchanged.
    if len(rows) != 1:
        print(
            "HOME_686_EXPENSE_RECLASSIFICATION_SKIPPED:",
            {"matches": len(rows)},
        )
        return

    home_category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = 'Дом и быт' AND is_active = 1"
    )
    if home_category_id is None:
        print("HOME_686_EXPENSE_RECLASSIFICATION_SKIPPED: Home category missing")
        return

    operation = rows[0]
    await execute(
        """
        UPDATE operations
        SET category_id = ?
        WHERE id = ?
          AND category_id = ?
          AND operation_type = 'expense'
          AND ABS(amount - 686) < 0.005
        """,
        home_category_id,
        operation["id"],
        operation["category_id"],
    )

    updated = await fetch_one(
        """
        SELECT id
        FROM operations
        WHERE id = ?
          AND category_id = ?
          AND operation_type = 'expense'
          AND ABS(amount - 686) < 0.005
        """,
        operation["id"],
        home_category_id,
    )
    if not updated:
        print("HOME_686_EXPENSE_RECLASSIFICATION_FAILED:", operation["id"])
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )
    print(
        "HOME_686_EXPENSE_RECLASSIFIED:",
        {
            "operation_id": operation["id"],
            "amount": 686,
            "date": operation.get("operation_date"),
            "description": operation.get("description"),
            "category": "Дом и быт",
        },
    )


async def _reclassify_november_trial_expenses():
    """Move 840 RUB from November groceries into the three trial categories once."""
    migration_key = "reclassify_trial_categories_2026_11_v1"
    transfers = (
        ("Алкоголь", 270.0),
        ("Энергетики", 340.0),
        ("Курение", 230.0),
    )
    total = sum(amount for _, amount in transfers)

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    category_rows = await fetch_all(
        """
        SELECT id, name
        FROM categories
        WHERE is_active = 1
          AND name IN ('Продукты', 'Алкоголь', 'Энергетики', 'Курение')
        """
    )
    category_ids = {row["name"]: int(row["id"]) for row in category_rows}
    required = {"Продукты", "Алкоголь", "Энергетики", "Курение"}
    if not required.issubset(category_ids):
        print("TRIAL_EXPENSE_RECLASSIFICATION_SKIPPED: missing categories")
        return

    source_rows = await fetch_all(
        """
        SELECT id, amount
        FROM operations
        WHERE operation_type = 'expense'
          AND category_id = ?
          AND substr(operation_date, 1, 7) = '2026-11'
        ORDER BY operation_date DESC, id DESC
        """,
        category_ids["Продукты"],
    )
    available = sum(float(row["amount"] or 0) for row in source_rows)
    if available + 0.000001 < total:
        print(
            "TRIAL_EXPENSE_RECLASSIFICATION_SKIPPED:",
            json.dumps(
                {"required": total, "available_in_products": available},
                ensure_ascii=False,
            ),
        )
        return

    user_id = await _get_database_user_id()
    statements = []
    remaining = total
    for row in source_rows:
        if remaining <= 0.000001:
            break
        original = float(row["amount"] or 0)
        deduction = min(original, remaining)
        new_amount = round(original - deduction, 2)
        if new_amount <= 0.000001:
            statements.append(
                (
                    "DELETE FROM operations WHERE id = ? AND category_id = ?",
                    (int(row["id"]), category_ids["Продукты"]),
                )
            )
        else:
            statements.append(
                (
                    "UPDATE operations SET amount = ? WHERE id = ? AND category_id = ?",
                    (new_amount, int(row["id"]), category_ids["Продукты"]),
                )
            )
        remaining = round(remaining - deduction, 2)

    operation_date = "2026-11-01"
    for category_name, amount in transfers:
        statements.append(
            (
                """
                INSERT INTO operations (
                    user_id,
                    operation_type,
                    amount,
                    category_id,
                    description,
                    operation_date
                )
                VALUES (?, 'expense', ?, ?, ?, ?)
                """,
                (
                    user_id,
                    amount,
                    category_ids[category_name],
                    "Перенос суммы из категории «Продукты»",
                    operation_date,
                ),
            )
        )

    statements.append(
        (
            """
            INSERT INTO bot_settings (key, value)
            VALUES (?, 'done')
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (migration_key,),
        )
    )
    await execute_many(statements)
    print(
        "TRIAL_EXPENSE_RECLASSIFICATION_APPLIED:",
        json.dumps(
            {"date": operation_date, "transfers": transfers, "total": total},
            ensure_ascii=False,
        ),
    )


async def _move_3000_subscriptions_expense_to_ozon(month: str):
    """Reclassify one exact 3000 RUB subscription expense as the Ozon card payment."""
    rows = await fetch_all(
        """
        SELECT o.id, o.category_id
        FROM operations o
        JOIN categories c ON c.id = o.category_id
        WHERE o.operation_type = 'expense'
          AND c.name = 'Подписки'
          AND ABS(o.amount - 3000) < 0.005
          AND substr(o.operation_date, 1, 7) = ?
        ORDER BY o.id
        """,
        month,
    )

    # Never guess if there is no exact match or more than one candidate.
    if len(rows) != 1:
        if rows:
            print(
                "OZON_3000_EXPENSE_MOVE_SKIPPED:",
                {"month": month, "matching_expenses": len(rows)},
            )
        return

    payment_rows = await fetch_all(
        """
        SELECT mp.id, mp.status, mp.actual_amount, mp.debt_id
        FROM mandatory_payments mp
        JOIN salary_events se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = 'Кредитка Озон'
          AND se.planned_day = 10
          AND substr(se.event_date, 1, 7) = ?
        ORDER BY mp.id
        """,
        month,
    )
    if len(payment_rows) != 1:
        print(
            "OZON_3000_EXPENSE_MOVE_SKIPPED:",
            {"month": month, "matching_ozon_payments": len(payment_rows)},
        )
        return

    payment = payment_rows[0]
    if (
        payment.get("status") == "paid"
        and abs(float(payment.get("actual_amount") or 0) - 3000) >= 0.005
    ):
        print(
            "OZON_3000_EXPENSE_MOVE_SKIPPED: Ozon payment already has another paid amount",
            {"month": month, "payment_id": payment["id"]},
        )
        return

    debt_id = await fetch_value(
        "SELECT id FROM debts WHERE name = 'Кредитка Озон' AND is_active = 1"
    )
    if debt_id is None:
        print("OZON_3000_EXPENSE_MOVE_SKIPPED: Ozon debt record not found")
        return

    operation = rows[0]
    await execute_many([
        (
            """
            UPDATE operations
            SET category_id = NULL,
                debt_id = ?,
                description = 'Кредитка Озон'
            WHERE id = ?
              AND category_id = ?
              AND operation_type = 'expense'
              AND ABS(amount - 3000) < 0.005
            """,
            (debt_id, operation["id"], operation["category_id"]),
        ),
        (
            """
            UPDATE mandatory_payments
            SET actual_amount = 3000,
                status = 'paid'
            WHERE id = ?
              AND (
                  status != 'paid'
                  OR ABS(COALESCE(actual_amount, 0) - 3000) < 0.005
              )
            """,
            (payment["id"],),
        ),
    ])

    moved = await fetch_one(
        """
        SELECT id
        FROM operations
        WHERE id = ?
          AND category_id IS NULL
          AND debt_id = ?
          AND operation_type = 'expense'
          AND description = 'Кредитка Озон'
          AND ABS(amount - 3000) < 0.005
        """,
        operation["id"],
        debt_id,
    )
    paid = await fetch_one(
        """
        SELECT id
        FROM mandatory_payments
        WHERE id = ?
          AND status = 'paid'
          AND ABS(actual_amount - 3000) < 0.005
        """,
        payment["id"],
    )
    if moved and paid:
        print(
            "OZON_3000_EXPENSE_MOVED:",
            {"month": month, "operation_id": operation["id"], "payment_id": payment["id"]},
        )
    else:
        print(
            "OZON_3000_EXPENSE_MOVE_VERIFICATION_FAILED:",
            {"month": month, "operation_id": operation["id"], "payment_id": payment["id"]},
        )


async def _move_november_fine_to_category():
    """Move the exact fine expense from 2026-11-10 into the Fines category once."""
    migration_key = "reclassify_fine_1142_2026_11_10_v1"
    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = 'Штрафы' AND is_active = 1"
    )
    if category_id is None:
        print("FINE_RECLASSIFICATION_SKIPPED: fines category missing")
        return

    rows = await fetch_all(
        """
        SELECT id, category_id, amount, description, operation_date
        FROM operations
        WHERE operation_type = 'expense'
          AND ABS(amount - 1142) < 0.005
          AND operation_date = '2026-11-10'
          AND (
              COALESCE(description, '') LIKE '%Штраф%'
              OR COALESCE(description, '') LIKE '%штраф%'
              OR COALESCE(description, '') LIKE '%ШТРАФ%'
          )
        ORDER BY id
        """
    )
    if len(rows) != 1:
        print(
            "FINE_RECLASSIFICATION_SKIPPED:",
            {"matching_expenses": len(rows)},
        )
        return

    operation = rows[0]
    await execute(
        """
        UPDATE operations
        SET category_id = ?
        WHERE id = ?
          AND operation_type = 'expense'
          AND ABS(amount - 1142) < 0.005
          AND operation_date = '2026-11-10'
        """,
        category_id,
        operation["id"],
    )
    updated = await fetch_one(
        """
        SELECT id
        FROM operations
        WHERE id = ?
          AND category_id = ?
          AND operation_type = 'expense'
          AND ABS(amount - 1142) < 0.005
          AND operation_date = '2026-11-10'
        """,
        operation["id"],
        category_id,
    )
    if not updated:
        print("FINE_RECLASSIFICATION_FAILED:", operation["id"])
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )
    print(
        "FINE_RECLASSIFIED:",
        {"operation_id": operation["id"], "amount": 1142, "date": "2026-11-10"},
    )


async def _mark_november_utilities_unpaid():
    """Keep November 2026 utilities planned but unpaid, as explicitly requested."""
    month = "2026-11"
    migration_key = "mark_november_utilities_unpaid_2026_v1"

    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    payments = await fetch_all(
        """
        SELECT mp.id, mp.status, mp.actual_amount
        FROM mandatory_payments mp
        JOIN salary_events se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = 'Коммунальные услуги'
          AND se.planned_day = 25
          AND substr(se.event_date, 1, 7) = ?
        ORDER BY mp.id
        """,
        month,
    )
    if len(payments) != 1:
        print(
            "NOVEMBER_UTILITIES_STATUS_FIX_SKIPPED:",
            {"month": month, "matching_payments": len(payments)},
        )
        return

    payment = payments[0]
    statements = []

    # A paid payment creates an expense with the exact payment name and amount.
    # Remove it only when one unambiguous matching November expense exists.
    if payment.get("status") == "paid" and payment.get("actual_amount") is not None:
        expenses = await fetch_all(
            """
            SELECT id
            FROM operations
            WHERE operation_type = 'expense'
              AND description = 'Коммунальные услуги'
              AND category_id IS NULL
              AND debt_id IS NULL
              AND ABS(amount - ?) < 0.005
              AND substr(operation_date, 1, 7) = ?
            ORDER BY id
            """,
            payment["actual_amount"],
            month,
        )
        if len(expenses) > 1:
            print(
                "NOVEMBER_UTILITIES_STATUS_FIX_SKIPPED:",
                {"month": month, "matching_expenses": len(expenses)},
            )
            return
        if len(expenses) == 1:
            statements.append((
                """
                DELETE FROM operations
                WHERE id = ?
                  AND operation_type = 'expense'
                  AND description = 'Коммунальные услуги'
                """,
                (expenses[0]["id"],),
            ))

    statements.append((
        """
        UPDATE mandatory_payments
        SET actual_amount = NULL,
            status = 'pending'
        WHERE id = ?
          AND payment_name = 'Коммунальные услуги'
        """,
        (payment["id"],),
    ))
    statements.append((
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        (migration_key,),
    ))
    await execute_many(statements)

    verified = await fetch_one(
        """
        SELECT id
        FROM mandatory_payments
        WHERE id = ?
          AND status = 'pending'
          AND actual_amount IS NULL
        """,
        payment["id"],
    )
    if verified:
        print(
            "NOVEMBER_UTILITIES_MARKED_UNPAID:",
            {"month": month, "payment_id": payment["id"], "planned_amount": 10000},
        )
    else:
        print(
            "NOVEMBER_UTILITIES_STATUS_FIX_VERIFICATION_FAILED:",
            {"month": month, "payment_id": payment["id"]},
        )


DECEMBER_CATEGORY_LIMITS = {
    "Продукты": 20000,
    "Бензин": 16000,
    "Питомцы": 7000,
    "Дом и быт": 5000,
    "Развлечения и кафе": 2500,
    "Здоровье": 3500,
    "Подарки и праздники": 5000,
    "Транспорт": 3500,
    "Красота": 4000,
    "Одежда": 10000,
    "Подписки": 3000,
    "Курение": 7000,
    "Интернет": 1000,
    "Штрафы": 1500,
    "Алкоголь": 6000,
}


async def _apply_december_category_limits():
    """Save the user's explicit December 2026 limits once, without touching other months."""
    month = "2026-12"
    migration_key = "manual_category_limits_2026_12_v2"

    await ensure_rebalancing_tables()
    await execute(
        """
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    if await fetch_value(
        "SELECT value FROM bot_settings WHERE key = ?",
        migration_key,
    ) == "done":
        return

    categories = await fetch_all(
        """
        SELECT id, name, monthly_limit
        FROM categories
        WHERE is_active = 1
        ORDER BY id
        """
    )
    by_name = {row["name"]: row for row in categories}
    required_names = set(DECEMBER_CATEGORY_LIMITS)
    missing = sorted(required_names - set(by_name))
    if missing:
        print(
            "DECEMBER_CATEGORY_LIMITS_SKIPPED:",
            json.dumps({"missing_categories": missing}, ensure_ascii=False),
        )
        return

    statements = []
    for category in categories:
        name = category["name"]
        if name == "Энергетики":
            # This category is intentionally absent from the December plan only.
            statements.append(
                (
                    """
                    DELETE FROM monthly_category_budgets
                    WHERE month = ? AND category_id = ?
                    """,
                    (month, category["id"]),
                )
            )
            continue
        amount = DECEMBER_CATEGORY_LIMITS.get(
            name,
            float(category.get("monthly_limit") or 0),
        )
        statements.append(
            (
                """
                INSERT INTO monthly_category_budgets (
                    month,
                    category_id,
                    monthly_limit,
                    source
                )
                VALUES (?, ?, ?, 'manual')
                ON CONFLICT(month, category_id)
                DO UPDATE SET
                    monthly_limit = excluded.monthly_limit,
                    source = excluded.source
                """,
                (month, category["id"], amount),
            )
        )

    await execute_many(statements)

    saved = await fetch_all(
        """
        SELECT c.name, b.monthly_limit
        FROM monthly_category_budgets b
        JOIN categories c ON c.id = b.category_id
        WHERE b.month = ?
        """,
        month,
    )
    saved_by_name = {
        row["name"]: float(row["monthly_limit"] or 0)
        for row in saved
    }
    if (
        not all(
            abs(saved_by_name.get(name, -1) - amount) < 0.005
            for name, amount in DECEMBER_CATEGORY_LIMITS.items()
        )
        or "Энергетики" in saved_by_name
    ):
        print("DECEMBER_CATEGORY_LIMITS_VERIFICATION_FAILED")
        return

    await execute(
        """
        INSERT INTO bot_settings (key, value)
        VALUES (?, 'done')
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """,
        migration_key,
    )

    print(
        "DECEMBER_CATEGORY_LIMITS_APPLIED:",
        json.dumps(
            {"month": month, "total": sum(DECEMBER_CATEGORY_LIMITS.values())},
            ensure_ascii=False,
        ),
    )


async def _ensure_bezalko_category():
    """Create the Безалко category without changing any existing category limits."""
    await execute(
        """
        INSERT INTO categories (name, monthly_limit, is_active)
        VALUES (?, 0, 1)
        ON CONFLICT(name) DO UPDATE SET is_active = 1
        """,
        "Безалко",
    )


async def _create_category(name: str, month: str, monthly_limit):
    """Create a user category and set its limit only for the selected month."""
    current_month = get_moscow_today().strftime("%Y-%m")
    if month < current_month:
        raise ValueError("Прошлые месяцы доступны только для просмотра. Выбери текущий или следующий месяц.")

    name = re.sub(r"\s+", " ", str(name or "")).strip()
    if not name:
        raise ValueError("Укажи название категории.")
    if len(name) > 40:
        raise ValueError("Название категории должно быть не длиннее 40 символов.")
    amount = _number(monthly_limit, f"Лимит «{name}»")
    if amount <= 0:
        raise ValueError("Для новой категории укажи лимит больше нуля.")

    await ensure_rebalancing_tables()
    await _ensure_bezalko_category()
    if month == "2026-12":
        await _apply_december_category_limits()

    existing = await fetch_one("SELECT id FROM categories WHERE name = ?", name)
    if existing:
        raise ValueError("Категория с таким названием уже существует.")
    await execute(
        "INSERT INTO categories (name, monthly_limit, is_active) VALUES (?, ?, 1)",
        name,
        amount,
    )
    category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = ? AND is_active = 1",
        name,
    )
    if category_id is None:
        raise RuntimeError("Не удалось создать категорию.")
    await execute(
        """
        INSERT INTO monthly_category_budgets (month, category_id, monthly_limit, source)
        VALUES (?, ?, ?, 'manual')
        ON CONFLICT(month, category_id) DO UPDATE SET
            monthly_limit = excluded.monthly_limit,
            source = excluded.source
        """,
        month, int(category_id), amount,
    )
    saved = await fetch_value(
        "SELECT monthly_limit FROM monthly_category_budgets WHERE month = ? AND category_id = ?",
        month, int(category_id),
    )
    if saved is None or abs(float(saved) - amount) >= 0.005:
        raise RuntimeError("Категория создана, но не удалось подтвердить её лимит.")
    return {"success": True, "category": {"id": int(category_id), "name": name, "monthly_limit": amount}, "month": month}

def _previous_calendar_month(month: str) -> str:
    year, number = map(int, month.split("-"))
    return (date(year, number, 1) - timedelta(days=1)).strftime("%Y-%m")


async def _get_month_category_limits(month: str):
    await ensure_rebalancing_tables()
    await _ensure_bezalko_category()
    if month == "2026-12":
        await _apply_december_category_limits()

    previous_month = _previous_calendar_month(month)
    current_categories = await get_category_limits_for_month(month)
    previous_categories = await get_category_limits_for_month(previous_month)
    previous_by_id = {
        int(category["id"]): float(category["monthly_limit"] or 0)
        for category in previous_categories
    }

    categories = [
        {
            "id": int(category["id"]),
            "name": category["name"],
            "monthly_limit": float(category["monthly_limit"] or 0),
            "previous_limit": previous_by_id.get(int(category["id"]), 0),
            "no_limit": bool(category.get("no_limit")),
        }
        for category in current_categories
    ]
    return {
        "month": month,
        "previous_month": previous_month,
        "categories": categories,
        "total": round(sum(item["monthly_limit"] for item in categories), 2),
    }


async def _save_month_category_limits(month: str, submitted):
    current_month = get_moscow_today().strftime("%Y-%m")
    if month < current_month:
        raise ValueError("Прошлые месяцы доступны только для просмотра. Лимиты можно менять с текущего месяца.")

    await ensure_rebalancing_tables()
    if not isinstance(submitted, list):
        raise ValueError("Не удалось прочитать лимиты категорий.")

    active_categories = await fetch_all(
        """
        SELECT id, name
        FROM categories
        WHERE is_active = 1
        ORDER BY id
        """
    )
    if month == "2026-12":
        active_categories = [
            category for category in active_categories
            if category["name"] != "Энергетики"
        ]
    active_by_id = {int(category["id"]): category for category in active_categories}
    if not active_by_id:
        raise ValueError("В приложении нет активных категорий.")

    normalized = {}
    for item in submitted:
        if not isinstance(item, dict):
            raise ValueError("Проверь список лимитов.")
        raw_id = item.get("category_id")
        if isinstance(raw_id, bool):
            raise ValueError("Не удалось определить категорию.")
        try:
            category_id = int(raw_id)
        except (TypeError, ValueError):
            raise ValueError("Не удалось определить категорию.")
        if category_id not in active_by_id or category_id in normalized:
            raise ValueError("Список категорий изменился. Обнови вкладку и попробуй ещё раз.")
        name = active_by_id[category_id]["name"]
        normalized[category_id] = _number(
            item.get("monthly_limit"),
            f"Лимит «{name}»",
        )

    if set(normalized) != set(active_by_id):
        raise ValueError("Укажи лимит для каждой категории.")

    statements = [
        (
            """
            INSERT INTO monthly_category_budgets (
                month,
                category_id,
                monthly_limit,
                source
            )
            VALUES (?, ?, ?, 'manual')
            ON CONFLICT(month, category_id)
            DO UPDATE SET
                monthly_limit = excluded.monthly_limit,
                source = excluded.source
            """,
            (month, category_id, amount),
        )
        for category_id, amount in normalized.items()
    ]
    await execute_many(statements)

    saved_rows = await fetch_all(
        """
        SELECT category_id, monthly_limit
        FROM monthly_category_budgets
        WHERE month = ?
        """,
        month,
    )
    saved = {
        int(row["category_id"]): float(row["monthly_limit"] or 0)
        for row in saved_rows
    }
    if any(
        category_id not in saved
        or abs(saved[category_id] - amount) >= 0.005
        for category_id, amount in normalized.items()
    ):
        raise RuntimeError("Не удалось подтвердить сохранение всех лимитов.")

    return {
        "success": True,
        "month": month,
        "total": round(sum(normalized.values()), 2),
        "categories": [
            {
                "id": category_id,
                "name": active_by_id[category_id]["name"],
                "monthly_limit": amount,
            }
            for category_id, amount in normalized.items()
        ],
    }


async def _refresh_credit_schedule_payments(debt_id):
    current_month = get_moscow_today().strftime("%Y-%m")
    await execute(
        """
        DELETE FROM mandatory_payments
        WHERE debt_id = ?
          AND status != 'paid'
          AND salary_event_id IN (
              SELECT id FROM salary_events
              WHERE event_date >= ?
          )
        """,
        debt_id,
        current_month + "-01",
    )
    await ensure_month_mandatory_payments(current_month)


async def _get_credits():
    await ensure_credit_tables()
    rows = await fetch_all(
        """
        SELECT
            d.id,
            d.name,
            ca.lender,
            ca.original_amount,
            ca.remaining_balance,
            ca.interest_rate,
            ca.notes,
            cs.id AS schedule_id,
            cs.monthly_payment,
            cs.payment_day
        FROM debts d
        LEFT JOIN credit_accounts ca ON ca.debt_id = d.id
        LEFT JOIN credit_schedules cs
          ON cs.debt_id = d.id AND cs.is_active = 1
        WHERE d.is_active = 1
        ORDER BY d.id, cs.payment_day, cs.id
        """
    )
    grouped = {}
    for row in rows:
        credit_id = int(row["id"])
        if credit_id not in grouped:
            grouped[credit_id] = {
                "id": credit_id,
                "name": row["name"],
                "lender": row.get("lender") or "",
                "original_amount": (
                    None if row.get("original_amount") is None
                    else float(row.get("original_amount"))
                ),
                "remaining_balance": (
                    None if row.get("remaining_balance") is None
                    else float(row.get("remaining_balance"))
                ),
                "interest_rate": row.get("interest_rate"),
                "notes": row.get("notes") or "",
                "schedules": [],
            }
        if row.get("schedule_id") is not None:
            grouped[credit_id]["schedules"].append({
                "id": int(row["schedule_id"]),
                "monthly_payment": float(row.get("monthly_payment") or 0),
                "payment_day": int(row.get("payment_day") or 10),
            })
    return {"credits": list(grouped.values())}


async def _create_credit(body):
    await ensure_credit_tables()
    name = str(body.get("name") or "").strip()
    lender = str(body.get("lender") or "").strip()[:80]
    notes = str(body.get("notes") or "").strip()[:300]
    if not name or len(name) > 80:
        raise ValueError("Укажи название кредита (до 80 символов).")
    original = _number(body.get("original_amount", 0), "Первоначальная сумма")
    remaining = _number(body.get("remaining_balance", 0), "Остаток долга")
    monthly = _number(body.get("monthly_payment"), "Ежемесячный платёж")
    rate_raw = body.get("interest_rate")
    rate = None if rate_raw in (None, "") else _number(rate_raw, "Процентная ставка")
    try:
        day = int(body.get("payment_day", 10))
    except (TypeError, ValueError):
        raise ValueError("Укажи день ежемесячного платежа.")
    if not 1 <= day <= 31:
        raise ValueError("День платежа должен быть от 1 до 31.")
    if monthly <= 0:
        raise ValueError("Ежемесячный платёж должен быть больше нуля.")
    exists = await fetch_value("SELECT id FROM debts WHERE name = ?", name)
    if exists is not None:
        raise ValueError("Кредит с таким названием уже существует.")
    result = await execute(
        "INSERT INTO debts (name, planned_amount, is_active) VALUES (?, ?, 1)",
        name,
        remaining,
    )
    debt_id = _operation_id_from_result(result)
    if debt_id is None:
        debt_id = await fetch_value("SELECT id FROM debts WHERE name = ?", name)
    if debt_id is None:
        raise RuntimeError("Не удалось создать кредит.")
    await execute(
        """
        INSERT INTO credit_accounts
            (debt_id, lender, original_amount, remaining_balance, interest_rate, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        debt_id, lender, original, remaining, rate, notes,
    )
    await execute(
        """
        INSERT INTO credit_schedules (debt_id, monthly_payment, payment_day, is_active)
        VALUES (?, ?, ?, 1)
        """,
        debt_id, monthly, day,
    )
    await _refresh_credit_schedule_payments(debt_id)
    return {"success": True, "credit_id": int(debt_id)}


async def _update_credit(body):
    await ensure_credit_tables()
    try:
        debt_id = int(body.get("credit_id"))
    except (TypeError, ValueError):
        raise ValueError("Не удалось определить кредит.")
    credit = await fetch_value("SELECT id FROM debts WHERE id = ? AND is_active = 1", debt_id)
    if credit is None:
        raise ValueError("Кредит не найден.")
    lender = str(body.get("lender") or "").strip()[:80]
    notes = str(body.get("notes") or "").strip()[:300]
    original = _number(body.get("original_amount", 0), "Первоначальная сумма")
    remaining = _number(body.get("remaining_balance", 0), "Остаток долга")
    rate_raw = body.get("interest_rate")
    rate = None if rate_raw in (None, "") else _number(rate_raw, "Процентная ставка")
    await execute(
        "UPDATE debts SET planned_amount = ? WHERE id = ?",
        remaining,
        debt_id,
    )
    await execute(
        """
        INSERT INTO credit_accounts
            (debt_id, lender, original_amount, remaining_balance, interest_rate, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(debt_id) DO UPDATE SET
            lender = excluded.lender,
            original_amount = excluded.original_amount,
            remaining_balance = excluded.remaining_balance,
            interest_rate = excluded.interest_rate,
            notes = excluded.notes
        """,
        debt_id, lender, original, remaining, rate, notes,
    )
    return {"success": True}


async def _save_credit_schedule(body):
    await ensure_credit_tables()
    try:
        debt_id = int(body.get("credit_id"))
        day = int(body.get("payment_day", 10))
    except (TypeError, ValueError):
        raise ValueError("Проверь кредит и день платежа.")
    monthly = _number(body.get("monthly_payment"), "Ежемесячный платёж")
    if monthly <= 0:
        raise ValueError("Ежемесячный платёж должен быть больше нуля.")
    if not 1 <= day <= 31:
        raise ValueError("День платежа должен быть от 1 до 31.")
    if await fetch_value("SELECT id FROM debts WHERE id = ? AND is_active = 1", debt_id) is None:
        raise ValueError("Кредит не найден.")
    raw_schedule_id = body.get("schedule_id")
    if raw_schedule_id:
        try:
            schedule_id = int(raw_schedule_id)
        except (TypeError, ValueError):
            raise ValueError("Не удалось определить график платежа.")
        await execute(
            """
            UPDATE credit_schedules
            SET monthly_payment = ?, payment_day = ?
            WHERE id = ? AND debt_id = ? AND is_active = 1
            """,
            monthly, day, schedule_id, debt_id,
        )
    else:
        await execute(
            """
            INSERT INTO credit_schedules (debt_id, monthly_payment, payment_day, is_active)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(debt_id, payment_day) DO UPDATE SET
                monthly_payment = excluded.monthly_payment,
                is_active = 1
            """,
            debt_id, monthly, day,
        )
    await _refresh_credit_schedule_payments(debt_id)
    return {"success": True}


async def _delete_credit(body):
    await ensure_credit_tables()
    try:
        debt_id = int(body.get("credit_id"))
    except (TypeError, ValueError):
        raise ValueError("Не удалось определить кредит.")
    await execute("UPDATE debts SET is_active = 0 WHERE id = ?", debt_id)
    await execute("UPDATE credit_schedules SET is_active = 0 WHERE debt_id = ?", debt_id)
    await _refresh_credit_schedule_payments(debt_id)
    return {"success": True}


async def _delete_credit_schedule(body):
    await ensure_credit_tables()
    try:
        schedule_id = int(body.get("schedule_id"))
    except (TypeError, ValueError):
        raise ValueError("Не удалось определить платёж.")
    debt_id = await fetch_value("SELECT debt_id FROM credit_schedules WHERE id = ?", schedule_id)
    await execute("UPDATE credit_schedules SET is_active = 0 WHERE id = ?", schedule_id)
    if debt_id is not None:
        await _refresh_credit_schedule_payments(int(debt_id))
    return {"success": True}


async def _ensure_december_property_tax_payment():
    """Idempotently ensure the December 2026 property-tax placeholder exists."""
    payment_name = "Налог на имущество"
    month = "2026-12"
    event_date = "2026-12-01"

    existing = await fetch_one(
        """
        SELECT mp.id
        FROM mandatory_payments AS mp
        JOIN salary_events AS se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = ?
          AND substr(se.event_date, 1, 7) = ?
        LIMIT 1
        """,
        payment_name,
        month,
    )
    if existing:
        return

    # Create an undated event without depending on D1's last_row_id metadata.
    await execute(
        """
        INSERT INTO salary_events (event_date, planned_day, planned_income, status)
        SELECT ?, NULL, 0, 'pending'
        WHERE NOT EXISTS (
            SELECT 1
            FROM salary_events
            WHERE event_date = ? AND planned_day IS NULL
        )
        """,
        event_date,
        event_date,
    )

    # Insert the planned payment by selecting its event ID directly in SQL.
    await execute(
        """
        INSERT INTO mandatory_payments (
            salary_event_id, payment_name, planned_amount, status
        )
        SELECT se.id, ?, 16000, 'pending'
        FROM salary_events AS se
        WHERE se.event_date = ?
          AND se.planned_day IS NULL
          AND NOT EXISTS (
              SELECT 1
              FROM mandatory_payments AS mp
              JOIN salary_events AS existing_se
                ON existing_se.id = mp.salary_event_id
              WHERE mp.payment_name = ?
                AND substr(existing_se.event_date, 1, 7) = ?
          )
        ORDER BY se.id DESC
        LIMIT 1
        """,
        payment_name,
        event_date,
        payment_name,
        month,
    )

    verified = await fetch_one(
        """
        SELECT mp.id, mp.planned_amount, mp.status, se.planned_day
        FROM mandatory_payments AS mp
        JOIN salary_events AS se ON se.id = mp.salary_event_id
        WHERE mp.payment_name = ?
          AND substr(se.event_date, 1, 7) = ?
        ORDER BY mp.id DESC
        LIMIT 1
        """,
        payment_name,
        month,
    )
    if not verified or float(verified["planned_amount"]) != 16000:
        raise RuntimeError("Не удалось подтвердить создание платежа налога на имущество.")
    print("DECEMBER_PROPERTY_TAX_PAYMENT_READY:", {"id": verified["id"], "amount": verified["planned_amount"], "planned_day": verified["planned_day"]})

async def _dashboard(month):
    await ensure_rebalancing_tables()
    await _ensure_bezalko_category()

    # Ensure planned payments exist for the current and future months in the web app.
    # Historical months are left untouched when users browse the archive.
    if month >= get_moscow_today().strftime("%Y-%m"):
        await ensure_month_mandatory_payments(month)

    if month == "2026-11":
        await _move_3000_subscriptions_expense_to_ozon(month)
        await _mark_november_utilities_unpaid()
        await _record_november_mortgage_payment()

    # Apply the user's December limits before the automatic rebalance check.
    if month == "2026-12":
        await _ensure_december_property_tax_payment()
        await _apply_december_category_limits()

    # On the first day, rebalance as soon as the web dashboard is opened.
    # The scheduled trigger remains as a fallback if nobody opens the app.
    today = get_moscow_today()
    current_month = today.strftime("%Y-%m")
    if today.day == 1 and month == current_month:
        previous_month = (
            today.replace(day=1) - timedelta(days=1)
        ).strftime("%Y-%m")
        try:
            result = await rebalance_next_month(
                source_month=previous_month,
            )
            if result.get("success"):
                print(
                    "WEB_MONTHLY_BUDGET_REBALANCE:",
                    json.dumps(result, ensure_ascii=False),
                )
            else:
                print(
                    "WEB_MONTHLY_BUDGET_REBALANCE_FAILED:",
                    json.dumps(result, ensure_ascii=False),
                )
        except Exception as error:
            print(
                "WEB_MONTHLY_BUDGET_REBALANCE_ERROR:",
                repr(error),
                traceback.format_exc(),
            )
    if month == "2026-11":
        # Re-apply after the automatic rebalance so these explicit limits win.
        await _apply_november_category_limits()
        await _reclassify_november_trial_expenses()

    await _move_686_expense_to_home()
    await _move_november_fine_to_category()

    await _remove_known_duplicate_utility_expense()
    await _move_coat_expense_to_clothing()
    await _record_october_mortgage_payment()
    report = await get_monthly_report(month)
    budget = await get_monthly_budget_summary(month)

    # Keep the ordinary-expense total calculated from expense rows in budget.py.
    # Mandatory payment operations are already present in operations; subtracting
    # the separate mandatory_payments table total here would count them twice.
    report["life_remaining"] = max(
        float(report.get("life_budget") or 0)
        - float(report.get("life_expenses") or 0),
        0.0,
    )

    operations = await fetch_all(
        """
        SELECT
            o.id,
            o.operation_type,
            o.amount,
            o.description,
            o.operation_date,
            c.name AS category_name,
            d.name AS debt_name,
            sp.months AS stock_months
        FROM operations o
        LEFT JOIN categories c ON c.id = o.category_id
        LEFT JOIN debts d ON d.id = o.debt_id
        LEFT JOIN stock_purchases sp ON sp.operation_id = o.id
        ORDER BY o.operation_date DESC, o.id DESC
        LIMIT 500
        """
    )

    payments = await fetch_all(
        """
        SELECT
            mp.id,
            mp.payment_name,
            mp.planned_amount,
            mp.actual_amount,
            mp.status,
            se.event_date,
            se.planned_day
        FROM mandatory_payments mp
        JOIN salary_events se ON se.id = mp.salary_event_id
        WHERE substr(se.event_date, 1, 7) = ?
        ORDER BY se.planned_day, mp.id
        """,
        month,
    )

    adjustments = await fetch_all(
        """
        SELECT id, delta, previous_balance, target_balance, note, created_at
        FROM balance_adjustments
        ORDER BY id DESC
        LIMIT 5
        """
    )

    return {
        "month": month,
        "report": report,
        "budget": budget,
        "operations": operations,
        "payments": payments,
        "adjustments": adjustments,
    }


async def _quick_dashboard_data(month: str, operation_id: int | None):
    """Return only the refreshed report and the operation just saved."""
    report = await get_monthly_report(month)
    operation = None

    if operation_id is not None:
        operation = await fetch_one(
            """
            SELECT
                o.id,
                o.operation_type,
                o.amount,
                o.description,
                o.operation_date,
                c.name AS category_name,
                d.name AS debt_name,
                sp.months AS stock_months
            FROM operations o
            LEFT JOIN categories c ON c.id = o.category_id
            LEFT JOIN debts d ON d.id = o.debt_id
            LEFT JOIN stock_purchases sp ON sp.operation_id = o.id
            WHERE o.id = ?
            """,
            operation_id,
        )

    return {
        "month": month,
        "report": report,
        "operation": operation,
    }


async def _add_manual_savings(body):
    amount = _number(body.get("amount"), "Сумма пополнения")
    if amount <= 0:
        raise ValueError("Сумма пополнения должна быть больше нуля.")

    request_id = str(body.get("request_id") or "")
    if not VALID_REQUEST_ID.fullmatch(request_id):
        raise ValueError("Не удалось подтвердить запрос. Обнови страницу и попробуй ещё раз.")

    existing = await fetch_one(
        "SELECT status, amount FROM manual_savings_moves WHERE request_id = ?",
        request_id,
    )
    if existing and existing.get("status") == "done":
        return {
            "success": True,
            "already_processed": True,
            "amount": float(existing.get("amount") or amount),
            "balance": await get_current_balance(),
        }

    current_balance = float(await get_current_balance() or 0)
    if amount > current_balance:
        raise ValueError(
            "На основном счёте недостаточно реальных денег для такого пополнения. "
            f"Сейчас доступно {current_balance:.2f} ₽."
        )

    today = get_moscow_today().isoformat()
    month = today[:7]
    source = "savings"

    await execute_many([
        (
            """
            INSERT OR IGNORE INTO manual_savings_moves
                (request_id, amount, operation_date, status)
            VALUES (?, ?, ?, 'pending')
            """,
            (request_id, amount, today),
        ),
        (
            """
            UPDATE savings
            SET balance = balance + ?
            WHERE id = 1
              AND EXISTS (
                  SELECT 1 FROM manual_savings_moves
                  WHERE request_id = ? AND status = 'pending'
              )
            """,
            (amount, request_id),
        ),
        (
            """
            INSERT INTO monthly_allocations
                (month, category_id, amount, savings_amount, source, allocation_date)
            SELECT ?, NULL, 0, ?, ?, ?
            WHERE EXISTS (
                SELECT 1 FROM manual_savings_moves
                WHERE request_id = ? AND status = 'pending'
            )
            """,
            (month, amount, source, today, request_id),
        ),
        (
            """
            UPDATE manual_savings_moves
            SET status = 'done'
            WHERE request_id = ? AND status = 'pending'
            """,
            (request_id,),
        ),
    ])

    saved = await fetch_one(
        "SELECT status, amount FROM manual_savings_moves WHERE request_id = ?",
        request_id,
    )
    if not saved or saved.get("status") != "done":
        raise RuntimeError("Не удалось подтвердить перевод в копилку.")

    return {
        "success": True,
        "already_processed": False,
        "amount": float(saved.get("amount") or amount),
        "balance": await get_current_balance(),
    }


async def _set_real_balance(body):
    target = _number(body.get("amount"), "Реальный остаток")
    current = round(float(await get_current_balance() or 0), 2)
    delta = round(target - current, 2)
    note = str(body.get("note") or "Ручная корректировка реального остатка").strip()[:200]

    if abs(delta) < 0.005:
        return {
            "success": True,
            "changed": False,
            "previous_balance": current,
            "target_balance": target,
            "delta": 0,
        }

    await execute(
        """
        INSERT INTO balance_adjustments
            (delta, previous_balance, target_balance, note)
        VALUES (?, ?, ?, ?)
        """,
        delta,
        current,
        target,
        note,
    )

    actual = round(float(await get_current_balance() or 0), 2)
    return {
        "success": True,
        "changed": True,
        "previous_balance": current,
        "target_balance": target,
        "delta": delta,
        "balance": actual,
    }


async def _category_expense_details(category_name, month):
    """Return every expense assigned to this category and its monthly total."""
    category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = ? AND is_active = 1",
        category_name,
    )
    if category_id is None:
        return None

    operations = await fetch_all(
        """
        SELECT id, amount, description, operation_date
        FROM operations
        WHERE operation_type = 'expense'
          AND category_id = ?
          AND substr(operation_date, 1, 7) = ?
        ORDER BY operation_date DESC, id DESC
        """,
        category_id,
        month,
    )
    total = await fetch_value(
        """
        SELECT COALESCE(SUM(amount), 0)
        FROM operations
        WHERE operation_type = 'expense'
          AND category_id = ?
          AND substr(operation_date, 1, 7) = ?
        """,
        category_id,
        month,
    )

    return {
        "category": category_name,
        "month": month,
        "total": round(float(total or 0), 2),
        "operations": operations,
    }


async def _update_operation(body):
    """Edit a standalone expense without disturbing income allocations or loan payments."""
    try:
        operation_id = int((body or {}).get("operation_id"))
    except (TypeError, ValueError):
        raise ValueError("Не удалось определить операцию для изменения.")
    if operation_id <= 0:
        raise ValueError("Не удалось определить операцию для изменения.")

    operation = await fetch_one(
        """
        SELECT id, operation_type, debt_id, description
        FROM operations
        WHERE id = ?
        """,
        operation_id,
    )
    if not operation:
        raise ValueError("Операция не найдена. Обнови историю.")

    if operation.get("operation_type") != "expense":
        raise ValueError(
            "Пока можно редактировать обычные расходы. Доходы и поступления "
            "не изменяются, чтобы не нарушить распределение денег."
        )

    payment_names = {
        "Кредитка Озон",
        "Кредитная карта",
        "Кредит на машину",
        "Ипотека",
        "Коммунальные услуги",
    }
    if operation.get("debt_id") is not None or str(operation.get("description") or "") in payment_names:
        raise ValueError(
            "Этот расход связан с обязательным платежом. Изменять его здесь нельзя, "
            "чтобы не рассинхронизировать статус оплаты."
        )

    amount = _number((body or {}).get("amount"), "Сумма расхода")
    if amount <= 0:
        raise ValueError("Сумма расхода должна быть больше нуля.")

    category = str((body or {}).get("category") or "").strip()
    if not category:
        raise ValueError("Выбери категорию расхода.")
    category_id = await fetch_value(
        "SELECT id FROM categories WHERE name = ? AND is_active = 1",
        category,
    )
    if category_id is None:
        raise ValueError("Категория не найдена или больше не активна.")

    raw_operation_date = str((body or {}).get("operation_date") or "").strip()
    try:
        operation_date = date.fromisoformat(raw_operation_date).isoformat()
    except ValueError:
        raise ValueError("Укажи корректную дату операции.")

    description = str((body or {}).get("description") or "").strip()[:200]
    await execute(
        """
        UPDATE operations
        SET amount = ?, category_id = ?, description = ?, operation_date = ?
        WHERE id = ?
          AND operation_type = 'expense'
          AND debt_id IS NULL
        """,
        amount, category_id, description, operation_date, operation_id,
    )

    updated = await fetch_one(
        """
        SELECT id, amount, description, operation_date
        FROM operations
        WHERE id = ?
          AND operation_type = 'expense'
          AND category_id = ?
        """,
        operation_id, category_id,
    )
    if not updated:
        raise RuntimeError("Не удалось подтвердить изменение операции.")

    return {
        "success": True,
        "operation_id": operation_id,
        "amount": round(float(updated.get("amount") or 0), 2),
        "category": category,
        "description": updated.get("description") or "",
        "operation_date": updated.get("operation_date"),
    }


async def _cancel_operation(operation_id):
    """Cancel one selected history operation and reverse its direct side effects."""
    try:
        operation_id = int(operation_id)
    except (TypeError, ValueError):
        raise ValueError("Не удалось определить операцию для отмены.")

    if operation_id <= 0:
        raise ValueError("Не удалось определить операцию для отмены.")

    await ensure_rebalancing_tables()
    operation = await fetch_one(
        """
        SELECT
            id, operation_type, amount, category_id, debt_id,
            description, operation_date
        FROM operations
        WHERE id = ?
        """,
        operation_id,
    )
    if not operation:
        raise ValueError("Операция уже отменена или не найдена.")

    operation_type = str(operation.get("operation_type") or "")
    if operation_type not in ("income", "expense"):
        raise ValueError("Можно отменить только доход или расход.")

    amount = round(float(operation.get("amount") or 0), 2)
    description = str(operation.get("description") or "")
    operation_date = str(operation.get("operation_date") or "")
    category_id = operation.get("category_id")
    debt_id = operation.get("debt_id")
    statements = []
    payment_id = None

    if operation_type == "income":
        allocation_key = f"income:{operation_id}"
        statements.extend([
            (
                "DELETE FROM monthly_allocations WHERE source = ?",
                (allocation_key,),
            ),
            (
                "DELETE FROM allocation_batches WHERE source_key = ?",
                (allocation_key,),
            ),
        ])

        # Income events recorded by the Telegram bot use this description.
        # Re-open the event only if exactly one match is found.
        if description == "Получение дохода" and operation_date:
            salary_events = await fetch_all(
                """
                SELECT id
                FROM salary_events
                WHERE status = 'income_received'
                  AND actual_income = ?
                  AND substr(event_date, 1, 7) = ?
                ORDER BY id DESC
                """,
                amount,
                operation_date[:7],
            )
            if len(salary_events) > 1:
                raise ValueError(
                    "Не удалось однозначно связать доход с событием зарплаты. "
                    "Доход не отменён."
                )
            if len(salary_events) == 1:
                statements.append((
                    """
                    UPDATE salary_events
                    SET actual_income = NULL,
                        status = 'pending',
                        completed_at = NULL
                    WHERE id = ?
                      AND status = 'income_received'
                    """,
                    (salary_events[0]["id"],),
                ))

        statements.append((
            """
            DELETE FROM operations
            WHERE id = ? AND operation_type = 'income'
            """,
            (operation_id,),
        ))
    else:
        # A confirmed mandatory payment is also a paid-status record.
        payment_names = {
            "Кредитка Озон",
            "Кредитная карта",
            "Кредит на машину",
            "Ипотека",
            "Коммунальные услуги",
        }
        is_possible_payment = (
            description in payment_names
            or (category_id is None and debt_id is not None)
        )

        if is_possible_payment:
            candidates = await fetch_all(
                """
                SELECT mp.id, mp.payment_name, mp.actual_amount, mp.debt_id
                FROM mandatory_payments mp
                JOIN salary_events se ON se.id = mp.salary_event_id
                WHERE mp.status = 'paid'
                  AND mp.payment_name = ?
                  AND ROUND(mp.actual_amount, 2) = ROUND(?, 2)
                  AND (
                      mp.debt_id = ?
                      OR (mp.debt_id IS NULL AND ? IS NULL)
                  )
                  AND substr(se.event_date, 1, 7) = ?
                  AND se.planned_day = CAST(substr(?, 9, 2) AS INTEGER)
                ORDER BY mp.id
                """,
                description,
                amount,
                debt_id,
                debt_id,
                operation_date[:7],
                operation_date,
            )
            if len(candidates) > 1:
                raise ValueError(
                    "Найдено несколько связанных обязательных платежей. "
                    "Операция не отменена, чтобы не изменить не тот платёж."
                )
            # If no paid payment matches, this is a standalone history expense.
            # Delete the selected expense without changing payment statuses.
            if len(candidates) == 1:
                payment_id = candidates[0]["id"]

        statements.append((
            "DELETE FROM stock_purchases WHERE operation_id = ?",
            (operation_id,),
        ))

        if payment_id is not None:
            statements.append((
                """
                UPDATE mandatory_payments
                SET actual_amount = NULL, status = 'pending'
                WHERE id = ? AND status = 'paid'
                """,
                (payment_id,),
            ))
            statements.append((
                """
                DELETE FROM operations
                WHERE id = ?
                  AND operation_type = 'expense'
                  AND EXISTS (
                      SELECT 1
                      FROM mandatory_payments
                      WHERE id = ?
                        AND status = 'pending'
                        AND actual_amount IS NULL
                  )
                """,
                (operation_id, payment_id),
            ))
        else:
            statements.append((
                """
                DELETE FROM operations
                WHERE id = ? AND operation_type = 'expense'
                """,
                (operation_id,),
            ))

    await execute_many(statements)

    remaining = await fetch_one(
        "SELECT id FROM operations WHERE id = ?",
        operation_id,
    )
    if remaining:
        raise RuntimeError(
            "Не удалось подтвердить отмену операции. Обнови историю перед повторной попыткой."
        )

    return {
        "success": True,
        "operation_id": operation_id,
        "operation_type": operation_type,
        "amount": amount,
        "description": description or ("Доход" if operation_type == "income" else "Расход"),
    }


async def handle_web_api(path, request, env):
    method = (request.method or "GET").upper()

    if path == "/api/login":
        if method != "POST":
            return _json({"error": "Метод не поддерживается."}, 405)
        password = _get_password(env)
        if not password:
            return _json({
                "error": (
                    "В Cloudflare не задан секрет WEB_APP_PASSWORD. "
                    "Создай его в настройках Worker, затем перезапусти приложение."
                ),
                "password_configured": False,
            }, 503)
        try:
            body = await request.json()
        except Exception:
            body = {}
        supplied = str((body or {}).get("password") or "")
        if not hmac.compare_digest(supplied, password):
            return _json({"error": "Неверный пароль."}, 401)
        return _json(
            {"success": True},
            headers={"Set-Cookie": _session_cookie(password)},
        )

    if path == "/api/logout":
        return _json(
            {"success": True},
            headers={"Set-Cookie": _clear_cookie()},
        )

    password = _get_password(env)
    if not password:
        return _json({
            "error": (
                "Не задан секрет WEB_APP_PASSWORD в настройках Cloudflare Worker."
            ),
            "password_configured": False,
        }, 503)

    if not _is_authorized(request, password):
        return _json({"error": "Нужен вход по паролю.", "unauthorized": True}, 401)

    try:
        if path == "/api/push/config" and method == "GET":
            return _json({
                "success": True,
                "public_key": WEB_PUSH_PUBLIC_KEY,
            })

        if path == "/api/push/subscribe" and method == "POST":
            body = await request.json()
            subscription = (body or {}).get("subscription") or {}
            user_agent = str((body or {}).get("user_agent") or "")
            result = await save_push_subscription(subscription, user_agent)
            return _json(result)

        if path == "/api/push/test" and method == "POST":
            result = await send_test_web_push(env)
            return _json(result)

        if path == "/api/dashboard" and method == "GET":
            parsed = urlparse(request.url)
            params = parse_qs(parsed.query)
            month = (params.get("month") or [get_moscow_today().strftime("%Y-%m")])[0]
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Некорректный месяц."}, 400)
            return _json(await _dashboard(month))

        if path == "/api/credits" and method == "GET":
            return _json(await _get_credits())

        if path == "/api/credits" and method == "POST":
            body = await request.json()
            return _json(await _create_credit(body or {}))

        if path == "/api/credits/update" and method == "POST":
            body = await request.json()
            return _json(await _update_credit(body or {}))

        if path == "/api/credits/schedule" and method == "POST":
            body = await request.json()
            return _json(await _save_credit_schedule(body or {}))

        if path == "/api/credits/schedule/delete" and method == "POST":
            body = await request.json()
            return _json(await _delete_credit_schedule(body or {}))

        if path == "/api/credits/delete" and method == "POST":
            body = await request.json()
            return _json(await _delete_credit(body or {}))

        if path == "/api/mandatory-payments" and method == "GET":
            parsed = urlparse(request.url)
            params = parse_qs(parsed.query)
            month = (params.get("month") or [get_moscow_today().strftime("%Y-%m")])[0]
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Некорректный месяц."}, 400)
            if month >= get_moscow_today().strftime("%Y-%m"):
                await ensure_month_mandatory_payments(month)
            if month == "2026-12":
                await _ensure_december_property_tax_payment()
            payments = await fetch_all(
                """
                SELECT
                    mp.id,
                    mp.salary_event_id,
                    mp.payment_name,
                    mp.planned_amount,
                    mp.actual_amount,
                    mp.status,
                    se.event_date,
                    se.planned_day
                FROM mandatory_payments AS mp
                JOIN salary_events AS se ON se.id = mp.salary_event_id
                WHERE substr(se.event_date, 1, 7) = ?
                ORDER BY se.event_date, mp.id
                """,
                month,
            )
            return _json({"month": month, "payments": payments})

        if path == "/api/categories" and method == "POST":
            body = await request.json()
            body = body or {}
            name = str(body.get("name") or "").strip()
            month = str(body.get("month") or "").strip()
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Укажи месяц для нового лимита."}, 400)
            result = await _create_category(name, month, body.get("monthly_limit"))
            return _json(result)
        if path == "/api/category-limits" and method == "GET":
            parsed = urlparse(request.url)
            params = parse_qs(parsed.query)
            month = (params.get("month") or [get_moscow_today().strftime("%Y-%m")])[0]
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Некорректный месяц."}, 400)
            return _json(await _get_month_category_limits(month))

        if path == "/api/category-limits" and method == "POST":
            body = await request.json()
            month = str((body or {}).get("month") or "").strip()
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Укажи месяц для лимитов."}, 400)
            result = await _save_month_category_limits(
                month,
                (body or {}).get("categories"),
            )
            return _json(result)

        if path == "/api/quick-dashboard" and method == "GET":
            parsed = urlparse(request.url)
            params = parse_qs(parsed.query)
            month = (params.get("month") or [get_moscow_today().strftime("%Y-%m")])[0]
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Некорректный месяц."}, 400)
            raw_operation_id = (params.get("operation_id") or [""])[0]
            try:
                operation_id = int(raw_operation_id) if raw_operation_id else None
            except (TypeError, ValueError):
                return _json({"error": "Некорректная операция."}, 400)
            if operation_id is not None and operation_id <= 0:
                return _json({"error": "Некорректная операция."}, 400)
            return _json(await _quick_dashboard_data(month, operation_id))

        if path == "/api/operation/update" and method == "POST":
            body = await request.json()
            return _json(await _update_operation(body or {}))

        if path == "/api/operation/cancel" and method == "POST":
            body = await request.json()
            result = await _cancel_operation(body.get("operation_id"))
            return _json(result)

        if path == "/api/category-expenses" and method == "GET":
            parsed = urlparse(request.url)
            params = parse_qs(parsed.query)
            category_name = (params.get("category") or [""])[0].strip()
            month = (params.get("month") or [get_moscow_today().strftime("%Y-%m")])[0]
            if not VALID_MONTH.fullmatch(month):
                return _json({"error": "Некорректный месяц."}, 400)
            if not category_name or len(category_name) > 100:
                return _json({"error": "Не выбрана категория."}, 400)

            details = await _category_expense_details(category_name, month)
            if details is None:
                return _json({"error": "Категория не найдена."}, 404)
            return _json(details)

        if path == "/api/expense" and method == "POST":
            body = await request.json()
            amount = _number(body.get("amount"))
            category = str(body.get("category") or "").strip()
            description = str(body.get("description") or "").strip()[:200]
            if amount <= 0:
                raise ValueError("Сумма расхода должна быть больше нуля.")
            if not category:
                raise ValueError("Выбери категорию расхода.")

            user_id = await _get_database_user_id()
            category_id = await fetch_value(
                "SELECT id FROM categories WHERE name = ? AND is_active = 1",
                category,
            )
            if category_id is None:
                raise ValueError("Категория не найдена.")
            raw_operation_date = str(body.get("operation_date") or "").strip()
            try:
                operation_date = (
                    date.fromisoformat(raw_operation_date).isoformat()
                    if raw_operation_date
                    else get_moscow_today().isoformat()
                )
            except ValueError:
                raise ValueError("Укажи корректную дату операции.")
            insert_result = await execute(
                """
                INSERT INTO operations (
                    user_id, operation_type, amount, category_id,
                    description, operation_date
                )
                VALUES (?, 'expense', ?, ?, ?, ?)
                """,
                user_id, amount, category_id, description, operation_date,
            )
            operation_id = _operation_id_from_result(insert_result)
            return _json({
                "success": True,
                "result": {
                    "operation_id": operation_id,
                    "operation_type": "expense",
                    "amount": amount,
                    "category": category,
                    "description": description,
                },
            })

        if path == "/api/income" and method == "POST":
            body = await request.json()
            amount = _number(body.get("amount"))
            description = str(body.get("description") or "Доход").strip()[:100] or "Доход"
            if amount <= 0:
                raise ValueError("Сумма дохода должна быть больше нуля.")

            raw_operation_date = str(body.get("operation_date") or "").strip()
            try:
                operation_date = (
                    date.fromisoformat(raw_operation_date).isoformat()
                    if raw_operation_date
                    else get_moscow_today().isoformat()
                )
            except ValueError:
                raise ValueError("Укажи корректную дату операции.")

            user_id = await _get_database_user_id()
            insert_result = await execute(
                """
                INSERT INTO operations (
                    user_id, operation_type, amount, description, operation_date
                )
                VALUES (?, 'income', ?, ?, ?)
                """,
                user_id, amount, description, operation_date,
            )
            operation_id = _operation_id_from_result(insert_result)
            if operation_id is None:
                return _json({
                    "success": True,
                    "result": {"amount": amount, "description": description},
                    "allocation_warning": (
                        "Доход записан, но не удалось получить его ID для распределения. "
                        "Не записывай этот доход повторно."
                    ),
                    "balance": await get_current_balance(),
                })

            result = {
                "success": True,
                "amount": amount,
                "operation_id": operation_id,
            }
            try:
                allocation = await allocate_income_remainder(
                    amount=amount,
                    allocation_date=date.fromisoformat(operation_date),
                    allocation_key=f"income:{operation_id}",
                )
                result["allocation"] = allocation
                if not allocation.get("success"):
                    result["allocation_warning"] = allocation.get(
                        "error", "Не удалось распределить доход."
                    )
            except Exception as allocation_error:
                result["allocation_warning"] = (
                    "Доход записан, но распределение не завершено: "
                    f"{type(allocation_error).__name__}: {allocation_error}. "
                    "Не записывай этот доход повторно."
                )
            return _json({
                "success": True,
                "result": result,
            })

        if path == "/api/savings/reset" and method == "POST":
            current_savings = float(await fetch_value(
                "SELECT balance FROM savings WHERE id = 1"
            ) or 0)
            await execute(
                "UPDATE savings SET balance = 0 WHERE id = 1"
            )
            verified_savings = float(await fetch_value(
                "SELECT balance FROM savings WHERE id = 1"
            ) or 0)
            if abs(verified_savings) >= 0.005:
                raise RuntimeError("Не удалось подтвердить обнуление копилки.")
            return _json({
                "success": True,
                "previous_savings": round(current_savings, 2),
                "savings_balance": 0,
                "balance": await get_current_balance(),
            })

        if path == "/api/savings" and method == "POST":
            body = await request.json()
            result = await _add_manual_savings(body)
            return _json(result)

        if path == "/api/balance" and method == "POST":
            body = await request.json()
            return _json(await _set_real_balance(body))

        if path == "/api/payment" and method == "POST":
            body = await request.json()
            try:
                payment_id = int(body.get("payment_id"))
            except (TypeError, ValueError):
                return _json({"error": "Не удалось определить платёж."}, 400)
            amount = _number(body.get("amount"), "Сумма платежа")
            if amount <= 0:
                raise ValueError("Сумма платежа должна быть больше нуля.")
            payment_month = await fetch_value(
                """
                SELECT substr(se.event_date, 1, 7)
                FROM mandatory_payments mp
                JOIN salary_events se ON se.id = mp.salary_event_id
                WHERE mp.id = ?
                """,
                payment_id,
            )
            if payment_month is None:
                return _json({"error": "Платёж не найден."}, 404)
            telegram_id = await fetch_value(
                "SELECT telegram_id FROM users WHERE telegram_id IS NOT NULL ORDER BY id LIMIT 1"
            )
            if telegram_id is None:
                raise ValueError(
                    "В общей базе пока нет пользователя. Один раз запусти старого бота командой /start."
                )
            raw_operation_date = str(body.get("operation_date") or "").strip()
            try:
                operation_date = (
                    date.fromisoformat(raw_operation_date).isoformat()
                    if raw_operation_date
                    else None
                )
            except ValueError:
                raise ValueError("Укажи корректную дату операции.")
            if operation_date and operation_date[:7] != payment_month:
                raise ValueError(
                    "Дата оплаты должна относиться к месяцу выбранного платежа. "
                    "Переключи месяц в разделе «Кредиты» и выбери нужный платёж."
                )

            result = await record_actual_payment(
                payment_id=payment_id,
                actual_amount=amount,
                telegram_id=int(telegram_id),
                operation_date=operation_date,
            )
            if not result or not result.get("success"):
                return _json({"error": (result or {}).get("error", "Не удалось записать платёж.")}, 400)
            return _json({"success": True, "result": result, "balance": await get_current_balance()})

        if path == "/api/stock" and method == "POST":
            body = await request.json()
            try:
                operation_id = int(body.get("operation_id"))
                months = int(body.get("months"))
            except (TypeError, ValueError):
                return _json({"error": "Проверь покупку и срок запаса."}, 400)
            result = await mark_stock_purchase(operation_id=operation_id, months=months)
            if not result.get("success"):
                return _json({"error": result.get("error", "Не удалось отметить запас.")}, 400)
            return _json(result)

        return _json({"error": "Неизвестный API-маршрут."}, 404)

    except ValueError as error:
        return _json({"error": str(error)}, 400)
    except Exception as error:
        print(
            "FAMILY_BUDGET_WEB_API_ERROR:",
            path,
            repr(error),
            traceback.format_exc(),
        )
        return _json({
            "error": (
                "Не удалось выполнить действие. Проверь соединение. "
                "Не отправляй операцию повторно, пока не обновишь баланс."
            )
        }, 500)