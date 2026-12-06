package org.example.sbdemoc.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.example.sbdemoc.entity.RoomType;

import java.util.List;

/**
 * 房型 Mapper。
 */
public interface RoomTypeMapper extends BaseMapper<RoomType> {

    /**
     * 查询全部房型，按价格升序（对应契约 ③ 号房型列表接口）。
     *
     * @return 房型列表
     */
    List<RoomType> selectAllOrderByPrice();
}