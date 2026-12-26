## 阶段 9：云服务器部署、CI/CD 与 AI 赋能（第 53～55 课）

> **阶段导读**：学会把写好的项目**真正挂到互联网上让面试官直接点开体验**，配好“代码一提交自动上线”的流水线，并掌握 **2026 年极度加分的 AI 辅助开发与大模型接入能力**！

---

### 第 53 课：上线你的第一个公网网站（云服务器 + 域名 + HTTPS）

> **🎯 本课目标**：买/租一台入门云服务器，用 **Docker Compose + Nginx + 免费 HTTPS 证书** 把项目真正部署上线，从此简历自带可访问 Demo 链接！
> **⏱ 预计耗时**：50 分钟 ｜ **📍 阶段**：阶段 9 ｜ **🔑 核心词**：云服务器 ECS/轻量应用服务器、安全组防火墙、DNS A 记录、Let's Encrypt HTTPS

#### 1. 上线 6 步清单（零基础照着做就行！）

1. **选一台最便宜的入门机**：国内云厂商的“轻量应用服务器”学生/新人活动机（2 核 2G/4G Ubuntu，一年几十到一百元足够跑完你的项目！）。
2. **安全组/防火墙（极其重要！）**：
   - **只放行**：`22`（SSH，最好改用密钥登录）、`80`（HTTP）、`443`（HTTPS）；
   - **绝对禁止对外开放**：**`3306`（MySQL）**、**`6379`（Redis）**！数据库和缓存只留在 Docker 内网里让后端访问！
3. **装好 Docker & Docker Compose**：从你的 **Windows PowerShell / macOS 终端 / Linux 终端**用 `ssh root@服务器IP` 连上服务器后一键安装（生成 SSH 密钥在三平台统一用 `ssh-keygen -t ed25519`）。
4. **绑定域名**（可选但超加分）：在域名 DNS 控制台添加一条 **`A` 记录**（例：`demo.你的域名.com` → 指向你的服务器公网 IP）。*(提示：中国大陆服务器绑定域名需先完成工信部备案，如果不想等也可先用 IP 或境外节点体验)*
5. **配置免费 HTTPS 证书**：使用 **`Caddy`**（自动申请续期，配置仅 3 行！）或 **`Nginx + Certbot (Let's Encrypt)`**，把网站变成带小绿锁的 `https://`！
6. **起服务 + 配日志轮转与定时备份**：每天凌晨 `cron` 自动 `mysqldump` 备份一份数据库到对象存储/备份目录！

#### 2. 极简 `Caddyfile` 自动 HTTPS 示例（新手最友好！）

```text
demo.example.com {
    reverse_proxy app:8080
}
# 就这 3 行！Caddy 会自动申请、安装并永久自动续期免费 HTTPS 证书！
```

#### 3. 新手最常踩的坑（⚠️ 红线提醒）

> **⚠️ 两个血泪坑**：① 2C2G 小机器跑 MySQL + Java + Redis 内存紧张，记得**限制 MySQL `innodb_buffer_pool_size=256M`、JVM 加 `-Xmx512m`、并给服务器加 2GB Swap 兜底**，防止半夜被 OOM Killer 默默杀掉！② **绝别关掉防火墙图省事**，黑客扫弱口令和裸奔 Redis 按分钟算。

#### 4. 验收练习与自测题

- **🧪 动手任务**：在你的云服务器上通过 `docker compose ps` 确认所有服务 `Up`，并从**手机流量**（关掉 Wi-Fi）打开你的接口验证公网可达！
- **🎯 验收标准**：说出为什么云服务器安全组必须屏蔽 `3306` 和 `6379` 对公网访问。

<details>
<summary>点击查看自测题答案与解析</summary>

- **答**：数据库和 Redis 属于内网核心数据层，只应允许后端容器通过内网访问。暴露公网会被全网扫描器暴力破解或利用未授权/弱口令漏洞勒索、删库、植入挖矿木马！

</details>

---

### 第 54 课：GitHub Actions 自动化部署 CI/CD

> **🎯 本课目标**：告别“每次改一行 Bug 都要手动打包、拖文件、重启服务器”，搭一套 **push 代码 → 自动测试 → 自动上线** 的专业 CI/CD 流水线！
> **⏱ 预计耗时**：40 分钟 ｜ **📍 阶段**：阶段 9 ｜ **🔑 核心词**：CI/CD、GitHub Actions、YAML 工作流、Secrets 密钥、自动化测试

#### 1. 大白话引入

- **CI（持续集成）**：每次你往 GitHub 推送代码，云端机器人自动帮你**编译 + 跑单元测试**，改坏了立刻发红叉警告，绝不让烂代码混进主线！
- **CD（持续部署）**：测试全绿后，机器人自动**打包 Docker 镜像、SSH 连上你的云服务器拉最新代码并平滑重启服务**！

#### 2. 动手敲一敲（直接能抄走改用的 `.github/workflows/deploy.yml`）

