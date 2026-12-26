#include <arpa/inet.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <sys/epoll.h>
#include <sys/socket.h>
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

    int ep = epoll_create1(0);
    if (ep < 0) {
        std::perror("epoll_create1");
        close(listen_fd);
        return 1;
    }

    epoll_event ev{};
    ev.events = EPOLLIN;
    ev.data.fd = listen_fd;
    epoll_ctl(ep, EPOLL_CTL_ADD, listen_fd, &ev);

    std::cout << "Linux epoll echo server listening on 127.0.0.1:8080 (Ctrl+C to stop)\n";
    epoll_event events[128];
    char buf[4096];

    while (!g_stop) {
        int n = epoll_wait(ep, events, 128, 500);
        if (n < 0) {
            if (errno == EINTR) continue;
            std::perror("epoll_wait");
            break;
        }
        for (int i = 0; i < n; ++i) {
            int fd = events[i].data.fd;
            if (fd == listen_fd) {
                while (true) {
                    int client_fd = accept(listen_fd, nullptr, nullptr);
                    if (client_fd < 0) break;
                    set_nonblocking(client_fd);
                    epoll_event cev{};
                    cev.events = EPOLLIN;
                    cev.data.fd = client_fd;
                    epoll_ctl(ep, EPOLL_CTL_ADD, client_fd, &cev);
                }
            } else {
                ssize_t r = recv(fd, buf, sizeof(buf), 0);
                if (r > 0) {
                    ssize_t sent = 0;
                    while (sent < r) {
                        ssize_t w = send(fd, buf + sent, static_cast<std::size_t>(r - sent), 0);
                        if (w <= 0) break;
                        sent += w;
                    }
                } else if (r == 0 || (r < 0 && errno != EAGAIN && errno != EWOULDBLOCK)) {
                    epoll_ctl(ep, EPOLL_CTL_DEL, fd, nullptr);
                    close(fd);
                }
            }
        }
    }

    close(ep);
    close(listen_fd);
    std::cout << "Server exited cleanly.\n";
    return 0;
}
