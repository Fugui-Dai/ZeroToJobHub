package com.example.demo.common;

import org.slf4j.MDC;

/**
 * 全站统一接口响应体。
 */
public record Result<T>(int code, String message, T data, String traceId) {

    public static <T> Result<T> ok(T data) {
        return new Result<>(0, "ok", data, MDC.get(TraceIdFilter.TRACE_ID_KEY));
    }

    public static Result<Void> ok() {
        return ok(null);
    }

    public static Result<Void> fail(ErrorCode errorCode, String detail) {
        String msg = (detail != null && !detail.isBlank()) ? detail : errorCode.message();
        return new Result<>(errorCode.code(), msg, null, MDC.get(TraceIdFilter.TRACE_ID_KEY));
    }
}
