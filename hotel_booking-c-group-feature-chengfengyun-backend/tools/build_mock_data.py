# -*- coding: utf-8 -*-
"""
生成《酒店预订系统》模拟数据底稿 data/酒店预订模拟数据.xlsx

设计思路：
1. 所有入库数据先落成 Excel 底稿（一张表一个 sheet），Excel 是唯一数据源；
2. 再由 gen_data_sql.py 读取该底稿生成 src/main/resources/db/data.sql；
3. 数据之间满足业务约束：房间与房型外键一致、同房间有效预订日期不重叠、
   订单状态与支付记录状态匹配、订单总价 = 房型单价 × 晚数。

基准日期 2026-12-05（项目开发当日），据此区分历史订单与未来订单。
"""

import datetime as dt
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# 所有演示账号统一密码 123456 的 BCrypt 密文（cost=10，$2a 前缀，Spring Security 可直接校验）
PWD_HASH = "$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW"

TODAY = dt.date(2026, 12, 5)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "data")
OUT_FILE = os.path.join(OUT_DIR, "酒店预订模拟数据.xlsx")

# ---------------------------------------------------------------------------
# 1. 系统用户
# ---------------------------------------------------------------------------
USERS = [
    # id, username, password, role, real_name, phone, status
    (1, "admin", PWD_HASH, "ADMIN", "系统管理员", "13800000001", 1),
    (2, "reception01", PWD_HASH, "RECEPTIONIST", "前台-周敏", "13800000002", 1),
    (3, "reception02", PWD_HASH, "RECEPTIONIST", "前台-杨帆", "13800000003", 1),
    (4, "member01", PWD_HASH, "MEMBER", "张三", "13800000004", 1),
    (5, "member02", PWD_HASH, "MEMBER", "李四", "13800000005", 1),
    (6, "member03", PWD_HASH, "MEMBER", "王五", "13800000006", 1),
    (7, "member04", PWD_HASH, "MEMBER", "赵六", "13800000007", 1),
    (8, "member05", PWD_HASH, "MEMBER", "孙七", "13800000008", 1),
    (9, "member06", PWD_HASH, "MEMBER", "周小雨", "13800000009", 0),  # 禁用账号，用于验证登录拦截
    (10, "guest01", PWD_HASH, "GUEST", "游客甲", None, 1),
    (11, "guest02", PWD_HASH, "GUEST", "游客乙", None, 1),
    (12, "member07", PWD_HASH, "MEMBER", "吴楠", "13800000012", 1),
]

# ---------------------------------------------------------------------------
# 2. 房型
# ---------------------------------------------------------------------------
ROOM_TYPES = [
    # id, name, price, bed_type, image, description
    (1, "标准双人间", 298.00, "双床", "/img/room/standard-twin.jpg",
     "25㎡，两张1.2米单人床，含双早，免费WiFi，独立卫浴"),
    (2, "高级大床房", 358.00, "大床", "/img/room/deluxe-king.jpg",
     "28㎡，1.8米大床，含双早，办公桌椅，落地窗"),
    (3, "家庭三人间", 468.00, "三床", "/img/room/family-triple.jpg",
     "35㎡，一张1.8米大床加一张1.2米单人床，适合家庭出行"),
    (4, "商务套房", 688.00, "大床", "/img/room/business-suite.jpg",
     "45㎡，一室一厅，会客区，浴缸，含双早与延迟退房"),
    (5, "经济单人间", 198.00, "单床", "/img/room/economy-single.jpg",
     "18㎡，1.2米单人床，无窗，公共卫浴，适合短住"),
]

# ---------------------------------------------------------------------------
# 3. 房间：2—5 层，共 30 间
# ---------------------------------------------------------------------------
ROOM_LAYOUT = [(2, 8), (3, 8), (4, 7), (5, 7)]
TYPE_PATTERN = [1, 2, 1, 3, 2, 1, 4, 2,
                3, 1, 2, 5, 1, 3, 2, 1,
                4, 2, 1, 3, 5, 2, 1, 2,
                3, 1, 4, 2, 1, 5]
