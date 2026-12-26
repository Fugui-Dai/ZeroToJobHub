# 项目 1：高并发迷你 HTTP 静态文件服务器（Linux / WSL2）

对应教程 **第 80 课（方向 B / C）**。采用 Reactor 思路：`epoll (EPOLLET | EPOLLONESHOT)` + 非阻塞 Socket + 固定线程池 + **有限状态机 HTTP 解析** + 路径穿越防护 + 线程安全日志 + `SIGINT`/`SIGTERM` 优雅退出。

## 编译与运行（请在 Linux 或 Windows WSL2 中执行）
```bash
cd projects/http_server
make
./mini_http --port 8080 --root www --workers 4
```
浏览器打开 `http://127.0.0.1:8080/` 即可看到测试页。

## 开启 ASan / UBSan 内存体检
```bash
make asan
./mini_http --port 8080 --root www
```

## 压测命令（先安装 wrk）
```bash
wrk -t4 -c200 -d15s http://127.0.0.1:8080/
```

## 你可以继续升级的 4 个简历亮点
1. **HTTP Keep-Alive 长连接** + 小根堆/时间轮踢掉超时空闲连接。
2. **`sendfile()` 零拷贝**替代 `read()+send()` 发送大文件。
3. **异步双缓冲日志**（主线程和工作线程只往队列推，独立日志线程批量落盘）。
4. **单元测试**（把 `http_parse_request` 和 `is_safe_path` 单独写边界测试，涵盖 `../../etc/passwd`、拆包、畸形请求）。

> 注：macOS 是 BSD 内核无 `epoll`，请通过 Docker Desktop 或 Ubuntu 虚拟机运行本项目。
