#ifndef HTTP_H
#define HTTP_H

#include <stddef.h>

#define HTTP_REQ_MAX 4096

typedef enum {
    HTTP_PARSE_INCOMPLETE = 0,
    HTTP_PARSE_OK,
    HTTP_PARSE_BAD_REQ,
    HTTP_PARSE_TOO_LARGE
} HttpParseStatus;

typedef struct {
    char method[16];
    char path[512];
} HttpRequest;

HttpParseStatus http_parse_request(const char *buf, size_t len, HttpRequest *out);
void            http_handle_response(int client_fd, const char *doc_root, const HttpRequest *req);
void            http_send_error(int client_fd, int code, const char *reason);

#endif
