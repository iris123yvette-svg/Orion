# -*- coding: utf-8 -*-
"""
读取 data/酒店预订模拟数据.xlsx 生成 src/main/resources/db/data.sql。

运行：python tools/gen_data_sql.py
改数据只改 Excel，不要手写 data.sql。

生成前会自动做三项校验，不通过则中止：
  1. 外键完整性：room.type_id / booking.user_id / booking.room_id / payment_record.booking_id
  2. 日期冲突：同一房间的有效订单（PENDING/PAID/CHECKED_IN）区间不得重叠
  3. 金额一致：payment_record.amount 必须等于对应 booking.total_price
"""

import os
import sys

from openpyxl import load_workbook

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(BASE, "data", "酒店预订模拟数据.xlsx")
OUT_SQL = os.path.join(BASE, "src", "main", "resources", "db", "data.sql")

# 表顺序即插入顺序，先父表后子表
TABLES = ["sys_user", "room_type", "room", "booking", "payment_record"]
ACTIVE_STATUS = {"PENDING", "PAID", "CHECKED_IN"}


def read_table(wb, name):
    ws = wb[name]
    rows = list(ws.iter_rows(values_only=True))
    headers = [str(h).strip() for h in rows[0]]
    data = []
    for row in rows[1:]:
        if row is None or all(v is None or str(v).strip() == "" for v in row):
            continue
        record = {}
        for h, v in zip(headers, row):
            record[h] = None if v is None or str(v).strip() == "" else v
        data.append(record)
    return headers, data


def sql_literal(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, (int, float)):
        return str(int(v)) if isinstance(v, float) and v.is_integer() else str(v)
    text = str(v).strip().replace("'", "''")
    return f"'{text}'"


def main():
    if not os.path.exists(XLSX):
        sys.exit(f"找不到数据底稿：{XLSX}，请先运行 python tools/build_mock_data.py")

    wb = load_workbook(XLSX, data_only=True)
    tables = {name: read_table(wb, name) for name in TABLES}

    users = {int(r["id"]) for r in tables["sys_user"][1]}
    types = {int(r["id"]) for r in tables["room_type"][1]}
    rooms = {int(r["id"]): int(r["type_id"]) for r in tables["room"][1]}
    bookings = {int(r["id"]): r for r in tables["booking"][1]}

    errors = []

    # 1. 外键完整性
    for r in tables["room"][1]:
        if int(r["type_id"]) not in types:
            errors.append(f"room id={r['id']} 的 type_id={r['type_id']} 在 room_type 中不存在")
    for r in tables["booking"][1]:
        if int(r["user_id"]) not in users:
            errors.append(f"booking id={r['id']} 的 user_id={r['user_id']} 在 sys_user 中不存在")
        if int(r["room_id"]) not in rooms:
            errors.append(f"booking id={r['id']} 的 room_id={r['room_id']} 在 room 中不存在")
    for r in tables["payment_record"][1]:
        if int(r["booking_id"]) not in bookings:
            errors.append(f"payment id={r['id']} 的 booking_id={r['booking_id']} 在 booking 中不存在")

    # 2. 日期冲突：同房间有效订单不得重叠
    by_room = {}
    for r in tables["booking"][1]:
        if str(r["status"]).upper() in ACTIVE_STATUS:
            by_room.setdefault(int(r["room_id"]), []).append(r)
    for room_id, items in by_room.items():
        items.sort(key=lambda x: str(x["start_date"]))
        for i in range(len(items) - 1):
            cur, nxt = items[i], items[i + 1]
            if str(nxt["start_date"]) < str(cur["end_date"]):
                errors.append(
                    f"房间 {room_id} 存在日期重叠的有效订单："
                    f"订单 {cur['booking_no']}（{cur['start_date']}~{cur['end_date']}）"
                    f"与订单 {nxt['booking_no']}（{nxt['start_date']}~{nxt['end_date']}）")

    # 3. 金额一致
    for r in tables["payment_record"][1]:
        bk = bookings[int(r["booking_id"])]
        if abs(float(r["amount"]) - float(bk["total_price"])) > 0.001:
            errors.append(f"支付 {r['trade_no']} 金额 {r['amount']} 与订单 {bk['booking_no']} 总价 {bk['total_price']} 不一致")

    if errors:
        print("数据校验未通过，共 %d 处问题：" % len(errors))
        for e in errors:
            print("  -", e)
        sys.exit(1)

    # 生成 SQL
    lines = [
        "-- =====================================================================",
        "-- 酒店预订系统  初始化数据脚本 data.sql",
        "-- 数据来源：data/酒店预订模拟数据.xlsx（由 tools/gen_data_sql.py 生成，请勿手工修改）",
        "-- 演示账号统一密码：123456（库中为 BCrypt 密文）",
        "-- 执行顺序符合外键依赖，需先执行 schema.sql",
        "-- =====================================================================",
        "",
        "USE hotel_db;",
        "",
        "SET NAMES utf8mb4;",
        "",
        "-- 允许脚本重复执行：先按外键逆序清空数据",
        "SET FOREIGN_KEY_CHECKS = 0;",
    ]
    for name in reversed(TABLES):
        lines.append(f"TRUNCATE TABLE {name};")
    lines += ["SET FOREIGN_KEY_CHECKS = 1;", ""]

    for name in TABLES:
        headers, data = tables[name]
        lines.append(f"-- ---------------------------- {name}（{len(data)} 条） ----------------------------")
        cols = ", ".join(headers)
        for r in data:
            vals = ", ".join(sql_literal(r[h]) for h in headers)
            lines.append(f"INSERT INTO {name} ({cols}) VALUES ({vals});")
        lines.append("")

    with open(OUT_SQL, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    print("已生成:", OUT_SQL)
    for name in TABLES:
        print(f"  {name}: {len(tables[name][1])} 行")


if __name__ == "__main__":
    main()