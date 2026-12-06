package org.example.sbdemoc.mapper;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Param;
import org.example.sbdemoc.entity.Room;
import org.example.sbdemoc.vo.RoomVO;

import java.math.BigDecimal;

/**
 * 房间 Mapper。
 * <p>核心是 ④ 号接口的多条件分页：房型、价格区间、状态任意组合，翻页条件由 Page + 参数对象携带。</p>
 */
public interface RoomMapper extends BaseMapper<Room> {

    /**
     * 房间多条件分页查询，联查房型带出 typeName 与 price。
     *
     * @param page      分页对象，pageNum / pageSize 由 Controller 传入
     * @param roomType  房型ID，可为空
     * @param minPrice  最低价，可为空
     * @param maxPrice  最高价，可为空
     * @param status    房间状态，可为空
     * @return 分页结果，records 为 RoomVO
     */
    IPage<RoomVO> selectRoomPage(Page<RoomVO> page,
                                 @Param("roomType") Long roomType,
                                 @Param("minPrice") BigDecimal minPrice,
                                 @Param("maxPrice") BigDecimal maxPrice,
                                 @Param("status") String status);

    /**
     * 房间详情（对应契约 ⑤ 号接口）。
     *
     * @param id 房间ID
     * @return 房间视图对象，不存在返回 null
     */
    RoomVO selectRoomDetail(@Param("id") Long id);

    /**
     * 按房间号查询，新增房间时做唯一性校验。
     *
     * @param roomNo 房间号
     * @return 房间对象，不存在返回 null
     */
    Room selectByRoomNo(@Param("roomNo") String roomNo);

    /**
     * 统计某房型下的房间数，删除房型前做关联校验。
     *
     * @param typeId 房型ID
     * @return 房间数量
     */
    int countByTypeId(@Param("typeId") Long typeId);
}