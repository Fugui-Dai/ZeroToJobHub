# esp32-springboot-mysql-starter

配套站内《ESP32 零基础到精通：Arduino 与 MicroPython 双栈创客实战（第 33 课）》与《物联网 IoT 全链路》的可运行参考工程骨架。

演示核心链路：**`ESP32 ──HTTP POST JSON + X-Device-Token──► Spring Boot 3.x（校验/鉴权/参数化 SQL）──► MySQL 8.x`**

## 目录结构

```text
esp32-springboot-mysql-starter/
├── .env.example                                   # 后端环境变量模板（勿提交 .env）
├── .gitignore
├── sql/schema.sql                                 # MySQL 8.4 LTS 建库建表与联合索引
├── backend/
│   ├── pom.xml                                    # JDK 21 + Spring Boot 3.5.16
│   └── src/main/
│       ├── resources/application.yml              # 只读取环境变量
│       └── java/com/example/iot/
│           ├── IotApplication.java
│           ├── TelemetryRequest.java              # Bean Validation 入参校验
│           ├── TelemetryRepository.java           # JdbcTemplate 100% 参数化 + 常量时间比对
│           └── TelemetryController.java           # POST /api/v1/telemetry · GET /latest · /healthz
└── esp32/
    ├── secrets.h.example                          # 局域网 IP + Wi-Fi + Token（勿提交 secrets.h）
    └── esp32_telemetry_client.ino                 # Arduino-ESP32 3.x 上报客户端（带 sampleId 幂等）
```

## 快速跑通（5 步）

1. **初始化 MySQL 8.x**：执行 `sql/schema.sql`，按文件末尾注释替换随机 Token 与强密码，创建最小权限账号 `iot_app`。
2. **配置环境变量**：复制 `.env.example` 为本机 `.env`（不要提交到 Git），在终端导出 `DB_URL`、`DB_USER`、`DB_PASSWORD`。
3. **启动 Spring Boot**：
   ```powershell
   cd backend
   mvn spring-boot:run
   ```
4. **先用 `curl` 验证后端**：
   ```powershell
   curl.exe -X POST http://127.0.0.1:8080/api/v1/telemetry `
     -H "Content-Type: application/json" `
     -H "X-Device-Token: <你的随机Token>" `
     -d '{"deviceId":"desk-node-001","sampleId":"00000000-0000-4000-8000-000000000001","tempC":24.5,"humidity":52.0,"rssi":-58}'
   ```
   返回 HTTP `201` 且 `SELECT * FROM iot_telemetry ORDER BY id DESC LIMIT 5;` 有记录后再上电硬件。
5. **烧录 ESP32**：复制 `esp32/secrets.h.example` 为 `esp32/secrets.h`，把 `API_BASE_URL` 改为**电脑局域网 IP**（如 `http://192.168.1.50:8080`，**绝不能填 `127.0.0.1` 或 `localhost`**），Arduino IDE 安装 `ArduinoJson` 与 `DHT sensor library` 后上传 `esp32_telemetry_client.ino`。

## 三条安全红线

- **禁止 ESP32 直连 MySQL `3306`**：数据库账号绝不能进固件，`3306` 仅对本机/内网应用开放。
- **禁止 SQL 字符串拼接与硬编码密码**：所有 SQL 走 `?` 绑定，密码/Token 走环境变量或 `.gitignore` 隔离的 `secrets.h`。
- **公网部署须加 TLS**：本骨架默认仅用于局域网调试；跨公网请前置 Nginx/Caddy HTTPS 并限制频率与请求体大小。
