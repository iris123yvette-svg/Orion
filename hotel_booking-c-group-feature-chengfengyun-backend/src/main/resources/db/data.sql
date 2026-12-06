-- =====================================================================
-- 酒店预订系统  初始化数据脚本 data.sql
-- 数据来源：data/酒店预订模拟数据.xlsx（由 tools/gen_data_sql.py 生成，请勿手工修改）
-- 演示账号统一密码：123456（库中为 BCrypt 密文）
-- 执行顺序符合外键依赖，需先执行 schema.sql
-- =====================================================================

USE hotel_db;

SET NAMES utf8mb4;

-- 允许脚本重复执行：先按外键逆序清空数据
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE payment_record;
TRUNCATE TABLE booking;
TRUNCATE TABLE room;
TRUNCATE TABLE room_type;
TRUNCATE TABLE sys_user;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------- sys_user（12 条） ----------------------------
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (1, 'admin', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'ADMIN', '系统管理员', '13800000001', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (2, 'reception01', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'RECEPTIONIST', '前台-周敏', '13800000002', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (3, 'reception02', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'RECEPTIONIST', '前台-杨帆', '13800000003', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (4, 'member01', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '张三', '13800000004', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (5, 'member02', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '李四', '13800000005', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (6, 'member03', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '王五', '13800000006', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (7, 'member04', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '赵六', '13800000007', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (8, 'member05', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '孙七', '13800000008', 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (9, 'member06', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '周小雨', '13800000009', 0);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (10, 'guest01', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'GUEST', '游客甲', NULL, 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (11, 'guest02', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'GUEST', '游客乙', NULL, 1);
INSERT INTO sys_user (id, username, password, role, real_name, phone, status) VALUES (12, 'member07', '$2a$10$/D41MHeQybiRSij/dszKF.A4TSFR.xBqVSkIFSx.1wP.EZD6sqUlW', 'MEMBER', '吴楠', '13800000012', 1);

-- ---------------------------- room_type（5 条） ----------------------------
INSERT INTO room_type (id, name, price, bed_type, image, description) VALUES (1, '标准双人间', 298, '双床', '/img/room/standard-twin.jpg', '25㎡，两张1.2米单人床，含双早，免费WiFi，独立卫浴');
INSERT INTO room_type (id, name, price, bed_type, image, description) VALUES (2, '高级大床房', 358, '大床', '/img/room/deluxe-king.jpg', '28㎡，1.8米大床，含双早，办公桌椅，落地窗');
INSERT INTO room_type (id, name, price, bed_type, image, description) VALUES (3, '家庭三人间', 468, '三床', '/img/room/family-triple.jpg', '35㎡，一张1.8米大床加一张1.2米单人床，适合家庭出行');
INSERT INTO room_type (id, name, price, bed_type, image, description) VALUES (4, '商务套房', 688, '大床', '/img/room/business-suite.jpg', '45㎡，一室一厅，会客区，浴缸，含双早与延迟退房');
INSERT INTO room_type (id, name, price, bed_type, image, description) VALUES (5, '经济单人间', 198, '单床', '/img/room/economy-single.jpg', '18㎡，1.2米单人床，无窗，公共卫浴，适合短住');

-- ---------------------------- room（30 条） ----------------------------
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (1, 201, 1, 2, 'BOOKED');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (2, 202, 2, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (3, 203, 1, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (4, 204, 3, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (5, 205, 2, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (6, 206, 1, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (7, 207, 4, 2, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (8, 208, 2, 2, 'MAINTENANCE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (9, 301, 3, 3, 'BOOKED');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (10, 302, 1, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (11, 303, 2, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (12, 304, 5, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (13, 305, 1, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (14, 306, 3, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (15, 307, 2, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (16, 308, 1, 3, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (17, 401, 4, 4, 'BOOKED');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (18, 402, 2, 4, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (19, 403, 1, 4, 'MAINTENANCE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (20, 404, 3, 4, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (21, 405, 5, 4, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (22, 406, 2, 4, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (23, 407, 1, 4, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (24, 501, 2, 5, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (25, 502, 3, 5, 'BOOKED');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (26, 503, 1, 5, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (27, 504, 4, 5, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (28, 505, 2, 5, 'AVAILABLE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (29, 506, 1, 5, 'MAINTENANCE');
INSERT INTO room (id, room_no, type_id, floor, status) VALUES (30, 507, 5, 5, 'AVAILABLE');

-- ---------------------------- booking（51 条） ----------------------------
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (1, 'BK20261118001', 4, 1, '2026-11-18', '2026-11-20', 596, 'COMPLETED', '2026-11-15 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (2, 'BK20261203001', 4, 1, '2026-12-03', '2026-12-07', 1192, 'CHECKED_IN', '2026-12-03 14:20:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (3, 'BK20261209001', 6, 1, '2026-12-09', '2026-12-10', 298, 'PENDING', '2026-12-05 08:15:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (4, 'BK20261119001', 5, 2, '2026-11-19', '2026-11-22', 1074, 'COMPLETED', '2026-11-15 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (5, 'BK20261210001', 7, 2, '2026-12-10', '2026-12-12', 716, 'EXPIRED', '2026-12-04 10:00:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (6, 'BK20261120001', 6, 3, '2026-11-20', '2026-11-24', 1192, 'COMPLETED', '2026-11-15 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (7, 'BK20261121001', 7, 4, '2026-11-21', '2026-11-23', 936, 'COMPLETED', '2026-11-15 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (8, 'BK20261212001', 12, 4, '2026-12-12', '2026-12-13', 468, 'PAID', '2026-12-03 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (9, 'BK20261122001', 8, 5, '2026-11-22', '2026-11-25', 1074, 'CANCELLED', '2026-11-15 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (10, 'BK20261213001', 4, 5, '2026-12-13', '2026-12-15', 716, 'PAID', '2026-12-07 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (11, 'BK20261123001', 12, 6, '2026-11-23', '2026-11-27', 1192, 'COMPLETED', '2026-11-20 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (12, 'BK20261124001', 4, 7, '2026-11-24', '2026-11-26', 1376, 'COMPLETED', '2026-11-20 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (13, 'BK20261215001', 6, 7, '2026-12-15', '2026-12-16', 688, 'EXPIRED', '2026-12-04 10:00:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (14, 'BK20261125001', 5, 8, '2026-11-25', '2026-11-28', 1074, 'COMPLETED', '2026-11-20 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (15, 'BK20261118002', 6, 9, '2026-11-18', '2026-11-22', 1872, 'COMPLETED', '2026-11-12 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (16, 'BK20261203002', 6, 9, '2026-12-03', '2026-12-07', 1872, 'CHECKED_IN', '2026-12-03 14:20:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (17, 'BK20261119002', 7, 10, '2026-11-19', '2026-11-21', 596, 'COMPLETED', '2026-11-12 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (18, 'BK20261218001', 12, 10, '2026-12-18', '2026-12-19', 298, 'PAID', '2026-12-11 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (19, 'BK20261120002', 8, 11, '2026-11-20', '2026-11-23', 1074, 'COMPLETED', '2026-11-17 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (20, 'BK20261219001', 4, 11, '2026-12-19', '2026-12-21', 716, 'PENDING', '2026-12-05 08:15:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (21, 'BK20261121002', 12, 12, '2026-11-21', '2026-11-25', 792, 'COMPLETED', '2026-11-17 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (22, 'BK20261122002', 4, 13, '2026-11-22', '2026-11-24', 596, 'COMPLETED', '2026-11-17 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (23, 'BK20261209002', 6, 13, '2026-12-09', '2026-12-10', 298, 'CANCELLED', '2026-12-03 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (24, 'BK20261123002', 5, 14, '2026-11-23', '2026-11-26', 1404, 'CANCELLED', '2026-11-17 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (25, 'BK20261210002', 7, 14, '2026-12-10', '2026-12-12', 936, 'PAID', '2026-12-03 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (26, 'BK20261124002', 6, 15, '2026-11-24', '2026-11-28', 1432, 'COMPLETED', '2026-11-17 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (27, 'BK20261125002', 7, 16, '2026-11-25', '2026-11-27', 596, 'COMPLETED', '2026-11-22 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (28, 'BK20261212002', 12, 16, '2026-12-12', '2026-12-13', 298, 'PENDING', '2026-12-05 08:15:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (29, 'BK20261118003', 8, 17, '2026-11-18', '2026-11-21', 2064, 'COMPLETED', '2026-11-14 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (30, 'BK20261203003', 8, 17, '2026-12-03', '2026-12-07', 2752, 'CHECKED_IN', '2026-12-03 14:20:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (31, 'BK20261213002', 4, 17, '2026-12-13', '2026-12-15', 1376, 'EXPIRED', '2026-12-04 10:00:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (32, 'BK20261119003', 12, 18, '2026-11-19', '2026-11-23', 1432, 'COMPLETED', '2026-11-14 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (33, 'BK20261120003', 4, 19, '2026-11-20', '2026-11-22', 596, 'COMPLETED', '2026-11-14 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (34, 'BK20261121003', 5, 20, '2026-11-21', '2026-11-24', 1404, 'COMPLETED', '2026-11-14 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (35, 'BK20261216001', 7, 20, '2026-12-16', '2026-12-18', 936, 'PAID', '2026-12-07 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (36, 'BK20261122003', 6, 21, '2026-11-22', '2026-11-26', 792, 'COMPLETED', '2026-11-19 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (37, 'BK20261123003', 7, 22, '2026-11-23', '2026-11-25', 716, 'COMPLETED', '2026-11-19 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (38, 'BK20261218002', 12, 22, '2026-12-18', '2026-12-19', 358, 'EXPIRED', '2026-12-04 10:00:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (39, 'BK20261124003', 8, 23, '2026-11-24', '2026-11-27', 894, 'CANCELLED', '2026-11-19 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (40, 'BK20261219002', 4, 23, '2026-12-19', '2026-12-21', 596, 'CANCELLED', '2026-12-11 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (41, 'BK20261125003', 12, 24, '2026-11-25', '2026-11-29', 1432, 'COMPLETED', '2026-11-19 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (42, 'BK20261118004', 4, 25, '2026-11-18', '2026-11-20', 936, 'COMPLETED', '2026-11-11 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (43, 'BK20261203004', 4, 25, '2026-12-03', '2026-12-07', 1872, 'CHECKED_IN', '2026-12-03 14:20:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (44, 'BK20261209003', 6, 25, '2026-12-09', '2026-12-10', 468, 'PAID', '2026-12-03 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (45, 'BK20261119004', 5, 26, '2026-11-19', '2026-11-22', 894, 'COMPLETED', '2026-11-16 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (46, 'BK20261210003', 7, 26, '2026-12-10', '2026-12-12', 596, 'PENDING', '2026-12-05 08:15:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (47, 'BK20261120004', 6, 27, '2026-11-20', '2026-11-24', 2752, 'COMPLETED', '2026-11-16 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (48, 'BK20261121004', 7, 28, '2026-11-21', '2026-11-23', 716, 'COMPLETED', '2026-11-16 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (49, 'BK20261212003', 12, 28, '2026-12-12', '2026-12-13', 358, 'CANCELLED', '2026-12-03 20:05:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (50, 'BK20261122004', 8, 29, '2026-11-22', '2026-11-25', 894, 'COMPLETED', '2026-11-16 09:30:00');
INSERT INTO booking (id, booking_no, user_id, room_id, start_date, end_date, total_price, status, create_time) VALUES (51, 'BK20261123004', 12, 30, '2026-11-23', '2026-11-27', 792, 'COMPLETED', '2026-11-16 09:30:00');

-- ---------------------------- payment_record（39 条） ----------------------------
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (1, 1, 'WECHAT', 596, 'SUCCESS', 'PAY20261115001', '2026-11-15 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (2, 2, 'CARD', 1192, 'SUCCESS', 'PAY20261203001', '2026-12-03 14:32:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (3, 4, 'WECHAT', 1074, 'SUCCESS', 'PAY20261115002', '2026-11-15 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (4, 6, 'ALIPAY', 1192, 'SUCCESS', 'PAY20261115003', '2026-11-15 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (5, 7, 'WECHAT', 936, 'SUCCESS', 'PAY20261115004', '2026-11-15 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (6, 8, 'CARD', 468, 'SUCCESS', 'PAY20261203002', '2026-12-03 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (7, 10, 'WECHAT', 716, 'SUCCESS', 'PAY20261207001', '2026-12-07 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (8, 11, 'CARD', 1192, 'SUCCESS', 'PAY20261120001', '2026-11-20 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (9, 12, 'ALIPAY', 1376, 'SUCCESS', 'PAY20261120002', '2026-11-20 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (10, 14, 'CARD', 1074, 'SUCCESS', 'PAY20261120003', '2026-11-20 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (11, 15, 'ALIPAY', 1872, 'SUCCESS', 'PAY20261112001', '2026-11-12 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (12, 16, 'WECHAT', 1872, 'SUCCESS', 'PAY20261203003', '2026-12-03 14:32:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (13, 17, 'CARD', 596, 'SUCCESS', 'PAY20261112002', '2026-11-12 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (14, 18, 'ALIPAY', 298, 'SUCCESS', 'PAY20261211001', '2026-12-11 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (15, 19, 'WECHAT', 1074, 'SUCCESS', 'PAY20261117001', '2026-11-17 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (16, 21, 'ALIPAY', 792, 'SUCCESS', 'PAY20261117002', '2026-11-17 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (17, 22, 'WECHAT', 596, 'SUCCESS', 'PAY20261117003', '2026-11-17 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (18, 24, 'ALIPAY', 1404, 'REFUNDED', 'PAY20261117004', '2026-11-17 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (19, 25, 'WECHAT', 936, 'SUCCESS', 'PAY20261203004', '2026-12-03 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (20, 26, 'CARD', 1432, 'SUCCESS', 'PAY20261117005', '2026-11-17 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (21, 27, 'ALIPAY', 596, 'SUCCESS', 'PAY20261122001', '2026-11-22 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (22, 29, 'CARD', 2064, 'SUCCESS', 'PAY20261114001', '2026-11-14 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (23, 30, 'ALIPAY', 2752, 'SUCCESS', 'PAY20261203005', '2026-12-03 14:32:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (24, 32, 'CARD', 1432, 'SUCCESS', 'PAY20261114002', '2026-11-14 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (25, 33, 'ALIPAY', 596, 'SUCCESS', 'PAY20261114003', '2026-11-14 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (26, 34, 'WECHAT', 1404, 'SUCCESS', 'PAY20261114004', '2026-11-14 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (27, 35, 'CARD', 936, 'SUCCESS', 'PAY20261207002', '2026-12-07 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (28, 36, 'ALIPAY', 792, 'SUCCESS', 'PAY20261119001', '2026-11-19 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (29, 37, 'WECHAT', 716, 'SUCCESS', 'PAY20261119002', '2026-11-19 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (30, 40, 'WECHAT', 596, 'REFUNDED', 'PAY20261211002', '2026-12-11 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (31, 41, 'CARD', 1432, 'SUCCESS', 'PAY20261119003', '2026-11-19 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (32, 42, 'ALIPAY', 936, 'SUCCESS', 'PAY20261111001', '2026-11-11 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (33, 43, 'WECHAT', 1872, 'SUCCESS', 'PAY20261203006', '2026-12-03 14:32:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (34, 44, 'CARD', 468, 'SUCCESS', 'PAY20261203007', '2026-12-03 20:17:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (35, 45, 'ALIPAY', 894, 'SUCCESS', 'PAY20261116001', '2026-11-16 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (36, 47, 'CARD', 2752, 'SUCCESS', 'PAY20261116002', '2026-11-16 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (37, 48, 'ALIPAY', 716, 'SUCCESS', 'PAY20261116003', '2026-11-16 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (38, 50, 'CARD', 894, 'SUCCESS', 'PAY20261116004', '2026-11-16 09:42:00');
INSERT INTO payment_record (id, booking_id, pay_method, amount, status, trade_no, paid_time) VALUES (39, 51, 'ALIPAY', 792, 'SUCCESS', 'PAY20261116005', '2026-11-16 09:42:00');
