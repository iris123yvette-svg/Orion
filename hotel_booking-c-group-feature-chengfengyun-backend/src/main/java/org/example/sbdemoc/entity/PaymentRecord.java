package org.example.sbdemoc.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * 支付记录表 payment_record。
 * <p>status 取值 PENDING / SUCCESS / REFUNDED。</p>
 */
@Data
@TableName("payment_record")
public class PaymentRecord implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 支付记录ID，主键自增 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 关联订单ID -> booking.id */
    private Long bookingId;

    /** 支付方式：ALIPAY / WECHAT / CARD */
    private String payMethod;

    /** 支付金额 */
    private BigDecimal amount;

    /** 支付状态：PENDING / SUCCESS / REFUNDED */
    private String status;

    /** 支付流水号：PAY + 日期 yyyyMMdd + 3 位序号 */
    private String tradeNo;

    /** 支付完成时间，未支付为 null */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss")
    private LocalDateTime paidTime;
}