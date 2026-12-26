package com.example.demo;

import com.example.demo.common.BizException;
import com.example.demo.dto.BookCreateDTO;
import com.example.demo.service.BookService;
import com.example.demo.vo.BookVO;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * 纯单元测试示例：无需启动 Spring 容器，毫秒级跑完！
 */
class BookServiceTest {

    private final BookService bookService = new BookService();

    @Test
    void shouldCreateListAndDeleteBook() {
        BookVO created = bookService.create(new BookCreateDTO("深入理解 JVM", "周志明", 9900L));
        assertThat(created.priceYuan()).isEqualTo("99.00");
        assertThat(bookService.list("JVM")).hasSize(1);

        Long id = Long.parseLong(created.id());
        assertThat(bookService.getById(id).title()).isEqualTo("深入理解 JVM");

        bookService.delete(id);
        assertThatThrownBy(() -> bookService.getById(id))
                .isInstanceOf(BizException.class)
                .hasMessageContaining("不存在");
    }

    @Test
    void shouldRejectInvalidInput() {
        assertThatThrownBy(() -> bookService.create(new BookCreateDTO("  ", "作者", 100L)))
                .isInstanceOf(BizException.class)
                .hasMessageContaining("书名不能为空");

        assertThatThrownBy(() -> bookService.create(new BookCreateDTO("测试书", "作者", 0L)))
                .isInstanceOf(BizException.class)
                .hasMessageContaining("大于 0");
    }
}
