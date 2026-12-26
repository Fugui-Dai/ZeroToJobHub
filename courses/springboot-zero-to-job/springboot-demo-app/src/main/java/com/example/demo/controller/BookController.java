package com.example.demo.controller;

import com.example.demo.common.Result;
import com.example.demo.dto.BookCreateDTO;
import com.example.demo.service.BookService;
import com.example.demo.vo.BookVO;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 标准 RESTful 控制器示例（生产规范：构造器注入、薄 Controller、统一 Result 返回）。
 */
@RestController
@RequestMapping("/api/v1/books")
public class BookController {

    private final BookService bookService;

    public BookController(BookService bookService) {
        this.bookService = bookService;
    }

    @GetMapping
    public Result<List<BookVO>> list(@RequestParam(required = false) String keyword) {
        return Result.ok(bookService.list(keyword));
    }

    @GetMapping("/{id}")
    public Result<BookVO> getById(@PathVariable Long id) {
        return Result.ok(bookService.getById(id));
    }

    @PostMapping
    public Result<BookVO> create(@RequestBody BookCreateDTO dto) {
        return Result.ok(bookService.create(dto));
    }

    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        bookService.delete(id);
        return Result.ok();
    }
}
