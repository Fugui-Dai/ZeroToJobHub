package com.example.demo.vo;

import com.example.demo.entity.BookEntity;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;

/**
 * 返回给前端展示的视图对象 VO（隐藏内部字段 internalNote，并把“分”格式化为元字符串）。
 */
public record BookVO(
        String id,
        String title,
        String author,
        String priceYuan,
        LocalDateTime createTime
) {
    public static BookVO from(BookEntity entity) {
        String yuan = BigDecimal.valueOf(entity.priceCent())
                .divide(BigDecimal.valueOf(100), 2, RoundingMode.HALF_UP)
                .toPlainString();
        return new BookVO(
                String.valueOf(entity.id()), // 字符串化 ID，防止前端 JS 大整数精度丢失
                entity.title(),
                entity.author(),
                yuan,
                entity.createTime()
        );
    }
}
