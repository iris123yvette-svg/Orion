package org.example.sbdemoc;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@MapperScan("org.example.sbdemoc.mapper") //扫描全部mapper接口
public class SbdemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(SbdemoApplication.class, args);
    }
}
