package com.example.demo.dto;

/**
 * 新增图书请求 DTO（严格隔离入参，绝不直接用 Entity 接 @RequestBody）。
 * 学到第 9 课引入 spring-boot-starter-validation 后，可在此叠加 @NotBlank / @Size / @Min 等注解。
 */
public record BookCreateDTO(String title, String author, Long priceCent) {
}
