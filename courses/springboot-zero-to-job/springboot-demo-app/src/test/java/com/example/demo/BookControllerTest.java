package com.example.demo;

import com.example.demo.common.BizException;
import com.example.demo.common.ErrorCode;
import com.example.demo.controller.BookController;
import com.example.demo.service.BookService;
import com.example.demo.vo.BookVO;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

import java.time.LocalDateTime;

import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Spring Boot 4 WebMVC 切片测试示例：使用 @WebMvcTest + @MockitoBean（替代 Boot 2/3 的 @MockBean）。
 */
@WebMvcTest(BookController.class)
class BookControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private BookService bookService;

    @Test
    void shouldReturnBookWithTraceIdHeader() throws Exception {
        BookVO vo = new BookVO("1001", "Spring Boot 实战", "示例作者", "59.00", LocalDateTime.of(2026, 12, 26, 10, 0));
        when(bookService.getById(1001L)).thenReturn(vo);

        mockMvc.perform(get("/api/v1/books/1001").accept(MediaType.APPLICATION_JSON))
                .andExpect(status().isOk())
                .andExpect(header().exists("X-Trace-Id"))
                .andExpect(jsonPath("$.code").value(0))
                .andExpect(jsonPath("$.data.title").value("Spring Boot 实战"))
                .andExpect(jsonPath("$.data.priceYuan").value("59.00"))
                .andExpect(jsonPath("$.traceId").isNotEmpty());
    }

    @Test
    void shouldReturnUnifiedJsonWhenBookNotFound() throws Exception {
        when(bookService.getById(9999L))
                .thenThrow(new BizException(ErrorCode.NOT_FOUND, "图书不存在, id=9999"));

        mockMvc.perform(get("/api/v1/books/9999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code").value(40400))
                .andExpect(jsonPath("$.message").value("图书不存在, id=9999"));
    }
}
