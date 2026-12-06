# -*- coding: utf-8 -*-
"""
生成《酒店预订系统》字段字典：
  data/字段字典.xlsx  —— 提交用（表结构清单 + 连接池参数说明）
  docs/字段字典.md    —— 报告与代码走查时快速查阅

字段字典五项：字段名、含义、类型、取值示例、是否必填，另附约束/索引列。
"""

import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(BASE, "data", "字段字典.xlsx")
MD = os.path.join(BASE, "docs", "字段字典.md")

HEADERS = ["序号", "表名", "表含义", "字段名", "数据类型", "字段含义", "取值示例", "是否必填", "约束 / 索引 / 说明"]

FIELDS = [
    # sys_user
    ("sys_user", "系统用户表", "id", "BIGINT", "用户ID", "1", "是", "主键，自增"),
    ("sys_user", "系统用户表", "username", "VARCHAR(50)", "登录账号", "member01", "是", "唯一索引 uk_username"),
    ("sys_user", "系统用户表", "password", "VARCHAR(100)", "密码（BCrypt 密文）", "$2a$10$/D41MHeQybiRSij...", "是", "长度 60，禁止明文"),
    ("sys_user", "系统用户表", "role", "VARCHAR(20)", "角色", "MEMBER", "是", "GUEST / MEMBER / RECEPTIONIST / ADMIN，索引 idx_role"),
    ("sys_user", "系统用户表", "real_name", "VARCHAR(50)", "真实姓名", "张三", "否", "页面展示用"),
    ("sys_user", "系统用户表", "phone", "VARCHAR(20)", "手机号", "13800000004", "否", "模拟数据，统一 138xxxx 形式"),
    ("sys_user", "系统用户表", "status", "TINYINT", "账号状态", "1", "是", "1 启用 / 0 禁用，默认 1"),
    # room_type
    ("room_type", "房型表", "id", "BIGINT", "房型ID", "1", "是", "主键，自增"),
    ("room_type", "房型表", "name", "VARCHAR(50)", "房型名称", "标准双人间", "是", "唯一索引 uk_name"),
    ("room_type", "房型表", "price", "DECIMAL(10,2)", "门市价（元/晚）", "298.00", "是", "两位小数，订单总价按此计算"),
    ("room_type", "房型表", "bed_type", "VARCHAR(20)", "床型", "双床", "是", "大床 / 双床 / 三床 / 单床"),
    ("room_type", "房型表", "image", "VARCHAR(255)", "房型图片地址", "/img/room/standard-twin.jpg", "否", "静态资源相对路径"),
    ("room_type", "房型表", "description", "VARCHAR(500)", "房型描述", "25㎡，两张1.2米单人床，含双早", "否", "面积、设施、早餐说明"),
    # room
    ("room", "房间表", "id", "BIGINT", "房间ID", "1", "是", "主键，自增"),
    ("room", "房间表", "room_no", "VARCHAR(10)", "房间号", "301", "是", "唯一索引 uk_room_no"),
    ("room", "房间表", "type_id", "BIGINT", "房型ID", "1", "是", "外键 fk_hotel_room_type -> room_type.id，索引 idx_type_id"),
    ("room", "房间表", "floor", "INT", "所在楼层", "3", "是", "2—5 层"),
    ("room", "房间表", "status", "VARCHAR(20)", "房间状态", "AVAILABLE", "是", "AVAILABLE / BOOKED / MAINTENANCE，默认 AVAILABLE，索引 idx_status"),
    # booking
    ("booking", "预订单表", "id", "BIGINT", "订单ID", "1", "是", "主键，自增"),
    ("booking", "预订单表", "booking_no", "VARCHAR(32)", "订单号", "BK20261210001", "是", "唯一索引 uk_booking_no，BK+入住日期+3位序号"),
    ("booking", "预订单表", "user_id", "BIGINT", "下单用户ID", "4", "是", "外键 fk_hotel_booking_user -> sys_user.id，索引 idx_user_id"),
    ("booking", "预订单表", "room_id", "BIGINT", "预订房间ID", "1", "是", "外键 fk_hotel_booking_room -> room.id，联合索引 idx_room_date"),
    ("booking", "预订单表", "start_date", "DATE", "入住日期", "2026-12-10", "是", "格式 yyyy-MM-dd"),
    ("booking", "预订单表", "end_date", "DATE", "离店日期", "2026-12-12", "是", "必须晚于 start_date，CHECK 约束 ck_booking_date"),
    ("booking", "预订单表", "total_price", "DECIMAL(10,2)", "订单总价", "596.00", "是", "房型单价 × 晚数，两位小数"),
    ("booking", "预订单表", "status", "VARCHAR(20)", "订单状态", "PAID", "是", "PENDING / PAID / CHECKED_IN / COMPLETED / CANCELLED / EXPIRED，索引 idx_status"),
    ("booking", "预订单表", "create_time", "DATETIME", "下单时间", "2026-12-05 09:30:00", "是", "默认 CURRENT_TIMESTAMP"),
    # payment_record
    ("payment_record", "支付记录表", "id", "BIGINT", "支付记录ID", "1", "是", "主键，自增"),
    ("payment_record", "支付记录表", "booking_id", "BIGINT", "关联订单ID", "1", "是", "外键 fk_hotel_payment_booking -> booking.id，索引 idx_booking_id"),
    ("payment_record", "支付记录表", "pay_method", "VARCHAR(20)", "支付方式", "ALIPAY", "是", "ALIPAY / WECHAT / CARD"),
    ("payment_record", "支付记录表", "amount", "DECIMAL(10,2)", "支付金额", "596.00", "是", "等于对应订单 total_price"),
    ("payment_record", "支付记录表", "status", "VARCHAR(20)", "支付状态", "SUCCESS", "是", "PENDING / SUCCESS / REFUNDED，默认 PENDING，索引 idx_status"),
    ("payment_record", "支付记录表", "trade_no", "VARCHAR(32)", "支付流水号", "PAY20261205001", "是", "唯一索引 uk_trade_no，PAY+日期+3位序号"),
    ("payment_record", "支付记录表", "paid_time", "DATETIME", "支付完成时间", "2026-12-05 10:12:00", "否", "未支付为 NULL"),
]

