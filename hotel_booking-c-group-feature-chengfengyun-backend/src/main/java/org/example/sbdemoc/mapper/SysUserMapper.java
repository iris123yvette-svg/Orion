package org.example.sbdemoc.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import org.apache.ibatis.annotations.Param;
import org.example.sbdemoc.entity.SysUser;

/**
 * 系统用户 Mapper。
 * <p>单表增删改查由 MyBatis-Plus BaseMapper 提供，登录查询走 XML。</p>
 */
public interface SysUserMapper extends BaseMapper<SysUser> {

    /**
     * 按登录账号查询用户（登录接口使用）。
     *
     * @param username 登录账号
     * @return 用户对象，不存在返回 null
     */
    SysUser selectByUsername(@Param("username") String username);
}