*(先在 GitHub 仓库 `Settings → Secrets and variables → Actions` 里加密保存 `SERVER_HOST`、`SERVER_USER`、`SERVER_SSH_KEY`，**绝不要写死在代码里！**)*

```yaml
name: CI and Auto Deploy

on:
  push:
    branches: [ main ]

jobs:
  build-test-deploy:
    runs-on: ubuntu-latest   # GitHub Actions 亦支持 macos-latest / windows-latest，但部署目标多为 Linux 故用 ubuntu-latest
    steps:
      - name: 1. 拉取代码
        uses: actions/checkout@v7

      - name: 2. 跑自动化测试（以 Go 为例；Java 换 mvn test，Python 换 pytest）
        uses: actions/setup-go@v7
        with:
          go-version: '1.27'
      - run: go test ./...

      - name: 3. SSH 连上云服务器更新并重启
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SERVER_SSH_KEY }}
          script: |
            cd /opt/my-app
            git pull origin main
            docker compose up -d --build
            docker image prune -f
```

#### 3. 验收练习与自测题

- **🎯 验收标准**：说出 CI 和 CD 各自干了什么，以及部署私钥必须存在什么地方。

<details>
<summary>点击查看自测题答案与解析</summary>

- **CI**：自动构建与运行测试检查代码质量；**CD**：测试通过后自动发布部署到服务器环境。SSH 私钥与数据库密码必须放进平台的 **Encrypted Secrets**，绝不能写明文提交到仓库。

</details>

---

### 第 55 课：2026 职场加分课——AI 辅助开发与给项目接入大模型

> **🎯 本课目标**：学会像资深工程师一样**用 AI 提效 3 倍且不被 AI 坑**，并给你的综合项目加一个面试官眼睛一亮的 **“智能客服 / 语义问答”小功能**！
> **⏱ 预计耗时**：45 分钟 ｜ **📍 阶段**：阶段 9 ｜ **🔑 核心词**：AI Coding、Code Review、Prompt Engineering、LLM API、RAG、语义缓存

#### 1. 用 AI 写代码的“高手用法” vs “新手作死”

| 场景 | 高手用法（提效 3 倍！） | 新手作死（面试秒穿帮！） |
| :--- | :--- | :--- |
| 写新接口 | 给清上下文（表结构、返回值规范、错误处理），让 AI 生成初稿后**自己逐行审并发/安全/边界** | 粘贴需求闭眼抄，连 `try/catch` 和参数校验都没看 |
| 查报错 | 贴上完整报错堆栈 + 关键代码 + 已尝试过的步骤 | 只问一句“我的 Redis 报错了怎么办” |
| 补测试 | 让 AI 帮忙列出边界用例（0、负数、空值、并发重入）并生成单元测试 | 压根不写测试 |
| **防 AI 坑检查清单** | ① 有没有 **SQL 注入**（字符串拼 SQL）？② 有没有**死锁 / 非原子操作**（先 GET 再 SET）？③ 有没有**假装存在的库或过时 API（幻觉）**？④ 有没有把**密钥写死**？ | 全信 AI，结果线上爆漏洞 |

#### 2. 超级亮眼小功能：给你的 Redis 项目接一个“智能店铺助手”！

把 **Redis + 大模型 API** 结合起来，面试官绝对会眼前一亮：
1. **调用方式**：兼容 OpenAI 格式的大模型 API（DeepSeek / 通义千问 / Gemini / OpenAI 均可，**Key 放在环境变量 `.env` 里！**）。
2. **用 Redis 做好 3 件极酷的工程优化**：
   - **对话历史记忆**：用 `List` 存最近 10 轮对话（`chat:hist:{userId}` + `LTRIM 0 9` + `EXPIRE 3600`）；
   - **接口防刷限流**：用第 38 课滑动窗口限流（防止别人把你的 Token 余额一夜刷光！）；
   - **高频问答缓存**：常见问题（如“营业时间几点？”）先查 Redis，**直接省掉大模型费用和 2 秒等待！**
3. **进阶了解词**：**RAG（检索增强生成）** = 先查你自己的店铺文档/FAQ → 塞进 Prompt 里让 AI 根据真实资料回答（大大减少 AI 胡说八道！）。

#### 3. 验收练习与自测题

- **🎯 验收标准**：审查下面这句“AI 写的代码”，立刻找出 2 个严重缺陷：`redis.set("lock", 1); redis.expire("lock", 10); ... redis.del("lock");`

<details>
<summary>点击查看自测题答案与解析</summary>

- **缺陷 1**：`set` 和 `expire` 分成两步，**非原子**（中间挂掉会永久死锁）！应改为 `SET lock <uuid> NX EX 10`；
- **缺陷 2**：没有验证锁归属就直接 `del`，可能**误删别人的锁**！应存唯一 `UUID` 并用 **Lua 脚本**先比较再删除！

</details>