POOL = [
    ("spring.datasource.druid.initial-size", "5", "启动即建 5 条连接，避免首批请求集中建连抖动"),
    ("spring.datasource.druid.min-idle", "5", "最小空闲连接数，低于该值后台异步补充"),
    ("spring.datasource.druid.max-active", "20", "最大活跃连接数，课程演示并发量小，超过 20 反而压垮数据库"),
    ("spring.datasource.druid.max-wait", "60000", "获取连接最长等待 60s，超时抛异常而不是无限挂起"),
    ("spring.datasource.druid.time-between-eviction-runs-millis", "60000", "每 60s 检测一次空闲连接"),
    ("spring.datasource.druid.min-evictable-idle-time-millis", "300000", "空闲超过 5 分钟的连接回收"),
    ("spring.datasource.druid.validation-query", "SELECT 1", "保活检测语句"),
    ("spring.datasource.druid.test-while-idle", "true", "空闲时检测，防止拿到被 MySQL 断开的连接"),
    ("spring.datasource.druid.pool-prepared-statements", "false", "MySQL 不支持服务端预编译缓存，保持 false"),
    ("spring.datasource.druid.filters", "stat,slf4j", "stat 采集慢 SQL，slf4j 输出到日志"),
    ("spring.datasource.druid.connection-properties", "druid.stat.mergeSql=true;druid.stat.slowSqlMillis=2000", "SQL 合并统计，超过 2s 记为慢 SQL"),
]

thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
head_font = Font(bold=True, color="FFFFFF")
head_fill = PatternFill("solid", fgColor="2F5597")
center = Alignment(horizontal="center", vertical="center", wrap_text=True)


def style_header(ws, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = head_font
        cell.fill = head_fill
        cell.alignment = center
        cell.border = border
    ws.freeze_panes = "A2"


wb = Workbook()
ws = wb.active
ws.title = "字段字典"
ws.append(HEADERS)
style_header(ws, len(HEADERS))

for i, row in enumerate(FIELDS, start=1):
    ws.append([i] + list(row))

widths = [6, 16, 14, 14, 15, 20, 30, 9, 46]
for c, w in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(c)].width = w
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(HEADERS)):
    for cell in row:
        cell.border = border
        cell.alignment = Alignment(vertical="center", wrap_text=True)

ws2 = wb.create_sheet("连接池参数")
ws2.append(["参数", "取值", "调优依据"])
style_header(ws2, 3)
for row in POOL:
    ws2.append(list(row))
ws2.column_dimensions["A"].width = 56
ws2.column_dimensions["B"].width = 44
ws2.column_dimensions["C"].width = 62
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row, max_col=3):
    for cell in row:
        cell.border = border
        cell.alignment = Alignment(vertical="center", wrap_text=True)

os.makedirs(os.path.dirname(XLSX), exist_ok=True)
os.makedirs(os.path.dirname(MD), exist_ok=True)
wb.save(XLSX)

# Markdown 版
lines = ["# 字段字典（酒店预订系统 v1.1 契约）", "",
         "> 与 `data/字段字典.xlsx` 同步生成；五项：字段名、含义、类型、取值示例、是否必填。", ""]
cur = None
for table, tname, col, typ, mean, sample, required, note in FIELDS:
    if table != cur:
        cur = table
        lines += ["", f"## {table}（{tname}）", "",
                  "| 字段名 | 含义 | 类型 | 取值示例 | 是否必填 | 约束 / 说明 |",
                  "| --- | --- | --- | --- | --- | --- |"]
    lines.append(f"| `{col}` | {mean} | {typ} | {sample} | {required} | {note} |")

lines += ["", "## Druid 连接池参数", "",
          "| 参数 | 取值 | 调优依据 |", "| --- | --- | --- |"]
for p, v, why in POOL:
    lines.append(f"| `{p}` | {v} | {why} |")

with open(MD, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines))

print("已生成:", XLSX)
print("已生成:", MD, "共", len(FIELDS), "个字段")