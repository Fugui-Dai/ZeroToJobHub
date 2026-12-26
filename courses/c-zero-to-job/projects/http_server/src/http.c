#define _XOPEN_SOURCE 700

#include "http.h"
#include "logger.h"

#include <ctype.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>

static int send_all(int fd, const void *buf, size_t len) {
    const char *p = (const char *)buf;
    size_t sent = 0;
    while (sent < len) {
        ssize_t n = send(fd, p + sent, len - sent, MSG_NOSIGNAL);
        if (n > 0) {
            sent += (size_t)n;
        } else if (n < 0 && errno == EINTR) {
            continue;
        } else if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            struct pollfd pfd = { .fd = fd, .events = POLLOUT, .revents = 0 };
            int rc = poll(&pfd, 1, 5000);
            if (rc <= 0) {
                return -1;
            }
        } else {
            return -1;
        }
    }
    return 0;
}

static const char *mime_type(const char *path) {
    const char *dot = strrchr(path, '.');
    if (dot == NULL) {
        return "application/octet-stream";
    }
    if (strcmp(dot, ".html") == 0 || strcmp(dot, ".htm") == 0) return "text/html; charset=utf-8";
    if (strcmp(dot, ".css") == 0)  return "text/css; charset=utf-8";
    if (strcmp(dot, ".js") == 0)   return "application/javascript; charset=utf-8";
    if (strcmp(dot, ".json") == 0) return "application/json; charset=utf-8";
    if (strcmp(dot, ".txt") == 0)  return "text/plain; charset=utf-8";
    if (strcmp(dot, ".png") == 0)  return "image/png";
    if (strcmp(dot, ".jpg") == 0 || strcmp(dot, ".jpeg") == 0) return "image/jpeg";
    if (strcmp(dot, ".svg") == 0)  return "image/svg+xml";
    return "application/octet-stream";
}

/* 严格检查 URL 路径，防止 ../ 目录穿越攻击 */
static int is_safe_path(const char *p) {
    if (p == NULL || p[0] != '/') {
        return 0;
    }
    for (size_t i = 0; p[i] != '\0'; i++) {
        unsigned char ch = (unsigned char)p[i];
        if (ch < 0x20U || ch == '\\' || ch == 0x7FU) {
            return 0;
        }
        /* 拦截任何 ".." 路径段 */
        if (p[i] == '.' && p[i + 1] == '.') {
            int prev_ok = (i == 0 || p[i - 1] == '/');
            int next_ok = (p[i + 2] == '\0' || p[i + 2] == '/');
            if (prev_ok && next_ok) {
                return 0;
            }
        }
    }
    return 1;
}

static ssize_t find_header_end(const char *buf, size_t len) {
    if (len < 4) {
        return -1;
    }
    for (size_t i = 0; i + 3 < len; i++) {
        if (buf[i] == '\r' && buf[i + 1] == '\n' &&
            buf[i + 2] == '\r' && buf[i + 3] == '\n') {
            return (ssize_t)(i + 4);
        }
    }
    return -1;
}

/* 有限状态机解析请求行: METHOD SP PATH SP HTTP/1.x CRLF */
typedef enum {
    FSM_METHOD = 0,
    FSM_PATH,
    FSM_VERSION
} ReqState;

