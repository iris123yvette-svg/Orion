package org.example.sbdemoc.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Param;
import org.example.sbdemoc.entity.PaymentRecord;

/**
 * 支付记录 Mapper。
 */
public interface PaymentRecordMapper extends BaseMapper<PaymentRecord> {

    /**
     * 按订单ID查询最新一条支付记录（发起支付、退款前校验使用）。
     *
     * @param bookingId 订单ID
     * @return 支付记录，不存在返回 null
     */
    PaymentRecord selectLatestByBookingId(@Param("bookingId") Long bookingId);
}