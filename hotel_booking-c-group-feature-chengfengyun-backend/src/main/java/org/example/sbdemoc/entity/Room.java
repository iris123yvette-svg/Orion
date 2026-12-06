package org.example.sbdemoc.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;

/**
 * 房间表 room。
 * <p>status 取值 AVAILABLE（可用）/ BOOKED（已预订）/ MAINTENANCE（维修）。</p>
 */
@Data
@TableName("room")
public class Room implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 房间ID，主键自增 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 房间号，如 301 */
    private String roomNo;

    /** 房型ID -> room_type.id */
    private Long typeId;

    /** 所在楼层 */
    private Integer floor;

    /** 房间状态：AVAILABLE / BOOKED / MAINTENANCE */
    private String status;
}