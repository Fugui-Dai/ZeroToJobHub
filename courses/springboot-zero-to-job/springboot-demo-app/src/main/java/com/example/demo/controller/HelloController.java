package com.example.demo.controller;

import com.example.demo.common.Result;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * 第 6 课第一个可访问的接口：GET /hello?name=World
 */
@RestController
public class HelloController {

    private final String greeting;

    public HelloController(@Value("${app.greeting:Hello}") String greeting) {
        this.greeting = greeting;
    }

    @GetMapping("/hello")
    public Result<String> hello(@RequestParam(defaultValue = "世界") String name) {
        return Result.ok(greeting + " 你好，" + name);
    }
}