MAINTENANCE_IDX = {7, 18, 28}      # 维修房：208、407、506
CHECKED_IN_IDX = {0, 8, 16, 24}    # 当前在住：201、301、401、501

rooms = []
idx = 0
for floor, count in ROOM_LAYOUT:
    for n in range(1, count + 1):
        rooms.append((floor * 100 + n, floor, TYPE_PATTERN[idx], idx))
        idx += 1


# ---------------------------------------------------------------------------
# 4. 预订单
# ---------------------------------------------------------------------------
def price_of(type_id):
    return {t[0]: t[2] for t in ROOM_TYPES}[type_id]


bookings = []          # (id, booking_no, user_id, room_id, start, end, total, status, create_time)
payments = []          # (id, booking_id, pay_method, amount, status, trade_no, paid_time)

booking_seq = {}
pay_seq = {}
member_ids = [4, 5, 6, 7, 8, 12]
booking_id = 0
payment_id = 0


def next_no(prefix, day, counter):
    key = day.strftime("%Y%m%d")
    counter[key] = counter.get(key, 0) + 1
    return f"{prefix}{key}{counter[key]:03d}"


def add_booking(room_id, room_type, start, nights, status, user_id, create_time):
    global booking_id, payment_id
    booking_id += 1
    end = start + dt.timedelta(days=nights)
    total = round(price_of(room_type) * nights, 2)
    no = next_no("BK", start, booking_seq)
    bookings.append((booking_id, no, user_id, room_id, start, end, total, status, create_time))

    # 支付记录与订单状态保持一致
    if status in ("COMPLETED", "CHECKED_IN", "PAID"):
        pay_status, paid_time = "SUCCESS", create_time + dt.timedelta(minutes=12)
    elif status == "CANCELLED" and booking_id % 2 == 0:
        pay_status, paid_time = "REFUNDED", create_time + dt.timedelta(minutes=12)
    else:
        return
    payment_id += 1
    method = ["ALIPAY", "WECHAT", "CARD"][booking_id % 3]
    trade_no = next_no("PAY", paid_time.date(), pay_seq)
    payments.append((payment_id, booking_id, method, total, pay_status, trade_no,
                     paid_time.strftime("%Y-%m-%d %H:%M:%S")))


for room_no, floor, type_id, i in rooms:
    user_id = member_ids[i % len(member_ids)]

    # 历史订单：11 月中下旬入住，已离店
    a_start = dt.date(2026, 11, 18) + dt.timedelta(days=i % 8)
    a_status = "CANCELLED" if i % 9 == 4 else "COMPLETED"
    a_create = dt.datetime.combine(a_start - dt.timedelta(days=3 + i % 5), dt.time(9, 30))
    add_booking(i + 1, type_id, a_start, 2 + i % 3, a_status, user_id, a_create)

    # 在住订单：12-03 入住，12-07 离店
    if i in CHECKED_IN_IDX:
        add_booking(i + 1, type_id, dt.date(2026, 12, 3), 4, "CHECKED_IN", user_id,
                    dt.datetime(2026, 12, 3, 14, 20))

    # 未来订单：12 月 9 日起，状态覆盖 PENDING / PAID / CANCELLED / EXPIRED
    if i % 3 == 2 or i in MAINTENANCE_IDX:
        continue
    b_start = dt.date(2026, 12, 9) + dt.timedelta(days=i % 12)
    b_status = {0: "PENDING", 1: "EXPIRED", 2: "CANCELLED"}.get(i % 5, "PAID")
    if b_status == "PENDING":
        b_create = dt.datetime(2026, 12, 5, 8, 15)          # 今日刚下单，等待支付
    elif b_status == "EXPIRED":
        b_create = dt.datetime(2026, 12, 4, 10, 0)          # 超时未支付，已被定时任务释放
    else:
        b_create = dt.datetime.combine(b_start - dt.timedelta(days=6 + i % 4), dt.time(20, 5))
    add_booking(i + 1, type_id, b_start, 1 + i % 3, b_status, member_ids[(i + 2) % len(member_ids)], b_create)


