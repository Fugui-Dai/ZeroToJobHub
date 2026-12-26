package com.example.demo.entity;

import java.time.LocalDateTime;

/**
 * 对应数据库表的领域实体（当前用内存模拟，第 14 课可直接映射到 MySQL t_book 表）。
 * 注意：金额统一用整数“分”（Long priceCent）或 BigDecimal，绝不用 float/double！
 */
public record BookEntity(
        Long id,
        String title,
        String author,
        Long priceCent,
        String internalNote, // 演示内部字段：不会暴露给前端 VO
        LocalDateTime createTime
) {
}
