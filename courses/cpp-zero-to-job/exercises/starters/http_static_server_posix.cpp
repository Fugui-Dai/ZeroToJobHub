// Minimal HTTP/1.1 demo server starter for Linux & macOS (POSIX Sockets).
// Features:
//   - GET / or GET /health returns JSON status
//   - GET /<file> safely serves files inside ./public (blocks ".." path traversal!)
//   - Graceful shutdown on SIGINT / SIGTERM
//
// Next step for your portfolio project: replace the blocking accept loop with
// epoll (Linux) / kqueue (macOS) + ThreadPool + AsyncLogger + wrk benchmark!

#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#include <cerrno>
#include <csignal>
#include <cstddef>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <string_view>

namespace fs = std::filesystem;

volatile std::sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }

static std::string_view mime_type(const fs::path& p) {
    const auto ext = p.extension().string();
    if (ext == ".html" || ext == ".htm") return "text/html; charset=utf-8";
    if (ext == ".css") return "text/css; charset=utf-8";
    if (ext == ".js") return "application/javascript; charset=utf-8";
    if (ext == ".json") return "application/json; charset=utf-8";
    if (ext == ".txt") return "text/plain; charset=utf-8";
    return "application/octet-stream";
}

static void send_all(int fd, std::string_view data) {
    std::size_t sent = 0;
    while (sent < data.size()) {
        ssize_t n = send(fd, data.data() + sent, data.size() - sent, 0);
        if (n <= 0) break;
        sent += static_cast<std::size_t>(n);
    }
}

static void send_response(int fd, int status, std::string_view reason,
                          std::string_view content_type, std::string_view body) {
    std::ostringstream hdr;
    hdr << "HTTP/1.1 " << status << ' ' << reason << "\r\n"
        << "Content-Type: " << content_type << "\r\n"
        << "Content-Length: " << body.size() << "\r\n"
        << "Connection: close\r\n\r\n";
    send_all(fd, hdr.str());
    send_all(fd, body);
}

static void handle_client(int client_fd, const fs::path& doc_root) {
    char buf[8192];
    ssize_t n = recv(client_fd, buf, sizeof(buf) - 1, 0);
    if (n <= 0) return;
    buf[n] = '\0';

    std::istringstream req{std::string{buf, static_cast<std::size_t>(n)}};
    std::string method, target, version;
    if (!(req >> method >> target >> version)) {
        send_response(client_fd, 400, "Bad Request", "text/plain", "Bad Request\n");
        return;
    }
    if (method != "GET") {
        send_response(client_fd, 405, "Method Not Allowed", "text/plain", "Only GET supported\n");
        return;
    }

    // Strip query string
    if (auto q = target.find('?'); q != std::string::npos) target.resize(q);

    if (target == "/health") {
        send_response(client_fd, 200, "OK", "application/json", "{\"status\":\"ok\"}\n");
        return;
    }
    if (target == "/") {
        const std::string welcome =
            "<h1>C++ HTTP Starter OK</h1><p>Try <a href=\"/health\">/health</a></p>\n";
        send_response(client_fd, 200, "OK", "text/html; charset=utf-8", welcome);
        return;
    }

    // Block path traversal ("..") and absolute paths outside doc_root
    if (target.empty() || target[0] != '/' || target.find("..") != std::string::npos) {
        send_response(client_fd, 400, "Bad Request", "text/plain", "Invalid path\n");
        return;
    }

    const fs::path candidate = doc_root / target.substr(1);
    std::error_code ec;
    if (!fs::exists(candidate, ec) || !fs::is_regular_file(candidate, ec)) {
        send_response(client_fd, 404, "Not Found", "text/plain", "Not Found\n");
        return;
    }

    std::ifstream in(candidate, std::ios::binary);
    if (!in) {
        send_response(client_fd, 500, "Internal Server Error", "text/plain", "Read failed\n");
        return;
    }
    std::ostringstream content;
    content << in.rdbuf();
    send_response(client_fd, 200, "OK", mime_type(candidate), content.str());
}

int main() {
    std::signal(SIGINT, on_signal);
    std::signal(SIGTERM, on_signal);

    const fs::path doc_root = fs::current_path() / "public";
    int listen_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (listen_fd < 0) {
        std::perror("socket");
        return 1;
    }
    int yes = 1;
    setsockopt(listen_fd, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof(yes));

    // Short accept timeout so Ctrl+C exits promptly
    timeval tv{0, 500'000};
    setsockopt(listen_fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));

    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(8080);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);

    if (bind(listen_fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0 ||
        listen(listen_fd, 128) < 0) {
        std::perror("bind/listen");
        close(listen_fd);
        return 1;
    }

    std::cout << "HTTP starter listening on http://127.0.0.1:8080 (doc_root=" << doc_root << ")\n";
    while (!g_stop) {
        int client_fd = accept(listen_fd, nullptr, nullptr);
        if (client_fd < 0) {
            if (errno == EINTR || errno == EAGAIN || errno == EWOULDBLOCK) continue;
            std::perror("accept");
            break;
        }
        handle_client(client_fd, doc_root);
        close(client_fd);
    }

    close(listen_fd);
    std::cout << "HTTP starter exited cleanly.\n";
    return 0;
}
