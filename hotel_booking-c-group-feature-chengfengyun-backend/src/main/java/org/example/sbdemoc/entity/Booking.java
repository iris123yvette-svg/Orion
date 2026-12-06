package org.example.sbdemoc.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 预订单表 booking（核心业务表）。
 * <p>状态机：PENDING → PAID → CHECKED_IN → COMPLETED，PENDING/PAID 可转 CANCELLED，
 * PENDING 超时可转 EXPIRED。</p>
 */
@Data
@TableName("booking")
public class Booking implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 订单ID，主键自增 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 订单号：BK + 入住日期 yyyyMMdd + 3 位序号 */
    private String bookingNo;

    /** 下单用户ID -> sys_user.id */
    private Long userId;

    /** 预订房间ID -> room.id */
    private Long roomId;

    /** 入住日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate startDate;

    /** 离店日期，必须晚于入住日期 */
    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate endDate;

    /** 订单总价 = 房型单价 × 入住晚数 */
    private BigDecimal totalPrice;

    /** 订单状态：PENDING / PAID / CHECKED_IN / COMPLETED / CANCELLED / EXPIRED */
    private String status;

    /** 下单时间，插入时留空即由数据库默认值 CURRENT_TIMESTAMP 填充 */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime createTime;
}