# ---------------------------------------------------------------------------
# 5. 房间状态
# ---------------------------------------------------------------------------
room_rows = []
for room_no, floor, type_id, i in rooms:
    if i in MAINTENANCE_IDX:
        st = "MAINTENANCE"
    elif i in CHECKED_IN_IDX:
        st = "BOOKED"
    else:
        st = "AVAILABLE"
    room_rows.append((room_no, type_id, floor, st))


# ---------------------------------------------------------------------------
# 6. 写出 Excel
# ---------------------------------------------------------------------------
SHEETS = [
    ("sys_user", ["id", "username", "password", "role", "real_name", "phone", "status"], USERS),
    ("room_type", ["id", "name", "price", "bed_type", "image", "description"], ROOM_TYPES),
    ("room", ["id", "room_no", "type_id", "floor", "status"],
     [(k + 1, r[0], r[1], r[2], r[3]) for k, r in enumerate(room_rows)]),
    ("booking", ["id", "booking_no", "user_id", "room_id", "start_date", "end_date",
                 "total_price", "status", "create_time"], bookings),
    ("payment_record", ["id", "booking_id", "pay_method", "amount", "status", "trade_no", "paid_time"],
     payments),
]

os.makedirs(OUT_DIR, exist_ok=True)
wb = Workbook()
wb.remove(wb.active)

head_font = Font(bold=True, color="FFFFFF")
head_fill = PatternFill("solid", fgColor="2F5597")


def write_sheet(title, headers, rows):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = head_font
        cell.fill = head_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in rows:
        vals = []
        for v in row:
            if isinstance(v, (dt.date, dt.datetime)):
                vals.append(v.strftime("%Y-%m-%d" if isinstance(v, dt.date) and not isinstance(v, dt.datetime)
                                       else "%Y-%m-%d %H:%M:%S"))
            else:
                vals.append(v)
        ws.append(vals)
    widths = {"description": 46, "image": 34, "password": 62, "create_time": 20, "paid_time": 20}
    for c, h in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(c)].width = widths.get(h, max(10, len(h) + 6))
    ws.freeze_panes = "A2"


note = wb.create_sheet("说明")
note_rows = [
    ["酒店预订系统 模拟数据底稿"],
    [""],
    ["用途", "本文件是数据访问层的唯一数据源，修改后运行 python tools/gen_data_sql.py 重新生成 data.sql"],
    ["基准日期", "2026-12-05，据此把订单划分为历史（COMPLETED）、在住（CHECKED_IN）、未来（PAID/PENDING）"],
    ["演示账号", "admin / reception01 / member01 等，统一密码 123456（库中存 BCrypt 密文）"],
    ["订单号规则", "BK + 入住日期 yyyyMMdd + 3 位序号，如 BK20261210001"],
    ["支付流水规则", "PAY + 支付日期 yyyyMMdd + 3 位序号，如 PAY20261205001"],
    ["数据约束", "同房间有效订单（PENDING/PAID/CHECKED_IN）日期互不重叠；EXPIRED、CANCELLED 不占用房间"],
    ["sheet 顺序", "sys_user → room_type → room → booking → payment_record，导入时按此顺序满足外键"],
]
for r in note_rows:
    note.append(r)
note.column_dimensions["A"].width = 16
note.column_dimensions["B"].width = 90
note["A1"].font = Font(bold=True, size=14)

for title, headers, rows in SHEETS:
    write_sheet(title, headers, rows)

wb.save(OUT_FILE)

print("已生成:", OUT_FILE)
print("sys_user", len(USERS), "room_type", len(ROOM_TYPES), "room", len(room_rows),
      "booking", len(bookings), "payment_record", len(payments))