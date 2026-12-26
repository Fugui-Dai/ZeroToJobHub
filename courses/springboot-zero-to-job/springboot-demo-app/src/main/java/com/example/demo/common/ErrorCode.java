package com.example.demo.common;

/**
 * 统一错误码定义（业务码与 HTTP 状态码解耦，便于前后端约定）。
 */
public enum ErrorCode {
    BAD_REQUEST(40000, "请求参数不合法"),
    NOT_FOUND(40400, "请求的资源不存在"),
    INTERNAL_ERROR(50000, "服务开小差了，请稍后再试");

    private final int code;
    private final String message;

    ErrorCode(int code, String message) {
        this.code = code;
        this.message = message;
    }

    public int code() {
        return code;
    }

    public String message() {
        return message;
    }
}
