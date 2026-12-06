package org.example.sbdemoc.vo;

import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 房间分页/详情返回对象，对应契约 ④⑤ 号接口的字段：
 * id、roomNo、typeName、price、floor、status。
 * <p>房间表本身不含房型名与价格，需联查 room_type。</p>
 */
@Data
public class RoomVO implements Serializable {

    private static final long serialVersionUID = 1L;

    private Long id;
    private String roomNo;
    private String typeName;
    private BigDecimal price;
    private Integer floor;
    private String status;
}