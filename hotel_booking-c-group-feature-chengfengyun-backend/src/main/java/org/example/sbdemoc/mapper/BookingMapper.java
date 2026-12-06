package org.example.sbdemoc.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.apache.ibatis.annotations.Param;
import org.example.sbdemoc.entity.Booking;
import org.example.sbdemoc.vo.BookingStatusStatVO;
import org.example.sbdemoc.vo.BookingVO;

import java.time.LocalDate;
import java.util.List;

/**
 * 预订单 Mapper。
 * <p>核心是日期冲突查询（契约 6.1 区间重叠判断）与 ⑩ 号预订列表分页。</p>
 */
public interface BookingMapper extends BaseMapper<Booking> {

    /**
     * 日期冲突查询：某房间在 [startDate, endDate) 区间内是否已有有效预订。
     * <p>有效状态为 PENDING / PAID / CHECKED_IN，CANCELLED、EXPIRED、COMPLETED 不参与判断。
     * 判定条件为区间重叠：start_date &lt; 新离店日 AND end_date &gt; 新入住日。</p>
     *
     * @param roomId    房间ID
     * @param startDate 新入住日期
     * @param endDate   新离店日期
     * @return 冲突订单数，大于 0 即冲突
     */
    int countDateConflict(@Param("roomId") Long roomId,
                          @Param("startDate") LocalDate startDate,
                          @Param("endDate") LocalDate endDate);

    /**
     * 统计某房间的有效预订数，删除房间前做前置校验（有则返回 409）。
     *
     * @param roomId 房间ID
     * @return 有效订单数
     */
    int countValidByRoomId(@Param("roomId") Long roomId);

    /**
     * 预订分页列表。会员传 userId 只看自己，前台与管理员传 null 看全部。
     *
     * @param page   分页对象
     * @param userId 用户ID，可为空
     * @param status 订单状态，可为空
     * @return 分页结果，records 为 BookingVO
     */
    IPage<BookingVO> selectBookingPage(Page<BookingVO> page,
                                       @Param("userId") Long userId,
                                       @Param("status") String status);

    /**
     * 预订详情（对应契约 ⑪ 号接口）。
     *
     * @param id 订单ID
     * @return 订单视图对象，不存在返回 null
     */
    BookingVO selectBookingDetail(@Param("id") Long id);

    /**
     * 按订单状态分组统计订单数与金额，供 ⑱ 每日统计接口取数。
     *
     * @return 按状态分组的统计列表
     */
    List<BookingStatusStatVO> countGroupByStatus();
}