HttpParseStatus http_parse_request(const char *buf, size_t len, HttpRequest *out) {
    if (buf == NULL || out == NULL) {
        return HTTP_PARSE_BAD_REQ;
    }
    if (find_header_end(buf, len) < 0) {
        return (len >= HTTP_REQ_MAX) ? HTTP_PARSE_TOO_LARGE : HTTP_PARSE_INCOMPLETE;
    }

    memset(out, 0, sizeof(*out));
    ReqState state = FSM_METHOD;
    size_t m_idx = 0;
    size_t p_idx = 0;
    size_t v_idx = 0;
    char version[16] = {0};
    int skip_query = 0;

    for (size_t i = 0; i < len; i++) {
        char c = buf[i];
        if (state == FSM_METHOD) {
            if (c == ' ') {
                if (m_idx == 0) return HTTP_PARSE_BAD_REQ;
                out->method[m_idx] = '\0';
                state = FSM_PATH;
            } else if (isupper((unsigned char)c) && m_idx + 1 < sizeof(out->method)) {
                out->method[m_idx++] = c;
            } else {
                return HTTP_PARSE_BAD_REQ;
            }
        } else if (state == FSM_PATH) {
            if (c == ' ') {
                if (p_idx == 0) return HTTP_PARSE_BAD_REQ;
                out->path[p_idx] = '\0';
                state = FSM_VERSION;
            } else if (c == '?') {
                skip_query = 1;
            } else if (!skip_query) {
                if (p_idx + 1 >= sizeof(out->path)) return HTTP_PARSE_TOO_LARGE;
                out->path[p_idx++] = c;
            }
        } else { /* FSM_VERSION */
            if (c == '\r') {
                if (i + 1 >= len || buf[i + 1] != '\n') return HTTP_PARSE_BAD_REQ;
                version[v_idx] = '\0';
                if (strcmp(version, "HTTP/1.1") != 0 && strcmp(version, "HTTP/1.0") != 0) {
                    return HTTP_PARSE_BAD_REQ;
                }
                return HTTP_PARSE_OK;
            } else if (v_idx + 1 < sizeof(version)) {
                version[v_idx++] = c;
            } else {
                return HTTP_PARSE_BAD_REQ;
            }
        }
    }
    return HTTP_PARSE_BAD_REQ;
}

void http_send_error(int client_fd, int code, const char *reason) {
    char body[256];
    int blen = snprintf(
        body, sizeof(body),
        "<!DOCTYPE html><html><meta charset=\"utf-8\"><body><h1>%d %s</h1></body></html>\n",
        code, reason
    );
    if (blen < 0 || (size_t)blen >= sizeof(body)) {
        blen = 0;
    }
    char hdr[256];
    int hlen = snprintf(
        hdr, sizeof(hdr),
        "HTTP/1.1 %d %s\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        "Content-Length: %d\r\n"
        "Connection: close\r\n\r\n",
        code, reason, blen
    );
    if (hlen > 0 && (size_t)hlen < sizeof(hdr)) {
        if (send_all(client_fd, hdr, (size_t)hlen) == 0 && blen > 0) {
            (void)send_all(client_fd, body, (size_t)blen);
        }
    }
}

void http_handle_response(int client_fd, const char *doc_root, const HttpRequest *req) {
    int is_head = (strcmp(req->method, "HEAD") == 0);
    if (strcmp(req->method, "GET") != 0 && !is_head) {
        http_send_error(client_fd, 405, "Method Not Allowed");
        return;
    }
    if (!is_safe_path(req->path)) {
        log_msg(LOG_WARN, "拦截危险路径请求: %s", req->path);
        http_send_error(client_fd, 403, "Forbidden");
        return;
    }

    const char *rel = (strcmp(req->path, "/") == 0) ? "/index.html" : req->path;
    char full_path[1024];
    int n = snprintf(full_path, sizeof(full_path), "%s%s", doc_root, rel);
    if (n < 0 || (size_t)n >= sizeof(full_path)) {
        http_send_error(client_fd, 414, "URI Too Long");
        return;
    }

    struct stat st;
    if (stat(full_path, &st) != 0 || !S_ISREG(st.st_mode)) {
        http_send_error(client_fd, 404, "Not Found");
        return;
    }

    int file_fd = open(full_path, O_RDONLY);
    if (file_fd < 0) {
        http_send_error(client_fd, 403, "Forbidden");
        return;
    }

    char hdr[512];
    int hlen = snprintf(
        hdr, sizeof(hdr),
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: %s\r\n"
        "Content-Length: %lld\r\n"
        "Connection: close\r\n\r\n",
        mime_type(full_path), (long long)st.st_size
    );
    if (hlen < 0 || (size_t)hlen >= sizeof(hdr)) {
        close(file_fd);
        http_send_error(client_fd, 500, "Internal Server Error");
        return;
    }

    if (send_all(client_fd, hdr, (size_t)hlen) == 0 && !is_head) {
        char buf[8192];
        ssize_t r;
        while ((r = read(file_fd, buf, sizeof(buf))) > 0) {
            if (send_all(client_fd, buf, (size_t)r) != 0) {
                break;
            }
        }
    }
    close(file_fd);
    log_msg(LOG_INFO, "%s %s -> 200 (%lld bytes)", req->method, rel, (long long)st.st_size);
}
