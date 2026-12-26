#ifndef LOGGER_H
#define LOGGER_H

typedef enum {
    LOG_INFO = 0,
    LOG_WARN,
    LOG_ERROR
} LogLevel;

void log_msg(LogLevel level, const char *fmt, ...);

#endif
