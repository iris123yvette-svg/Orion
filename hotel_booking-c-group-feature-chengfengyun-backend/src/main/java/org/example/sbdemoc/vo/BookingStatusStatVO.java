package org.example.sbdemoc.vo;

import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 订单状态分组统计结果，为契约 ⑱ 每日统计接口预留的数据底表聚合。
 * <p>字段明细待 ④ 号确定后按契约补充，本类只提供聚合口径。</p>
 */
@Data
public class BookingStatusStatVO implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 订单状态 */
    private String status;

    /** 该状态订单数 */
    private Long orderCount;

    /** 该状态订单总金额 */
    private BigDecimal amount;
}