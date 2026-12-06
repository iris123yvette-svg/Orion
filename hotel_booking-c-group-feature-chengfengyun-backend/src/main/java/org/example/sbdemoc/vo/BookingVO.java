package org.example.sbdemoc.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;
import java.time.LocalDate;

/**
 * 预订列表/详情返回对象，对应契约 ⑩⑪ 号接口的字段：
 * id、bookingNo、roomNo、startDate、endDate、totalPrice、status。
 */
@Data
public class BookingVO implements Serializable {

    private static final long serialVersionUID = 1L;

    private Long id;
    private String bookingNo;
    private String roomNo;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate startDate;

    @JsonFormat(pattern = "yyyy-MM-dd")
    private LocalDate endDate;

    private BigDecimal totalPrice;
    private String status;
}