package org.example.sbdemoc.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.io.Serializable;
import java.math.BigDecimal;

/**
 * 房型表 room_type，与房间表 room 为一对多关系。
 */
@Data
@TableName("room_type")
public class RoomType implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 房型ID，主键自增 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 房型名称 */
    private String name;

    /** 门市价（元/晚） */
    private BigDecimal price;

    /** 床型：大床 / 双床 / 三床 / 单床 */
    private String bedType;

    /** 房型图片地址 */
    private String image;

    /** 房型描述 */
    private String description;
}