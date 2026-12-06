package org.example.sbdemoc;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.example.sbdemoc.entity.Booking;
import org.example.sbdemoc.entity.PaymentRecord;
import org.example.sbdemoc.entity.Room;
import org.example.sbdemoc.entity.RoomType;
import org.example.sbdemoc.entity.SysUser;
import org.example.sbdemoc.mapper.BookingMapper;
import org.example.sbdemoc.mapper.PaymentRecordMapper;
import org.example.sbdemoc.mapper.RoomMapper;
import org.example.sbdemoc.mapper.RoomTypeMapper;
import org.example.sbdemoc.mapper.SysUserMapper;
import org.example.sbdemoc.vo.BookingStatusStatVO;
import org.example.sbdemoc.vo.BookingVO;
import org.example.sbdemoc.vo.RoomVO;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.stream.Collectors;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 数据访问层自测：覆盖多条件分页、翻页条件保留、越界页码、日期冲突、状态统计等场景。
 * <p>运行前需先执行 schema.sql 与 data.sql，数据库连 hotel_db（dev Profile）。</p>
 */
@SpringBootTest
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class DataAccessTests {

    @Autowired
    private RoomTypeMapper roomTypeMapper;
    @Autowired
    private RoomMapper roomMapper;
    @Autowired
    private BookingMapper bookingMapper;
    @Autowired
    private SysUserMapper sysUserMapper;
    @Autowired
    private PaymentRecordMapper paymentRecordMapper;

    @Test
    @Order(1)
    void roomTypeList() {
        List<RoomType> list = roomTypeMapper.selectAllOrderByPrice();
        System.out.println("[房型列表] 共 " + list.size() + " 条，首条：" + list.get(0).getName()
                + " ￥" + list.get(0).getPrice());
        assertEquals(5, list.size());
        assertTrue(list.get(0).getPrice().compareTo(list.get(list.size() - 1).getPrice()) < 0,
                "房型应按价格升序");
    }

    @Test
    @Order(2)
    void multiConditionPaging() {
        // 条件组合：房型=2（高级大床房）、价格 300~400、状态=AVAILABLE
        Page<RoomVO> page = new Page<>(1, 3);
        IPage<RoomVO> result = roomMapper.selectRoomPage(page, 2L,
                new BigDecimal("300"), new BigDecimal("400"), "AVAILABLE");

        System.out.println("[多条件分页] total=" + result.getTotal() + " pages=" + result.getPages()
                + " current=" + result.getCurrent() + " size=" + result.getSize());
        result.getRecords().forEach(r -> System.out.println("    " + r.getRoomNo() + " "
                + r.getTypeName() + " ￥" + r.getPrice() + " " + r.getStatus()));

        assertTrue(result.getTotal() > 0, "组合条件应有结果");
        assertTrue(result.getRecords().size() <= 3, "单页条数不超过 pageSize");
        result.getRecords().forEach(r -> {
            assertEquals("高级大床房", r.getTypeName());
            assertTrue(r.getPrice().compareTo(new BigDecimal("300")) >= 0
                    && r.getPrice().compareTo(new BigDecimal("400")) <= 0);
            assertEquals("AVAILABLE", r.getStatus());
        });
    }

    @Test
    @Order(3)
    void pagingKeepsConditions() {
        // 同一组条件连续翻两页，验证第二页仍带条件、且与第一页不重复
        IPage<RoomVO> p1 = roomMapper.selectRoomPage(new Page<>(1, 3), 1L, null, null, null);
        IPage<RoomVO> p2 = roomMapper.selectRoomPage(new Page<>(2, 3), 1L, null, null, null);

        List<String> no1 = p1.getRecords().stream().map(RoomVO::getRoomNo).collect(Collectors.toList());
        List<String> no2 = p2.getRecords().stream().map(RoomVO::getRoomNo).collect(Collectors.toList());
        System.out.println("[翻页] 第1页 " + no1 + " / 第2页 " + no2 + " / total=" + p1.getTotal());

        assertFalse(no1.isEmpty());
        assertEquals(p1.getTotal(), p2.getTotal(), "翻页后 total 不应变化");
        assertTrue(no1.stream().noneMatch(no2::contains), "两页数据不应重复");
        p2.getRecords().forEach(r -> assertEquals("标准双人间", r.getTypeName(), "第二页条件丢失"));
    }

    @Test
    @Order(4)
    void outOfRangePage() {
        // 越界页码：overFlow=false，返回空列表而不是回到首页
        IPage<RoomVO> p = roomMapper.selectRoomPage(new Page<>(999, 5), null, null, null, null);
        System.out.println("[越界页码] total=" + p.getTotal() + " records=" + p.getRecords().size());
        assertTrue(p.getRecords().isEmpty(), "越界页码应返回空列表");
        assertTrue(p.getTotal() > 0, "总数仍应正确");
    }

    @Test
    @Order(5)
    void dateConflict() {
        // 找一条已支付（PAID）的订单，用它的房间和日期区间做冲突检测
        Booking paid = bookingMapper.selectList(null).stream()
                .filter(b -> "PAID".equals(b.getStatus()))
                .findFirst().orElse(null);
        assertNotNull(paid, "模拟数据中应存在 PAID 订单");

        int conflict = bookingMapper.countDateConflict(paid.getRoomId(), paid.getStartDate(), paid.getEndDate());
        int adjacent = bookingMapper.countDateConflict(paid.getRoomId(), paid.getEndDate(),
                paid.getEndDate().plusDays(2));
        System.out.println("[日期冲突] 房间 " + paid.getRoomId() + " " + paid.getStartDate() + "~" + paid.getEndDate()
                + " 冲突数=" + conflict + "；紧邻区间冲突数=" + adjacent);

        assertTrue(conflict > 0, "同房间同区间应判定冲突");
        assertEquals(0, adjacent, "离店日当天起的新预订不应冲突（区间左闭右开）");
    }

    @Test
    @Order(6)
    void bookingPagingAndDetail() {
        // 会员 4（member01）只看自己的订单
        IPage<BookingVO> mine = bookingMapper.selectBookingPage(new Page<>(1, 5), 4L, null);
        System.out.println("[我的预订] total=" + mine.getTotal());
        mine.getRecords().forEach(b -> System.out.println("    " + b.getBookingNo() + " "
                + b.getRoomNo() + " " + b.getStartDate() + "~" + b.getEndDate()
                + " ￥" + b.getTotalPrice() + " " + b.getStatus()));

        assertTrue(mine.getTotal() > 0);
        assertTrue(mine.getRecords().size() <= 5);

        // 前台视角：不传 userId，按状态过滤
        IPage<BookingVO> paid = bookingMapper.selectBookingPage(new Page<>(1, 5), null, "PAID");
        System.out.println("[按状态筛选 PAID] total=" + paid.getTotal());
        paid.getRecords().forEach(b -> assertEquals("PAID", b.getStatus()));

        BookingVO detail = bookingMapper.selectBookingDetail(mine.getRecords().get(0).getId());
        assertNotNull(detail);
        assertNotNull(detail.getRoomNo(), "详情应联查出房间号");
    }

    @Test
    @Order(7)
    void statusStatistics() {
        List<BookingStatusStatVO> stats = bookingMapper.countGroupByStatus();
        System.out.println("[按状态统计]");
        stats.forEach(s -> System.out.println("    " + s.getStatus() + " 单量=" + s.getOrderCount()
                + " 金额=" + s.getAmount()));
        assertFalse(stats.isEmpty());
        long sum = stats.stream().mapToLong(BookingStatusStatVO::getOrderCount).sum();
        assertEquals(bookingMapper.selectCount(null), sum, "分组单量之和应等于总单量");
    }

    @Test
    @Order(8)
    void loginQueryAndPayment() {
        SysUser user = sysUserMapper.selectByUsername("member01");
        System.out.println("[登录查询] " + user.getUsername() + " / " + user.getRole()
                + " / 密码密文长度=" + user.getPassword().length());
        assertNotNull(user);
        assertTrue(user.getPassword().startsWith("$2a$"), "密码必须是 BCrypt 密文");

        PaymentRecord pay = paymentRecordMapper.selectLatestByBookingId(bookingMapper.selectList(null).get(0).getId());
        if (pay != null) {
            System.out.println("[支付记录] " + pay.getTradeNo() + " ￥" + pay.getAmount() + " " + pay.getStatus());
        }
    }

    @Test
    @Order(9)
    void roomCrudByBaseMapper() {
        // 验证 MyBatis-Plus BaseMapper 单表 CRUD 与下划线驼峰映射
        Room room = new Room();
        room.setRoomNo("999");
        room.setTypeId(1L);
        room.setFloor(9);
        room.setStatus("AVAILABLE");
        roomMapper.insert(room);
        assertNotNull(room.getId(), "插入后应回填自增主键");

        Room loaded = roomMapper.selectById(room.getId());
        System.out.println("[CRUD] 新增房间 " + loaded.getRoomNo() + " id=" + loaded.getId());

        loaded.setStatus("MAINTENANCE");
        roomMapper.updateById(loaded);
        assertEquals("MAINTENANCE", roomMapper.selectById(room.getId()).getStatus());

        roomMapper.deleteById(room.getId());
        assertEquals(null, roomMapper.selectById(room.getId()));
    }

    @Test
    @Order(10)
    void validBookingCountForRoomDelete() {
        Room room = roomMapper.selectByRoomNo("201");
        assertNotNull(room);
        int valid = bookingMapper.countValidByRoomId(room.getId());
        System.out.println("[删除房间前置校验] 201 有效预订数=" + valid);

        int typeCount = roomMapper.countByTypeId(2L);
        System.out.println("[房型关联校验] 房型 2 下房间数=" + typeCount);
        assertTrue(typeCount > 0);

        LocalDate today = LocalDate.now();
        System.out.println("[基准日期] " + today);
    }
}