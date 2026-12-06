-- =====================================================================
-- 酒店预订系统  数据库建表脚本 schema.sql
-- 依据：《酒店预订系统接口契约 v1.1》第 3 章 5 张表字段
-- 环境：MySQL 8.0 / utf8mb4
-- 执行方式：mysql -uroot -p < schema.sql
-- 说明：本脚本只建库建表，不写数据；初始化数据见同目录 data.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS hotel_db
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_general_ci;

USE hotel_db;

-- 先删子表再删父表，保证脚本可重复执行（纯净环境初始化）
DROP TABLE IF EXISTS payment_record;
DROP TABLE IF EXISTS booking;
DROP TABLE IF EXISTS room;
DROP TABLE IF EXISTS room_type;
DROP TABLE IF EXISTS sys_user;

-- 说明：本机若残留早期 10 张表（t_room / t_room_type / t_guest / t_reservation / t_payment 等）的旧设计，
-- 与本契约 v1.1 的 5 张表无关，确认后可用以下语句清理，脚本本身不做删除以免误伤：
-- SET FOREIGN_KEY_CHECKS = 0;
-- DROP TABLE IF EXISTS t_payment, t_reservation, t_room, t_room_type, t_guest,
--                      sys_user_role, sys_role_menu, sys_role, sys_menu;
-- SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- 1. sys_user 系统用户表
-- ---------------------------------------------------------------------
CREATE TABLE sys_user
(
    id        BIGINT       NOT NULL AUTO_INCREMENT COMMENT '用户ID，主键自增',
    username  VARCHAR(50)  NOT NULL COMMENT '登录账号，唯一',
    password  VARCHAR(100) NOT NULL COMMENT '密码，BCrypt 密文，禁止明文存储',
    role      VARCHAR(20)  NOT NULL COMMENT '角色：GUEST 游客 / MEMBER 会员 / RECEPTIONIST 前台 / ADMIN 管理员',
    real_name VARCHAR(50)  DEFAULT NULL COMMENT '真实姓名，页面展示用',
    phone     VARCHAR(20)  DEFAULT NULL COMMENT '手机号，模拟数据统一使用 138xxxx0001 形式',
    status    TINYINT      NOT NULL DEFAULT 1 COMMENT '账号状态：1 启用 / 0 禁用',
    PRIMARY KEY (id),
    UNIQUE KEY uk_username (username),
    KEY idx_role (role)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='系统用户表';

-- ---------------------------------------------------------------------
-- 2. room_type 房型表（与 room 一对多）
-- ---------------------------------------------------------------------
CREATE TABLE room_type
(
    id          BIGINT         NOT NULL AUTO_INCREMENT COMMENT '房型ID，主键自增',
    name        VARCHAR(50)    NOT NULL COMMENT '房型名称，如标准双人间',
    price       DECIMAL(10, 2) NOT NULL COMMENT '门市价（元/晚），保留两位小数',
    bed_type    VARCHAR(20)    NOT NULL COMMENT '床型：大床 / 双床 / 三床 / 单床',
    image       VARCHAR(255)   DEFAULT NULL COMMENT '房型图片地址（静态资源相对路径）',
    description VARCHAR(500)   DEFAULT NULL COMMENT '房型描述：面积、设施、早餐等',
    PRIMARY KEY (id),
    UNIQUE KEY uk_name (name)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='房型表';

-- ---------------------------------------------------------------------
-- 3. room 房间表
-- ---------------------------------------------------------------------
CREATE TABLE room
(
    id      BIGINT      NOT NULL AUTO_INCREMENT COMMENT '房间ID，主键自增',
    room_no VARCHAR(10) NOT NULL COMMENT '房间号，如 301，唯一',
    type_id BIGINT      NOT NULL COMMENT '房型ID，外键 -> room_type.id',
    floor   INT         NOT NULL COMMENT '所在楼层',
    status  VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE' COMMENT '房间状态：AVAILABLE 可用 / BOOKED 已预订 / MAINTENANCE 维修',
    PRIMARY KEY (id),
    UNIQUE KEY uk_room_no (room_no),
    KEY idx_type_id (type_id),
    KEY idx_status (status),
    CONSTRAINT fk_hotel_room_type FOREIGN KEY (type_id) REFERENCES room_type (id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='房间表';

-- ---------------------------------------------------------------------
-- 4. booking 预订单表（核心业务表）
-- ---------------------------------------------------------------------
CREATE TABLE booking
(
    id          BIGINT         NOT NULL AUTO_INCREMENT COMMENT '订单ID，主键自增',
    booking_no  VARCHAR(32)    NOT NULL COMMENT '订单号，规则 BK + 入住日期 yyyyMMdd + 3 位序号',
    user_id     BIGINT         NOT NULL COMMENT '下单用户ID，外键 -> sys_user.id',
    room_id     BIGINT         NOT NULL COMMENT '预订房间ID，外键 -> room.id',
    start_date  DATE           NOT NULL COMMENT '入住日期 yyyy-MM-dd',
    end_date    DATE           NOT NULL COMMENT '离店日期 yyyy-MM-dd，必须晚于入住日期',
    total_price DECIMAL(10, 2) NOT NULL COMMENT '订单总价 = 房型单价 × 入住晚数',
    status      VARCHAR(20)    NOT NULL COMMENT '订单状态：PENDING / PAID / CHECKED_IN / COMPLETED / CANCELLED / EXPIRED',
    create_time DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '下单时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_booking_no (booking_no),
    KEY idx_user_id (user_id),
    KEY idx_status (status),
    KEY idx_room_date (room_id, start_date, end_date),
    CONSTRAINT fk_hotel_booking_user FOREIGN KEY (user_id) REFERENCES sys_user (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_hotel_booking_room FOREIGN KEY (room_id) REFERENCES room (id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_booking_date CHECK (end_date > start_date)
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='预订单表';

-- ---------------------------------------------------------------------
-- 5. payment_record 支付记录表
-- ---------------------------------------------------------------------
CREATE TABLE payment_record
(
    id         BIGINT         NOT NULL AUTO_INCREMENT COMMENT '支付记录ID，主键自增',
    booking_id BIGINT         NOT NULL COMMENT '关联订单ID，外键 -> booking.id',
    pay_method VARCHAR(20)    NOT NULL COMMENT '支付方式：ALIPAY / WECHAT / CARD',
    amount     DECIMAL(10, 2) NOT NULL COMMENT '支付金额，等于订单总价',
    status     VARCHAR(20)    NOT NULL DEFAULT 'PENDING' COMMENT '支付状态：PENDING 待支付 / SUCCESS 成功 / REFUNDED 已退款',
    trade_no   VARCHAR(32)    NOT NULL COMMENT '支付流水号，规则 PAY + 日期 yyyyMMdd + 3 位序号，唯一',
    paid_time  DATETIME       DEFAULT NULL COMMENT '支付完成时间，未支付为 NULL',
    PRIMARY KEY (id),
    UNIQUE KEY uk_trade_no (trade_no),
    KEY idx_booking_id (booking_id),
    KEY idx_status (status),
    CONSTRAINT fk_hotel_payment_booking FOREIGN KEY (booking_id) REFERENCES booking (id)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE = InnoDB
  DEFAULT CHARSET = utf8mb4 COMMENT ='支付记录表';