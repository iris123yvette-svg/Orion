package org.example.sbdemoc.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonIgnore;
import lombok.Data;

import java.io.Serializable;

/**
 * 系统用户表 sys_user。
 * <p>role 取值 GUEST / MEMBER / RECEPTIONIST / ADMIN；password 存 BCrypt 密文。</p>
 */
@Data
@TableName("sys_user")
public class SysUser implements Serializable {

    private static final long serialVersionUID = 1L;

    /** 用户ID，主键自增 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 登录账号 */
    private String username;

    /** 密码，BCrypt 密文；@JsonIgnore 保证任何接口都不会返回密码字段 */
    @JsonIgnore
    private String password;

    /** 角色：GUEST / MEMBER / RECEPTIONIST / ADMIN */
    private String role;

    /** 真实姓名 */
    private String realName;

    /** 手机号 */
    private String phone;

    /** 账号状态：1 启用 / 0 禁用 */
    private Integer status;
}