#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <sys/event.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

#include <cerrno>
#include <cstddef>
#include <csignal>
#include <cstdio>
#include <cstring>
#include <iostream>

volatile std::sig_atomic_t g_stop = 0;
void on_signal(int) { g_stop = 1; }

static bool set_nonblocking(int fd) {
    int flags = fcntl(fd, F_GETFL, 0);
    return flags >= 0 && fcntl(fd, F_SETFL, flags | O_NONBLOCK) == 0;
}

int main() {
    std::signal(SIGINT, on_signal);
    std::signal(SIGTERM, on_signal);

    int listen_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (listen_fd < 0) {
        std::perror("socket");
        return 1;
    }
    int yes = 1;
    setsockopt(listen_fd, SOL_SOCKET, SO_REUSEADDR, &yes, sizeof(yes));

    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(8080);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);

    if (bind(listen_fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0 ||
        listen(listen_fd, 128) < 0 || !set_nonblocking(listen_fd)) {
        std::perror("bind/listen");
        close(listen_fd);
        return 1;
    }

    int kq = kqueue();
    if (kq < 0) {
        std::perror("kqueue");
        close(listen_fd);
        return 1;
    }

    struct kevent reg{};
    EV_SET(&reg, listen_fd, EVFILT_READ, EV_ADD | EV_ENABLE, 0, 0, nullptr);
    kevent(kq, &reg, 1, nullptr, 0, nullptr);

    std::cout << "macOS kqueue echo server listening on 127.0.0.1:8080 (Ctrl+C to stop)\n";
    struct kevent events[128];
    struct timespec timeout{0, 500'000'000};
    char buf[4096];

    while (!g_stop) {
        int n = kevent(kq, nullptr, 0, events, 128, &timeout);
        if (n < 0) {
            if (errno == EINTR) continue;
            std::perror("kevent");
            break;
        }
        for (int i = 0; i < n; ++i) {
            int fd = static_cast<int>(events[i].ident);
            if (fd == listen_fd) {
                while (true) {
                    int client_fd = accept(listen_fd, nullptr, nullptr);
                    if (client_fd < 0) break;
                    set_nonblocking(client_fd);
                    struct kevent cev{};
                    EV_SET(&cev, client_fd, EVFILT_READ, EV_ADD | EV_ENABLE, 0, 0, nullptr);
                    kevent(kq, &cev, 1, nullptr, 0, nullptr);
                }
            } else if (events[i].filter == EVFILT_READ) {
                ssize_t r = recv(fd, buf, sizeof(buf), 0);
                if (r > 0) {
                    ssize_t sent = 0;
                    while (sent < r) {
                        ssize_t w = send(fd, buf + sent, static_cast<std::size_t>(r - sent), 0);
                        if (w <= 0) break;
                        sent += w;
                    }
                } else if (r == 0 || (r < 0 && errno != EAGAIN && errno != EWOULDBLOCK)) {
                    close(fd); // closing fd automatically removes it from kqueue
                }
            }
        }
    }

    close(kq);
    close(listen_fd);
    std::cout << "Server exited cleanly.\n";
    return 0;
}
