# 私有代码托管与自建：GitLab、Gitea、Forgejo、Git LFS 与权限审计

> **一分钟学习坐标**
> - **现行基线**：在 Ubuntu 24.04 LTS 或 Rocky Linux 9 上用受支持 GitLab CE 或轻量 Gitea/Forgejo；不再部署 EOL CentOS 7。
> - **主线范围**：选型评估 → 系统基线 → 网络防火墙
> - **完成证据**：
> - **边界提醒**：平台只对内网或受保护域名开放；保留防火墙，最小权限、MFA、TLS、备份和审计，禁止提交真实凭据。

- 从 SaaS 与内网部署边界出发，系统覆盖 GitLab Group/Project/MR/Runner、Gitea 与 Forgejo 轻量自建、受保护分支、Git LFS、镜像迁移、角色权限、审计日志、密钥扫描与备份恢复。 核心原则是将代码、权限、流水线、凭据与大文件作为可审计的研发资产统一治理。
- **安全红线：自建 Git 平台默认严禁裸露公网，必须置于内网/VPN 与 TLS 反向代理之后；所有密钥与令牌严禁硬编码入库。** 产品参数与菜单以各平台官方最新文档为准。

## 阶段一｜零基础（第 1–5 课）

### 第 1 课 `【零基础必修】` 公网 SaaS 与内网私有部署：先画数据边界与运维成本
#### 核心内容

**一句话：自建 Git 平台不是“装好能打开网页就更安全”。**

自建 Git 平台不是“装好能打开网页就更安全”。没有补丁更新、异地备份、TLS 加密与值班响应能力，自建实例往往比成熟 SaaS 更容易因漏洞或磁盘损坏丢失资产。

| 评估维度 | 公网 SaaS（GitHub / GitLab.com） | 内网自建（GitLab CE/EE / Gitea / Forgejo） |
| --- | --- | --- |
| **运维成本** | 零底层运维、厂商托管补丁与高可用 | 需专人负责升级、备份恢复、监控与证书续期 |
| **数据边界** | 托管于第三方云，适合开源与常规业务 | 物理隔离可控，适合涉密、内网合规与强审计团队 |
| **CI 与生态** | 市场插件与外部协作极其便利 | 需自建维护 Runner（实际执行自动测试与打包任务的“打工机”）/ Actions 与私有镜像仓 |
| **总拥有成本（TCO）** | 按席位透明计费 | 服务器/存储/备份 + **持续运维人力成本** |

**内网自建安全网络拓扑（禁止应用与数据库直连公网）**：

```text
开发者 / CI 客户端 (仅内网或企业 VPN)
              │
              ▼ HTTPS :443 / 受控 SSH :2222
    ┌───────────────────┐
    │  Nginx / Caddy    │  TLS 1.2/1.3 终结、请求体限额、限流与安全头
    │  反向代理入口      │
    └─────────┬─────────┘
              │ 内网回环 / Docker 内部网络
    ┌─────────▼─────────┐        ┌──────────────────────────┐
    │  GitLab / Gitea   │◄──────►│  隔离 CI Runner 集群      │
    │  Web & Git 核心    │        │  (非特权 Docker/K8s)     │
    └───┬───────────┬───┘        └──────────────────────────┘
        │           │
        ▼           ▼
 ┌────────────┐ ┌─────────────────┐       ┌────────────────────────┐
 │ PostgreSQL │ │ 仓库卷 / LFS 桶  │──────►│ 异地只读/离线备份存储   │
 │ (无公网口)  │ │ (加密 + 配额)    │       │ (独立账号防勒索连坐)    │
 └────────────┘ └─────────────────┘       └────────────────────────┘
```

> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，不要用系统记事本编写 CI 与部署配置。

#### 2026 自建 Git 平台的操作系统基线

- **CentOS 7 已于 2024-06-30 EOL（停止维护）**，不应再承载新的 GitLab、Gitea 或 Forgejo 实例，也不应继续把安全更新和软件包依赖寄托在旧镜像上。
- 2026 年的自建平台基线优先选 **Ubuntu 24.04 LTS** 或 **Rocky Linux 9**，但具体 GitLab Omnibus、容器运行时、数据库与对象存储的兼容矩阵，要以所选平台的官方支持矩阵为准；不要只升级操作系统却把旧 PostgreSQL、Redis 或 Ruby 运行时原样留下。

| 事项 | 迁移前检查 | 验收证据 |
|---|---|---|
| 操作系统 | 是否仍获安全更新、是否支持目标平台版本 | `cat /etc/os-release` 与官方支持矩阵 |
| 平台依赖 | GitLab/Gitea 的数据库、Redis、对象存储、邮件配置 | 版本核对表与备份恢复演练 |
| 网络与证书 | 防火墙、反向代理、TLS、SSH 端口 | 内网访问、克隆推送、证书链与日志 |
| 迁移窗口 | 仓库、LFS、CI Runner、制品与 Webhook 清单 | 只读冻结、镜像切换与回滚记录 |

- 老 CentOS 7（2024-06-30 已 EOL，停止维护）机器若暂时不能退出，至少应隔离到最小网络、限制管理入口、保留可恢复备份并设明确退役日期，不能把它包装成“稳定老系统”继续上线新项目。
- 升级时先验证操作系统生命周期，再验证平台安装包和数据库升级路径，最后验证 Runner 与 CI 缓存；`CentOS 7` 上的旧 OpenSSL、Git 和容器运行时差异常导致克隆、证书、权限和 LFS 行为变化。
### 第 2 课 `【零基础必修】` 账号、组织、群组与项目：从目录结构治理权限

禁止将成员逐个随意拉进单个仓库。按“部门/业务域 → 产品线 → 仓库”设计两级群组（Group/Org），遵循**最小权限继承**：

```text
org-acme (顶层：仅 Owner 双人托管，不日常编码)
├── platform/      (基建组：Maintainer 少而精)
│   ├── infra-tf
│   └── ci-templates
├── product-a/     (业务组：Developer 日常开发)
│   ├── api-server
│   └── web-app
└── external-coop/ (外包/临时协作隔离区：仅见指定单仓，设到期时间)
```

**错误做法 vs 正确做法**：离职时仅禁用员工网页登录账号，却漏掉其创建的个人访问令牌（PAT）、部署密钥（Deploy Key）与机器人账号 → 建立统一的凭据台账，离职清单同步吊销全部令牌与 SSH 公钥。

### 第 3 课 `【零基础必修】` 导入本地仓库与镜像：完整保留分支、标签与历史

只拷贝工作目录打包上传会丢失全部提交历史、分支、标签与 LFS 对象。正确迁移使用裸镜像（`--mirror`）：

```bash
# 1. 从源仓库创建完整裸镜像（含所有 refs/分支/标签）
git clone --mirror git@old-git.internal:product-a/api-server.git api-server.git
cd api-server.git

# 2. 检查分支与标签数量（迁移前留基线）
git show-ref | wc -l
git tag | wc -l

# 3. 推送全部引用到目标空仓库（目标仓须先禁用保护或仅放行迁移窗口）
git push --mirror git@new-git.internal:product-a/api-server.git
```

### 第 4 课 `【零基础必修】` SSH 密钥与 HTTPS 访问令牌：绑定用途与有效期

- **个人开发机**：使用独立 `ed25519` SSH 密钥（加本地口令 passphrase），每台设备一把，丢失即单点吊销：
  ```bash
  ssh-keygen -t ed25519 -C "alice-laptop-2026" -f ~/.ssh/id_ed25519_work
  ```
- **自动化脚本 / CI**：禁止复用个人长效全权限 PAT，改用**项目级/群组级最小作用域短期令牌**（如仅 `read_repository`，有效期 ≤ 90 天，登记到期轮换提醒）。

### 第 5 课 `【零基础必修】` 受保护分支与标签：防止主干被强推覆盖

默认分支（`main`）与发布标签（`v*`）上线前必须开启四条硬保护规则：
1. **禁止强推（Force Push = Disabled）**；
2. **禁止直接推送（Allowed to push = No one / 仅紧急受控通道）**；
3. **合并前要求 CI 流水线全绿 + 至少 1 名独立评审批准 + 所有讨论已解决**；
4. **受保护标签 `v*` 禁止删改**，确保线上制品始终对应不可篡改的源码快照。

- 受保护分支和标签是防止主干被覆盖的第一道门。 默认保护 `main`/`release`：禁止直接 push、禁止 force push、要求至少一名评审和必需 CI 通过，限制允许合并和维护的角色；发布标签只允许发布负责人或受保护流水线创建，禁止移动或删除已有标签。
- 给受保护分支配明确的规则和 Owner，不要只依赖“大家自觉”。 紧急修复也要走分支和 MR，管理员绕过要有审批和审计记录，不能成为日常操作。

- 落地时先做最少量规则：默认分支保护、合并前流水线通过、禁止强推；随后再加合并队列、审批规则和代码所有者。 用 GitLab/Bitbucket/Gitea 的实际权限测试验证：普通开发者能否直接 push、能否删标签、能否绕过检查；确认 CI 机器人和管理员账号没有被共享。
- 对受保护变量、部署环境和标签触发发布要一起核查，避免分支保护严格但标签可随意覆盖。 验收产出是一张分支/标签规则表及一次拒绝推送演练，确保意外和恶意覆盖都被挡住。
## 阶段二｜入门（第 6–10 课）

### 第 6 课 `【核心必学】` GitLab Merge Request：小批量评审与合并队列
**一句话：GitLab Merge Request：小批量评审与合并队列。**

创建 MR 时强制遵循：单 MR 原则上 ≤ 400 行有效改动、不混入无关重构、附验证证据与回滚方案。高并发主干推荐启用**合并列车（Merge Trains）**或基于最新 `main` 的**合并队列**，避免两份各自通过 CI 的 MR 合在一起后彼此冲突破坏主干。

- GitLab Merge Request 的价值在于让变更可评审、可测试、可回滚。 控制 MR 大小，按一个问题和一组验收标准拆分；描述写清动机、方案、影响、测试结果、数据库/配置变更和回滚方式；作者先自评审，删除调试代码和无关格式。
- 评审者优先看正确性、安全、数据一致性和并发，再给命名/风格意见；每条评论指出风险与建议，避免“看起来不行”这种无法行动的反馈。 讨论解决后再合并，不把未解决分歧藏在离线聊天里。

- 合并队列和流水线要在合并前验证“与主干合并后的结果”，而不只是分支单独通过。 必需检查放在 MR 上，流水线缓存和并发要配置合理；发布前做一次小批量合并演练，确认无冲突、检查和审批真实生效。 评审记录是知识资产：复杂取舍链接到设计文档和 Issue，后续回看能知道为什么这么做。
- 验收产出是一份 MR 模板和样例评审：变更摘要、风险、验证、回滚、评审意见已解决，确保小批量变更能快速进入主干而不牺牲质量。 对超长 MR 应拆成可独立回滚的提交，避免评审疲劳。
### 第 7 课 `【核心必学】` `CODEOWNERS` 与评审路由

> **大白话理解**：`CODEOWNERS` 就是仓库的**“目录责任田表”**——谁改了 `/db/migrations/`（数据库变更）或 CI 配置，系统就自动呼叫对应负责组来审批，防止关键改动没人看就直接合进主干。

在 GitLab `.gitlab/CODEOWNERS` 中按目录声明必审团队组（至少两人轮换）：

```text
# 语法：<路径>  @group（绑定群组而非个人，防离职/休假阻塞）
[Application]
/src/                   @product-a/backend-devs

[Critical Infra & Schema]
/db/migrations/         @platform/dba-team @product-a/leads
/.gitlab-ci.yml         @platform/devops-team
/deploy/                @platform/sre-team
```

### 第 8 课 `【核心必学】` GitLab Runner：Executor 隔离与构建缓存

**安全红线**：禁止使用特权 **Shell Executor** 在宿主机直接运行来自不可信分支或外部 PR 的构建脚本（等同把宿主机 shell 权限交给任意提交者）。优先采用 **Docker / Kubernetes Executor**，按信任级别拆分标签：

```toml
# /etc/gitlab-runner/config.toml 关键安全示例（非完整文件）
concurrent = 4

[[runners]]
  name = "ci-docker-untrusted"
  executor = "docker"
  [runners.docker]
    image = "alpine:3.20"
    privileged = false          # 禁特权模式，防容器逃逸
    pull_policy = "if-not-present"
    volumes = ["/cache"]        # 仅挂载构建缓存，禁挂宿主机 /var/run/docker.sock
```

> 图解占位 `P-284`：内网 GitLab 代码仓经 Webhook 触发 Runner 构建并推送私有镜像仓的架构图。目标文件 `assets/illustrations/gitlab-bitbucket-gitea-selfhost/01-gitlab-selfhost-runner-arch.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 9 课 `【核心必学】` `.gitlab-ci.yml` 工程化：阶段、规则与受保护发布

> **大白话理解**：`.gitlab-ci.yml` 是交给机器自动跑的**“发版前安检清单”**——每次推送代码自动依次闯关：查密钥泄漏（`lint`）→ 跑测试（`test`）→ 打包（`build`）→ 审核后发布（`deploy`）。

```yaml
stages: [lint, test, build, deploy]

variables:
  DOCKER_TLS_CERTDIR: "/certs"

secret_scan:
  stage: lint
  image: zricethezav/gitleaks:latest
  script:
    - gitleaks detect --no-banner --source .
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

unit_test:
  stage: test
  image: node:22-alpine
  cache:
    key: { files: [package-lock.json] }
    paths: [.npm/]
  script:
    - npm ci --cache .npm --prefer-offline
    - npm test
  artifacts:
    when: always
    expire_in: 7 days           # 必须设过期期，防止制品打爆磁盘
    paths: [coverage/]

deploy_prod:
  stage: deploy
  tags: [prod-isolated-runner]  # 仅受保护环境专用 Runner
  environment:
    name: production
  script:
    - echo "Deploy artifact for $CI_COMMIT_SHORT_SHA"
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
      when: manual              # 生产发布保留人工确认闸门
```

### 第 10 课 `【核心必学】` CI 变量、密钥与环境保护

| 风险做法 | 正确配置 |
| --- | --- |
| 将生产数据库密码设为普通项目变量 | 勾选 **`Protected`（仅受保护分支/标签可读）** + **`Masked`（日志自动脱敏掩码）** |
| 在脚本里 `env` 或 `echo $TOKEN` 调试 | 严禁打印变量；敏感文件用 `File` 类型变量并限 `0600` 权限 |
| 开发/预发/生产共用同一组凭据 | 按 `environment`（dev/staging/prod）严格隔离与最小授权 |
| 密钥误提交后只删当前文件再次提交 | **立刻吊销轮换该密钥**，再清理 Git 历史与检查 CI 日志 |

**GitLab Omnibus 自建关键加固片段（`/etc/gitlab/gitlab.rb`）**：

```ruby
# 仅列核心安全与备份字段，完整参数以 GitLab 官方最新文档为准
external_url 'https://git.internal.example'

# 若使用前置反代终结 TLS，则内部仅监听回环并关闭内置 nginx ssl
nginx['listen_addresses'] = ['127.0.0.1']
nginx['listen_port'] = 8080
nginx['listen_https'] = false

# 关闭未使用的重型组件以降低内存与攻击面
registry['enable'] = false
gitlab_kas['enable'] = false

# 备份保留 7 天（仍须同步至异地独立账号对象存储！）
gitlab_rails['backup_keep_time'] = 604800

# 建议启用企业 SSO/OIDC 并关闭无审批开放注册
gitlab_rails['gitlab_signup_enabled'] = false
```

修改后执行 `sudo gitlab-ctl reconfigure` 生效，并将 `/etc/gitlab/gitlab-secrets.json` 与 `gitlab.rb` 纳入加密离线备份（丢失 secrets 文件会导致备份中的加密 CI 变量无法解密）。

## 阶段三｜进阶（第 11–16 课）

### 第 11 课 `【核心必学】` Gitea 与 Forgejo 架构：轻量单二进制的边界
**一句话：Gitea 与 Forgejo 架构：轻量单二进制的边界。**

**Forgejo** 为 Gitea 的社区驱动开源分支，两者均以单个 Go 二进制配合关系型数据库（推荐 PostgreSQL）提供轻量仓库、Issue、PR、内置 Actions 与包仓库，内存占用远低于完整 GitLab（通常几百 MB 即可运行中小团队实例）。

**核心边界**：轻量单二进制不等于免运维。上线仍须独立管理 PostgreSQL、持久化数据卷、HTTPS 反向代理、升级回滚脚本与定期备份恢复演练。

- Gitea/Forgejo 是轻量自建代码平台，部署简单但边界要清楚。 单二进制/容器加数据库即可运行，但高可用、对象存储、邮件、SSO、备份、升级和 Runner 仍需要额外组件；适合中小团队、内网或资源有限场景，大型组织和高度合规需求要评估审计、权限精细度、生态和升级支持。
- 架构上通常 Nginx/反向代理 → Gitea/Forgejo → 数据库/对象存储 → Runner/镜像仓库，先画清数据目录、端口、证书和外部依赖。

- 部署时给 Git 数据目录独立磁盘和备份，不使用默认弱密码，关闭不需要的注册和公开接口；Git over SSH 的端口、authorized_keys 和用户权限要实测，HTTPS 证书用可信来源。
- 升级前查 release notes 和数据库迁移步骤，先备份并演练回滚；镜像/二进制来源要核对，容器不要长期以 root 运行。 Runner 和 Web 服务分离，Runner 注册 Token 和 secrets 按最小权限管理。
- 验收时验证克隆、推送、MR、CI、备份恢复和升级失败回退，明确单机故障时 RPO/RTO，而不是只说“装好了”。
### 第 12 课 `【核心必学】` Docker Compose 自建 Gitea：持久卷、数据库与反代
#### 核心内容

**一句话：Docker Compose 自建 Gitea：持久卷、数据库与反代。**

**安全铁律**：禁止将 `3000` 或 `5432` 数据库端口直接 `0.0.0.0` 暴露到公网；仅暴露至内网/本机回环并前置 Nginx/Caddy TLS 反向代理。

```yaml
# docker-compose.yml（测试与内网最小模板；生产密码改用受控 .env 或密钥管理）
services:
  gitea:
    image: gitea/gitea:1.22
    restart: unless-stopped
    environment:
      - GITEA__database__DB_TYPE=postgres
      - GITEA__database__HOST=db:5432
      - GITEA__database__NAME=gitea
      - GITEA__database__USER=gitea
      - GITEA__database__PASSWD=${GITEA_DB_PASS}
      - GITEA__server__DOMAIN=git.internal.example
      - GITEA__server__ROOT_URL=https://git.internal.example/
      - GITEA__service__DISABLE_REGISTRATION=true   # 关闭公网自助注册
    volumes:
      - gitea_data:/data
      - /etc/localtime:/etc/localtime:ro
    ports:
      - "127.0.0.1:3000:3000"   # 仅监听回环，由 TLS 反代统一转发
      - "2222:22"               # 仅对内网开放 Git SSH
    depends_on: [db]

  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      - POSTGRES_USER=gitea
      - POSTGRES_PASSWORD=${GITEA_DB_PASS}
      - POSTGRES_DB=gitea
    volumes:
      - pg_data:/var/lib/postgresql/data
    # 故意不映射 ports 到宿主机，杜绝数据库暴露

volumes:
  gitea_data:
  pg_data:
```

**前置 Nginx 关键代理片段**：配置有效内网/ACME TLS 证书、`client_max_body_size 512m;`（支持大 push/LFS）并转发 `Host` / `X-Forwarded-Proto https`。

```nginx
# /etc/nginx/conf.d/gitea.conf（最小安全反代模板）
server {
    listen 443 ssl http2;
    server_name git.internal.example;

    ssl_certificate     /etc/nginx/certs/git.crt;
    ssl_certificate_key /etc/nginx/certs/git.key;
    ssl_protocols       TLSv1.2 TLSv1.3;

    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;

    client_max_body_size 512m;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
    }
}
```

**Gitea / Forgejo `app.ini` 关键安全项核查**：

```ini
[security]
INSTALL_LOCK = true
MIN_PASSWORD_LENGTH = 12
PASSWORD_COMPLEXITY = lower,upper,digit,spec

[service]
DISABLE_REGISTRATION = true
REQUIRE_SIGNIN_VIEW = true     ; 强制登录才可浏览私有实例

[session]
COOKIE_SECURE = true           ; 仅限 HTTPS 下发会话 Cookie

[webhook]
ALLOWED_HOST_LIST = private    ; 按需收紧出站 Webhook 目标，防 SSRF 探测内网
```

**Gitea / Forgejo Actions 工作流示例（`.gitea/workflows/ci.yml`）**：

```yaml
name: CI
on: [push, pull_request]
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run lint
      - run: npm test
```
### 第 13 课 `【核心必学】` 备份、恢复与定期演练

**没有经过恢复验证的备份等于没有备份**。备份必须同时覆盖：**数据库 + 仓库裸数据 + LFS 对象 + 配置文件/密钥**（且存放在与宿主机隔离的异地存储）。

```bash
#!/usr/bin/env bash
set -euo pipefail
TS=$(date +%Y%m%d_%H%M%S)
DEST="/backup/gitea_${TS}"
mkdir -p "$DEST"

# 1. 一致性导出 PostgreSQL（仅示例变量名）
docker exec gitea-db-1 pg_dump -U gitea gitea | gzip > "$DEST/db.sql.gz"
# 2. 备份 Gitea 数据卷（含仓库、LFS、附件、app.ini）
docker run --rm -v gitea_data:/data:ro -v "$DEST":/out alpine \
  tar czf /out/gitea_data.tar.gz -C /data .
# 3. 记录校验和供恢复验证
sha256sum "$DEST"/* > "$DEST/SHA256SUMS"
```

**季度演练清单**：在全新隔离机器还原备份 → 校验 `SHA256SUMS` → 启动实例 → 用普通用户 SSH 克隆并拉取历史标签与 LFS 大文件。

**自动化备份校验脚本要点（`restore_verify.sh`）**：

```bash
#!/usr/bin/env bash
set -euo pipefail
BACKUP_DIR="${1:?用法: ./restore_verify.sh /backup/gitea_20261226_020000}"

# 1. 先验压缩包与校验和完整性（不碰生产环境）
(cd "$BACKUP_DIR" && sha256sum -c SHA256SUMS)

# 2. 在隔离临时库验证 SQL 可完整解压与解析
gzip -t "$BACKUP_DIR/db.sql.gz"
tar -tzf "$BACKUP_DIR/gitea_data.tar.gz" > /dev/null

echo "[OK] 校验和与归档可读；下一步请在独立测试容器完成真实还原与 git clone 演练。"
```

**常见备份盲区**：仅检查 `tar` 退出码为 0 而未校验 SQL 是否为 0 字节空文件；备份与运行环境挂载在同一块宿主机硬盘，磁盘故障时一并丢失。

### 第 14 课 `【核心必学】` Git LFS 指针与对象：大文件不进普通历史

普通 Git 对二进制文件每次改动都会保留完整新副本，仓库迅速膨胀至数 GB。**Git LFS** 仅在 Git 历史中提交几百字节的文本指针，实际大文件上传至独立 LFS 存储。

```text
# .gitattributes — 必须在首次提交大文件前配置！
*.psd filter=lfs diff=lfs merge=lfs -text
*.zip filter=lfs diff=lfs merge=lfs -text
*.mp4 filter=lfs diff=lfs merge=lfs -text
*.onnx filter=lfs diff=lfs merge=lfs -text
```

```bash
git lfs install
git lfs track "*.onnx"
git add .gitattributes model.onnx
git commit -m "chore(lfs): track onnx model via Git LFS"
# 验证仓库内保存的是轻量文本指针而非二进制本体
git lfs ls-files
```

> 图解占位 `P-285`：Git 仓库只存轻量文本指针而大体积二进制文件独立存放 LFS 对象存储图。目标文件 `assets/illustrations/gitlab-bitbucket-gitea-selfhost/02-git-lfs-pointer-storage.webp`；当前正文保留离线文字说明，图片生成并验收入库前不伪造替代素材。

### 第 15 课 `【核心必学】` Git LFS 历史迁移与存储配额治理

若团队已误将 500MB 视频或权重直接提交进历史，仅补 `.gitattributes` 无效，必须在**做好完整裸镜像备份后**于维护窗口改写历史：

```bash
# 先在可丢弃副本测试！改写历史会产生新 commit SHA，需全员重新克隆
git lfs migrate import --everything --include="*.mp4,*.zip"
# 核对大小与 LFS 指针
git lfs ls-files --size | head -n 20
git count-objects -vH
```

同时在平台端为项目设置 **LFS 容量配额**，严禁未经审核将完整生产数据集或含隐私样本文件塞入代码仓/LFS。

<!-- WIDGET:git_platform_lab -->

### 第 16 课 `【核心必学】` 跨平台镜像迁移与切换窗口

1. **T−7 天预演**：在测试实例演练 `--mirror`、群组权限映射、保护分支规则、CODEOWNERS 与 Runner 注册；
2. **冻结窗口（如周六 20:00–22:00）**：旧平台设为只读 → 执行最终增量镜像推送 + `git lfs fetch --all` / `git lfs push --all`；
3. **交叉核对**：比对所有仓库的 `git show-ref` 哈希清单，用普通开发账号实测 SSH/HTTPS 克隆、提交 MR、触发 CI 与拉取 LFS；
4. **切流与回退点**：DNS/配置切换新地址，旧平台保持只读观察 14–30 天确认无遗漏后再吊销旧令牌并归档审计。

**迁移切换检查单（按时间节点执行）**：

| 阶段 | 核心核验动作 | 通过标志 |
| --- | --- | --- |
| **T−14 天** | 盘点仓库数、总体积、LFS 占比、Issue/PR 是否迁、Runner 标签、CI 变量与 Webhook | 盘点表与负责人确认 |
| **T−7 天** | 测试环境跑通 `--mirror` + 恢复演练 + 权限组映射 | 非管理员账号克隆与 CI 跑通 |
| **切换窗口** | 旧平台切只读 → 最终同步 refs 与 LFS → 全量哈希比对 | `git show-ref` 哈希 100% 一致 |
| **T+1 天** | 抽样开发机 SSH 克隆、拉旧标签、新建 PR 触发 CI、验审计日志 | 关键业务线零阻断 |
| **T+14/30 天** | 撤销旧平台 PAT/Deploy Key、停旧 Runner、关闭同步、归档只读审计 | 旧平台无活跃写入与凭证 |

## 阶段四｜深入（第 17–21 课）

### 第 17 课 `【进阶精通】` 角色模型：最小权限矩阵

| 角色 | 读代码/Issue | 推特性分支 | 审/合 `main` | 改保护规则/密钥/删仓 | 典型分配对象 |
| --- | :---: | :---: | :---: | :---: | --- |
| **Guest** | 有限/Issue | 否 | 否 | 否 | 业务反馈方 |
| **Reporter** | 是（只读） | 否 | 否 | 否 | 测试/只读审计/BI |
| **Developer** | 是 | 是 | 否（须 PR） | 否 | 日常开发与外包 |
| **Maintainer** | 是 | 是 | 按规则批准 | 部分项目级设置 | 模块技术负责人 |
| **Owner** | 是 | 是 | 紧急受控 | 是（含删仓与成员） | 平台组双人托管 |

禁止为省事给全员发 Maintainer/Owner；临时提权必须记录工单号、负责人与自动回收日期。

- 角色模型要用最小权限矩阵而不是“管理员/普通用户”两档。
- 把成员按职责分成 Owner、Maintainer、Developer、Reporter、Guest（或平台对应等价角色），列出每个角色能读代码、推分支、合并 MR、管理 Runner、改 CI 变量、创建标签和访问制品库的权限；敏感操作如删除仓库、改保护规则、管理密钥只给少量管理员并启用 MFA。
- 项目组与子组权限逐层继承时要画出来，避免为了方便把整个组设成 Maintainer。

- 定期做权限审计：离职/转岗人员及时移除，外部承包商有到期时间，Token 和部署密钥按用途命名并限制 scope；CI 作业尽量用项目级环境变量和受保护分支，避免所有仓库共享管理员凭据。 测试方法是“最小身份做日常任务能否完成、越权动作是否被拒”，而不是只看权限页。
- 验收产出是一张角色-动作矩阵和一次越权测试记录，显示普通开发者能提交 MR 但不能改保护规则/读取生产密钥，管理员操作有审计。
### 第 18 课 `【进阶精通】` 受保护分支与受控紧急通道
**一句话：线上 P0 故障修复若确需缩短等待，禁止给管理员留无审计的永久后门。**

线上 P0 故障修复若确需缩短等待，**禁止给管理员留无审计的永久后门**。应配置专门的受控应急流程：临时工单授权 → 允许双人中任意值班负责人加速合并 → 系统自动向安全/平台频道发送告警 → 24 小时内补齐完整评审记录与复盘。

- 受保护分支和受控紧急通道要成对设计。 正常流程要求 MR、评审、流水线通过和合并队列；生产事故时允许管理员在限定时间、限定分支、记录理由的前提下绕过。 绕过前确认影响和回滚，绕过动作自动写审计日志并创建事故单，事后补评审、补测试和复盘；不要让“紧急权限”成为所有发布的标准路径。
- 对不同环境设置不同保护：测试分支可宽松，生产分支和发布标签严格，部署环境用受保护环境变量和审批。

- 测试紧急通道时要验证审计和到期：谁能触发、需要谁批准、能改哪些分支/标签、日志在哪里、过期是否自动撤销。 对强制推送、删除分支、改流水线配置和读取 secrets 这类操作单独列出并加强限制；机器人账号的作用域和 Token 定期轮换。
- 验收产出是一份紧急操作手册和演练记录：何时可绕过、谁批准、命令是什么、如何确认恢复、何时补审，确保紧急通道解决故障但不制造不可追溯的破坏。 所有绕过都要在事后评审中被复核，不能匿名操作，也不能用共享管理员账号掩盖实际操作人。 演练要同时验证正常 MR 路径不受影响。
### 第 19 课 `【进阶精通】` 审计日志、Webhook 验签与令牌轮换

接收平台 Webhook 的服务必须校验 **HMAC-SHA256 签名** 与请求幂等性，防止伪造事件触发恶意部署：

```python
import hmac, hashlib

def verify_webhook(raw_body: bytes, secret: str, sig_header: str) -> bool:
    """校验 Gitea/GitHub 风格 X-Hub-Signature-256，防伪造与时序侧信道"""
    expected = "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig_header)
```

定期导出并离线归档审计日志（成员变更、权限提权、导出、令牌创建、强推/绕过保护），保留周期符合行业合规要求。

### 第 20 课 `【进阶精通】` 密钥扫描拦截与泄露第一分钟响应

在本地安装 `pre-commit` + `gitleaks` 前置拦截，同时在 CI 服务端二次兜底（防止本地 `--no-verify` 跳过）：

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.4
    hooks:
      - id: gitleaks
```

**发现真实密钥已推送后第一分钟执行顺序**：
1. **立即吊销并轮换密钥**（云控制台/数据库/Token 页面），让旧值瞬间失效；
2. 检查平台审计日志与业务调用日志，评估泄露窗口内是否存在异常调用；
3. 使用 `git filter-repo` 或平台清理工具清除历史引用并强制 gc；
4. 切勿仅删除最新文件再提交，这无法阻止任何人从 `git log` 读取旧密钥。

**自定义 `.gitleaks.toml` 与安全历史清理命令示例**：

```toml
# .gitleaks.toml — 补充团队私有令牌前缀规则，并仅精准放行测试假数据
title = "Team Secret Scan Rules"

[extend]
useDefault = true

[[rules]]
id = "internal-api-token"
description = "内部平台服务令牌"
regex = '''acme_live_[0-9a-zA-Z]{24,}'''

[allowlist]
description = "放行明确标记为 mock 的测试夹具"
paths = ['''^tests/fixtures/mock_.*\.json$''']
```

```bash
# 仅在完成吊销与裸镜像备份后，使用 git-filter-repo 替换历史中的泄露字符串
# replacements.txt 内容格式：OLD_LEAKED_VALUE==>***REDACTED***
git clone --mirror git@git.internal.example:product-a/api-server.git clean.git
cd clean.git
git filter-repo --replace-text ../replacements.txt
# 确认无残留后通知团队协调推送与重新克隆
```

### 第 21 课 `【进阶精通】` 私有制品与包仓库治理
**一句话：私有制品与包仓库治理。**

构建产物（Docker 镜像、npm/PyPI/Maven 包）必须遵循：**不可变版本标签**（禁止用可变 `latest` 直接发布生产）、**独立命名空间权限隔离**、**保留期与垃圾回收策略**（避免旧版本镜像打爆对象存储），并对上游第三方依赖代理配置来源白名单与漏洞扫描。

- 私有制品与包仓库治理的核心是权限、不可变性和供应链。 GitLab/Gitea 的包仓库或容器镜像仓库要与项目权限一致：匿名不可拉取私有包，写入只给发布流水线，读取按团队或环境分配；包名加组织和项目前缀，版本不可覆盖，容器镜像使用 digest，保留至少一个可回滚版本和清理策略。
- CI 用短期 Token 或受保护变量，不在日志打印 registry 登录命令中的密码，也不把长期 Token 写进开发机配置。

- 依赖方要有锁文件和校验，内部公共包被删除或重命名会影响很多服务，删除前先查依赖关系并通知。 定期扫描包中许可证、漏洞和敏感文件，发布说明记录变更；对 npm/Maven 等生态配置 registry 优先级与 scope，防止依赖混淆。 备份元数据和制品，确认恢复后版本和校验一致。
- 验收产出是一张仓库权限与保留策略表，并演练“发布新版本 → 另一个项目按锁文件拉取 → 删除旧版本前确认无引用”，证明私有包可控、可追溯、可回滚。 包仓库的匿名访问必须单独验证为拒绝。
## 阶段五｜精通（第 22–26 课）

### 第 22 课 `【进阶精通】` 平台选型矩阵（GitLab / Bitbucket / Gitea / Forgejo）

| 平台 | 资源占用 | CI/安全内建度 | 适用团队 | 主要考量 |
| --- | --- | --- | --- | --- |
| **GitLab（自建/SaaS）** | 高（自建建议≥8GB 内存起） | 极高（Runner/制品/审计完整） | 30 人以上中大型或强流程团队 | 运维与升级成本较高，部分高级安全审计属付费版 |
| **Bitbucket** | 中（云/Data Center） | 中 | 深度绑定 Jira / Confluence 团队 | 生态强依赖 Atlassian 体系 |
| **Gitea** | 低（单二进制+PG） | 中（Built-in Actions + Packages） | 5–50 人小团队、内网轻自建 | 部署快、资源省，企业级治理插件较精简 |
| **Forgejo** | 低（单二进制+PG） | 中（社区驱动活跃） | 重视纯开源治理的轻量自建团队 | 与 Gitea 高度相似，升级前核对社区发布日志 |

### 第 23 课 `【进阶精通】` 高可用、容量与灾难恢复目标（RPO/RTO）

| 故障场景 | 建议 RPO（最大数据丢失） | 建议 RTO（恢复耗时） | 核心手段 |
| --- | --- | --- | --- |
| **单人误删仓库/分支** | ≤ 1 小时 | ≤ 30 分钟 | 受保护分支 + 延迟回收站 + 定时快照 |
| **PostgreSQL 损坏** | ≤ 15 分钟 | ≤ 1 小时 | 异地 WAL 归档 / 主从切换 |
| **宿主机勒索/整机毁坏** | ≤ 24 小时 | ≤ 4 小时 | 离线只读异地备份（不可被同账号删除）+ 演练手册 |

关键要求：**备份存储必须与生产主机分离账号与网络权限**，否则勒索攻击会连同在线备份一起加密。

- RPO 表示最多能接受丢多少数据，RTO 表示故障后多久恢复服务。 自建 Git 平台要按业务定目标：代码和 MR 数据也许可容忍 15 分钟丢失，受保护分支和发布标签可能要求接近零丢失；RTO 从几小时到一天取决于团队规模。
- 设计上覆盖数据库备份、Git 数据仓库目录、对象存储、配置、密钥和 Runner 缓存；备份要异机/异地，定期演练恢复并记录实际耗时，而不是只看“备份任务成功”。

- 高可用可选主备或容器多副本，但数据库和共享存储才是难点，不要把 Web 副本数量当高可用。 容量要监控仓库大小、对象存储、数据库连接、CI 并发、磁盘 inode 和备份窗口，制定清理大文件/LFS 策略与扩容阈值。
- 灾难演练要验证：恢复后能克隆/推送、MR 历史可读、Runner 能重新注册、证书和 SSO 正常；如果达不到 RPO/RTO，记录差距和整改。 验收产出是备份清单、恢复手册与一次实测演练，给出真实恢复时间和数据校验结果。 备份文件必须做一次实际还原验证，不能只确认文件存在。
### 第 24 课 `【进阶精通】` 内网 SSO / LDAP 统一认证与例外管理
**一句话：内网 SSO / LDAP 统一认证与例外管理。**

- 接入企业 OIDC（基于 OAuth 的身份认证层） / SAML / LDAP 后，自动按部门组映射平台群组权限，员工离职在统一身份源禁用后即时阻断登录。
- **必补两项漏洞**：① 同步自动吊销或设短到期时间清理历史 PAT/SSH 密钥；② 保留 1–2 个独立应急本地管理员账号（高强度随机口令+双人保管+开启硬件 2FA），防止 SSO 故障时全体被锁在门外。

- 内网 SSO/LDAP 统一认证能减少账号孤岛，但登录可用性和权限映射必须设计好。 接入前确认身份源协议、用户/组的唯一标识、离职/转组同步、MFA、会话有效期和服务账号策略；把 LDAP/SSO 组映射到平台组时遵循最小权限，不要因为名字相近就自动授予 Maintainer。
- 保留至少一个受控本地管理员作为 SSO 故障时的恢复入口，但该账号要强密码、MFA、受监控并定期复核；为外部合作方建立到期账号和例外流程。

- 测试要覆盖新用户首次登录、组变更、离职禁用、MFA 失败、身份源不可用、时钟偏差和会话撤销；确认用户被移出组后权限立即或按预期窗口失效。 日志记录登录、授权、失败和权限变更，不记录密码/Token；身份源证书和配置备份纳入灾难恢复。
- 验收产出是一张身份映射表和一次演练：SSO 正常登录、被禁用账号无法登录、组变更后权限变化、身份源故障时恢复路径可用且不绕过审计。 例外的外部账号必须有到期日、负责人和单独复核记录。
### 第 25 课 `【进阶精通】` 四类严重事故应急处置卡

| 事故类型 | 立即动作 | 禁止动作 | 证据留存位置 |
| --- | --- | --- | --- |
| **有效密钥泄露** | 立刻吊销轮换 → 查访问日志 | 只删最新文件不吊销、公开群发原密钥 | CI 日志、平台审计、云端账单日志 |
| **恶意提交/后门代码** | 隔离分支/回滚发布 → 冻结涉事账号令牌 | 直接强推覆盖抹除取证记录 | Commit SHA、MR 记录、Runner 执行日志 |
| **核心仓库误删** | 停自动清理 → 查回收站与异地快照 | 在唯一损坏卷上盲目反复修复 | 平台审计日志（操作人/IP/时间） |
| **宿主机勒索加密** | 立刻断网隔离 → 启用离线洁净备份重建 | 盲目用未验毒在线备份覆盖现场 | 主机快照、防火墙日志、离线备份校验值 |

### 第 26 课 `【进阶精通】` 结课实战：旧平台迁移到可审计自建平台与退役
**一句话：结课实战：旧平台迁移到可审计自建平台与退役。**

- 完整闭环验收包含五阶段：① 资产盘点（仓库数/体积/LFS/Runner/密钥/Webhook/权限组）；② 测试实例预演与恢复验证；③ 冻结窗口全量 `--mirror` 与 LFS 校验；④ 普通用户 + 自动化账号多角色抽样（SSH 克隆、PR 保护、CI 发布、审计追溯）；⑤ 旧平台保留只读窗口期满后，撤销旧令牌、停用旧 Runner、关闭同步并归档审计记录。

- 旧平台迁移到自建可审计平台，先盘点再迁移：仓库、分支、标签、MR/Issue 历史、CI 配置、Runner、制品、Webhook、SSO、用户和权限、备份/证书逐项建清单；确定哪些必须保留、哪些可以归档、停写窗口和回滚条件。
- 迁移前在测试环境全量演练，验证 Git 对象、默认分支、保护规则、LFS 大文件、历史链接和 CI 流水线；用户先用只读/影子方式验证，再切写权限。 过程中保留旧平台只读窗口，避免两边同时写入分叉。

- 退役不是关服务器：先确认所有仓库已迁移、依赖方/集成已切换、DNS/SSO/Webhook 不再指向旧平台、备份可恢复、审计日志满足保留要求；撤销旧平台 Token、Runner 和外部账号，清理数据按合规要求保留或销毁。 迁移报告记录仓库数、失败项、校验方法、用户培训、意外和回滚演练。
- 验收产出是迁移清单和切换记录，证明新平台权限、保护规则、CI、备份和审计可用，旧平台在观察期后安全退役且没有未迁移依赖。

> **配套实战工程**：[taskhub-fullstack](../../projects/taskhub-fullstack/README.md) 可直接运行。建议动手：为测试和容器构建设计可重复流水线与失败门禁。
#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：在本机自建 Gitea + PostgreSQL 私有代码托管，并演练数据库、仓库与 LFS 的一致性备份恢复。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Docker Engine 26+`、`Docker Compose v2.24+`、`OpenSSL 3.0+`；Gitea 1.22+（生产以官方最新稳定 tag 为准），仅绑定 `127.0.0.1`。

建目录（exact 命令）：

```bash
mkdir -p gitea-lab && cd gitea-lab
```

完整代码 `bootstrap_gitea.sh`：生成随机本地口令、最小 Compose 与回环端口，并启动服务。

```bash
#!/usr/bin/env bash
set -euo pipefail
mkdir -p data config db
umask 077
# 首次启动生成随机会话口令，已有 .env 时禁止覆盖
if [[ ! -f .env ]]; then
  secret="$(openssl rand -hex 24)"
  cat > .env <<EOF
POSTGRES_DB=gitea
POSTGRES_USER=gitea
POSTGRES_PASSWORD=${secret}
GITEA_TAG=1.22.6-rootless
GITEA_DOMAIN=git.example.internal
HTTP_PORT=3000
SSH_PORT=2222
EOF
fi

cat > compose.yaml <<'YAML'
services:
  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - ./db:/var/lib/postgresql/data
    # 数据目录和数据库就绪同时满足后才可启动 Gitea
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 3s
      retries: 12
  gitea:
    image: gitea/gitea:${GITEA_TAG}
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy
    environment:
      USER_UID: "1000"
      USER_GID: "1000"
      GITEA__database__DB_TYPE: postgres
      GITEA__database__HOST: db:5432
      GITEA__database__NAME: ${POSTGRES_DB}
      GITEA__database__USER: ${POSTGRES_USER}
      GITEA__database__PASSWD: ${POSTGRES_PASSWORD}
      GITEA__server__DOMAIN: ${GITEA_DOMAIN}
      GITEA__server__ROOT_URL: http://${GITEA_DOMAIN}:${HTTP_PORT}/
      GITEA__service__DISABLE_REGISTRATION: "true"
    # 健康检查访问容器内 API，避免只凭进程存活误报
    healthcheck: {test: ["CMD-SHELL", "wget -qO- http://127.0.0.1:3000/api/healthz >/dev/null || exit 1"], interval: 5s, timeout: 3s, retries: 12}
    ports:
      - "127.0.0.1:${HTTP_PORT}:3000"
      - "127.0.0.1:${SSH_PORT}:2222"
    volumes:
      - ./data:/var/lib/gitea
      - ./config:/etc/gitea
YAML

# 先做语法检查再启动，端口和变量错误不会留下半启动服务
docker compose config --quiet
docker compose up -d
```

运行命令与预期输出：

```bash
chmod +x bootstrap_gitea.sh && bash bootstrap_gitea.sh
docker compose ps
curl -fsS http://127.0.0.1:3000/api/healthz
```

```text
NAME             STATUS
gitea-lab-db-1   Up (healthy)
gitea-lab-gitea-1 Up (healthy)
{"status":"pass","checkResults":[]}
```

真实报错：3000 端口被占用时出现 `Error response from daemon: Bind for 127.0.0.1:3000 failed: port is already allocated`。修法：执行 `sed -i 's/^HTTP_PORT=.*/HTTP_PORT=3100/' .env && docker compose up -d`。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
gitea-platform/
├── compose.yaml              # 仅本机回环端口，数据库不对外
├── .env.example              # 占位变量，不含真实口令
├── config/                   # app.ini，纳入一致性备份
├── data/                     # Git 仓库、附件与 LFS 对象
├── backups/                  # 带 SHA-256 清单的离线副本
├── scripts/backup-check.sh   # 备份、哈希、解包与数据库清单核验
├── scripts/restore-drill.sh  # 隔离实例恢复并比对提交哈希
└── audit/                    # 登录、令牌与管理员操作导出
```

关键增量 `backup-check.sh`：一致性打包数据库与仓库配置，并立即在临时目录校验可恢复性。

```bash
#!/usr/bin/env bash
set -euo pipefail

stamp="$(date -u +%Y%m%dT%H%M%SZ)"
dst="backups/${stamp}"
install -d -m 700 "$dst"

# 数据库使用 custom 格式，保留对象清单用于恢复前核对
docker compose exec -T db pg_dump \
  -U "${POSTGRES_USER:-gitea}" -d "${POSTGRES_DB:-gitea}" -Fc \
  > "$dst/gitea.dump"
tar -C . -czf "$dst/repos-lfs-config.tgz" data config
(cd "$dst" && sha256sum gitea.dump repos-lfs-config.tgz > SHA256SUMS)

# 不复用主库目录：先解包到独立 verify 目录并核对哈希与对象
(cd "$dst" && sha256sum -c SHA256SUMS)
install -d -m 700 "$dst/verify"
tar -xzf "$dst/repos-lfs-config.tgz" -C "$dst/verify"
docker compose exec -T db pg_restore --list < "$dst/gitea.dump" \
  > "$dst/verify/db-objects.txt"

db_objects="$(grep -c '^[0-9].*' "$dst/verify/db-objects.txt")"
repo_files="$(find "$dst/verify/data" -type f | wc -l)"
test "$db_objects" -gt 0
test "$repo_files" -gt 0
printf 'backup=%s db_objects=%s repo_files=%s archive=OK\n' \
  "$stamp" "$db_objects" "$repo_files"
```

运行及预期输出：

```bash
chmod +x scripts/backup-check.sh && bash scripts/backup-check.sh
```

```text
gitea.dump: OK
repos-lfs-config.tgz: OK
backup=20261231T080000Z db_objects=147 repo_files=28 archive=OK
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **密钥隔离**：`.env` 权限 `600` 并加入 `.gitignore`；数据库口令和 Gitea `SECRET_KEY` 由密钥平台注入，示例只写 `REPLACE_WITH_*`，备份加密后异地保存。
- **审计与追踪**：开启登录、SSH key、令牌和仓库权限审计，日志记录 `request_id`、账号、来源 IP 与动作，导出前对 SSH 公钥备注和邮箱脱敏。
- **一致性与恢复**：备份窗口暂停写入或使用快照，数据库与 Git/LFS 同时取点；恢复演练使用独立项目名和卷，核对 `git fsck`、分支 SHA 与 LFS 哈希。
- **访问安全**：注册默认关闭，管理员启用 MFA；SSH/HTTP 只绑定回环并由 TLS 反向代理暴露；令牌最小 scope，备份目录禁止 Web 读取。
- **CI 与回滚**：配置检查先跑 `docker compose config --quiet`，升级前备份并固定镜像 digest；故障时回滚旧镜像与对应数据库快照，记录 RTO/RPO。
- **验收**：①删除测试仓库后，隔离实例恢复的提交 SHA 与 LFS 对象哈希 100% 一致；②普通成员强推受保护分支被拒绝且审计日志可追到账号与 IP。
- **简历**：示例写法（按演练记录替换数值）：为 30 人部署私有 Git 平台，交付 TLS/MFA/最小权限与恢复演练，实现 RTO≤10 分钟、RPO≤1 小时。

### 附录 A：托管平台与 SVN 选型补充

- **GitHub**：公网开源生态与 Actions 最强，适合开源项目与外部协作；机密内网代码须评估数据驻留合规与企业版策略。
- **GitLab / Gitea / Forgejo**：按团队规模与运维人力在“全功能重型”与“单二进制轻型”间取舍。
- **SVN（集中式版本控制）**：目录级细粒度读写权限与线性递增版本号适合文档、美术/硬件大资产与部分历史流程，但分支合并与离线分布式协作弱于 Git。

### 附录 B：12 道折叠自测

<details><summary>1. 为什么自建 Git 平台严禁直接把管理与数据库端口暴露公网？</summary>暴露面过大极易遭扫描爆破与未修补漏洞利用；应置于内网/VPN 内，仅经配置 TLS 的反向代理受控访问。
</details>
<details><summary>2. 仅复制工作目录导入新平台会丢失什么？</summary>丢失全部提交历史、全部分支与标签、Git LFS 指针与对象关系；必须使用 `git clone --mirror` / `git push --mirror`。
</details>
<details><summary>3. 为什么不建议把个人长效 PAT 写进自动化脚本？</summary>权限过大且与人员离职强绑定；应使用最小作用域、短有效期的项目/群组令牌。
</details>
<details><summary>4. Shell Executor 运行不可信 PR 构建脚本有什么风险？</summary>攻击者可通过恶意提交在宿主机直接执行任意命令、窃取其他项目构建缓存与系统凭据；应使用非特权 Docker/K8s Executor。
</details>
<details><summary>5. GitLab CI 中保护生产凭据至少应勾选哪两项？</summary>`Protected`（仅受保护分支/标签可读）与 `Masked`（日志自动掩码脱敏），并按 `environment` 隔离。
</details>
<details><summary>6. 备份 Gitea/GitLab 为何不能只备份数据库？</summary>仓库裸文件、LFS 对象、附件及加密配置文件（如 `app.ini` 密钥）均在数据卷中，缺少任一项均无法完整还原。
</details>
<details><summary>7. 在提交大视频之后才补写 `.gitattributes` 会自动缩小仓库体积吗？</summary>不会。历史提交里已包含二进制本体；必须在备份后使用 `git lfs migrate import` 改写历史并协调重克隆。
</details>
<details><summary>8. 发现生产 API Key 被误推到仓库后的第一步是什么？</summary>立即到对应服务端吊销并轮换密钥，随后排查审计日志并清理 Git 历史。
</details>
<details><summary>9. 为什么接收 Webhook 的接口必须校验 HMAC 签名？</summary>防止攻击者伪造推送/合并事件，非法触发下游 CI 构建、发布或通知逻辑。
</details>
<details><summary>10. 离线备份为何要与生产主机分离账号与权限？</summary>防止生产主机遭入侵或勒索时，攻击者顺带删除或加密唯一备份导致无法恢复。
</details>
<details><summary>11. 接入 SSO 后为何仍需保留受控本地应急管理员？</summary>避免身份源（LDAP/OIDC）故障时全体管理员被锁在平台外无法排障；该账号需随机强口令、2FA 与双人保管。
</details>
<details><summary>12. 迁移完成后的“退役”步骤容易遗漏哪些项？</summary>容易遗漏旧平台残留 PAT、部署密钥、旧 Runner 在线状态、过期 Webhook 与只读审计归档。
</details>

### 附录 C：常见问题排查表

| 症状 | 常见根因 | 排查命令/位置 | 修复方案 |
| --- | --- | --- | --- |
| Docker 重建后仓库消失 | 数据写在匿名容器层未挂卷 | `docker inspect` 查 Mounts | 显式声明命名卷或绑定持久化宿主机目录 |
| 大文件 push 报 `413` 错误 | 反代默认请求体限制过小 | 查 Nginx 错误日志 | 调整 `client_max_body_size` 并优先启用 LFS |
| CI 提示无法拉取子模块/私有镜像 | 令牌作用域不足或未对非保护分支暴露 | 查 Job 权限与变量作用域 | 补 `read_repository` / 镜像仓读权限 |
| LFS 指针检出后仅几百字节文本 | 客户端未装 `git-lfs` 或服务端 LFS 未迁全 | 执行 `git lfs env` 与 `git lfs ls-files` | 安装并 `git lfs pull`；迁移补齐 `lfs push --all` |
| 员工离职后仍有外部拉取记录 | 漏吊销 PAT / Deploy Key / SSH 公钥 | 查平台审计日志与活跃令牌列表 | 同步纳入离职清单逐项吊销 |
| 备份恢复后用户登录或加密配置失效 | 未备份 `app.ini` / secrets 文件 | 比对还原目录与原配置项 | 将加密密钥配置纳入受控异地备份 |

#### R3 定向补强 · gitlab-bitbucket-gitea-selfhost

##### 反适用边界：什么时候不要用
- 团队只有十人、公开托管已满足数据规则时，改用官方 SaaS 比自建升级、备份、邮件和 SSO 更省总成本；自建并不自动更安全。 不要把 Runner 容器挂宿主 Docker socket 或 root 目录，能运行仓库代码的任务本来就可能被改；改用独立临时 runner、非特权用户与受控镜像。
- 仓库内 `.gitlab-ci.yml` 或 pipeline 不应能读生产密钥，环境审批与受保护分支要限制。 自托管软件升级前不能跳过官方要求的中间版本和数据库迁移，备份要包含对象、数据库与密钥，不只复制仓库目录。

##### 学习方法：用备份恢复证明运维能力
- 选一个隔离实例，创建测试用户、仓库、Issue 和一条流水线，先记录版本与配置。 假学习是界面能打开就称自建成功；应实际执行官方备份、在空白版本匹配的环境恢复，修复权限与外部 URL，再登录确认附件和提交图。 制造 Runner 离线、对象存储错误和过期令牌，观察排障路径。
- 每次升级先在克隆环境跑迁移与回滚，日志脱敏且带实例 ID；如果恢复耗时和步骤不能写成清单，就没有掌握所有权。

### 实战要点与随身工具箱

#### 一、先保代码资产和凭据，再修页面
平台异常时先停可能扩大损坏的升级/同步，保全日志与数据库快照；误删先查异地备份与审计；泄露凭据先吊销轮换再清理历史。

#### 二、自建核心是持续运维与隔离
持久卷分离数据库与仓库、TLS 反向代理、禁用公网管理端口、非特权隔离 Runner、CI 变量按环境与受保护分支收敛、定期恢复演练。

#### 三、迁移与退役闭环
迁移必用 `--mirror` 与 LFS 全量校验，跨角色抽样克隆与 CI 后切换；旧平台只读观察期满后再彻底吊销旧令牌、停用旧 Runner 并归档审计日志。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`MR`** | Merge Request | 合并请求（GitLab 里的 PR） |
| **`SaaS`** | Software as a Service | 软件即服务：按月/年订阅的云端软件 |
| **`SSO`** | Single Sign-On | 单点登录：公司内登一次，全部内部系统免重复输密码 |
| **`HTTPS`** | HTTP Secure | 加了 TLS 锁的加密网页协议，防窃听防篡改 |
| **`VPN`** | Virtual Private Network | 虚拟专用网络：在公网上拉一条加密隧道连回目标内网 |
| **`SVN`** | Apache Subversion | 集中式版本控制工具，代码统一存中央服务器 |
| **`RTO`** | Recovery Time Objective | 灾备时要求多久内恢复服务 |
| **`RPO`** | Recovery Point Objective | 灾备时最多允许丢多久的数据 |
| **`OIDC`** | OpenID Connect | 在 OAuth（第三方授权登录框架） 2.0 之上提供身份认证的现代登录协议 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`HMAC`** | Hash-based Message Authentication Code | 带共享密钥的消息防篡改签名 |


### 精通级毕业验收项目与交付标准（私有代码托管与自建：GitLab、Gitea、Forgejo、Git LFS 与权限审计（26 课 + 3 附录））

- **综合实战任务**：搭建一条包含回归用例、报告输出与失败截图/日志归档的自动化验证流程。核心检验术语：`SSH`、`PR`、`TLS`、`MR`。
- **安全与边界红线**：版本控制禁提交密钥与大临时产物，留清 README 复现步骤。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能稳定区分“真实业务缺陷”与“脆弱用例/环境抖动” | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 盲目堆一堆依赖固定 `sleep` 的脆测试，失败了没人信 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |

## 专题精修：自建 Git 协作平台的关键判据与可复现验收

### 现行基线

- 在 Ubuntu 24.04 LTS 或 Rocky Linux 9 上用受支持 GitLab CE 或轻量 Gitea/Forgejo；不再部署 EOL CentOS 7。

### 版本与高风险纠偏

- CentOS 7 已 EOL，改用 Ubuntu 24.04 LTS 或 Rocky Linux 9 与 Docker Compose。
- 严禁关闭防火墙；只按最小暴露放行 80/443/22，管理口通过 VPN 或内网。
- GitLab CE 建议至少 8 GB 内存，小团队比较 Gitea/Forgejo 的轻量方案；生产必须有 HTTPS、备份恢复演练和版本固定。

### 易混概念对照

| 易混概念 A | 易混概念 B | 核心区别 | 实战取舍 |
| :--- | :--- | :--- | :--- |
| GitLab CE | Gitea | GitLab 功能完整但资源重，Gitea/Forgejo 轻量易维护 | 用真实 CI、审计和人员规模做 POC |

### 术语核对

| 术语 | 英文全称 | 工程含义 |
| :--- | :--- | :--- |
| CE | Community Edition | GitLab 社区版 |
| Gitea | lightweight Git forge | 低资源自建代码托管平台 |
| Forgejo | community Git forge | Gitea 衍生社区分支 |
| reverse proxy | HTTPS front door | TLS 与域名转发层 |
| backup | repository and metadata copy | 可恢复的仓库与配置备份 |

### 结构、内存与执行链图解

#### 选型评估

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 选型评估                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 团队规模与并发评审需求                                                  │
│                                       ▼                                        │
│ [处理] GitLab CE 至少 8 GB 内存                                                │
│                                       ▼                                        │
│ [处理] Gitea/Forgejo 可在低资源运行                                            │
│                                       ▼                                        │
│ [输出] 按 CI、审计和插件需求选择                                               │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 系统基线

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 系统基线                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] Ubuntu 24.04 LTS 或 Rocky 9                                             │
│                                       ▼                                        │
│ [处理] 固定容器镜像版本                                                        │
│                                       ▼                                        │
│ [处理] Docker Compose 持久化卷                                                 │
│                                       ▼                                        │
│ [输出] 备份配置与密钥分离                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 网络防火墙

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 网络防火墙                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 保留 firewalld/ufw                                                      │
│                                       ▼                                        │
│ [处理] 仅放行 80/443/22                                                        │
│                                       ▼                                        │
│ [处理] 管理端口走 VPN 或内网                                                   │
│                                       ▼                                        │
│ [输出] 日志监控异常登录                                                        │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### HTTPS 入口

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ HTTPS 入口                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] DNS 指向服务                                                            │
│                                       ▼                                        │
│ [处理] 反向代理终止 TLS                                                        │
│                                       ▼                                        │
│ [处理] 证书自动续期                                                            │
│                                       ▼                                        │
│ [输出] 转发安全头与真实客户端地址                                              │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 认证与协作

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 认证与协作                                                                     │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 禁用公开注册或审批                                                      │
│                                       ▼                                        │
│ [处理] MFA/SSO 保护维护者                                                      │
│                                       ▼                                        │
│ [处理] 保护分支与评审规则                                                      │
│                                       ▼                                        │
│ [输出] 审计与备份定期演练                                                      │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 备份恢复

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 备份恢复                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 数据库一致导出                                                          │
│                                       ▼                                        │
│ [处理] 仓库和附件对象备份                                                      │
│                                       ▼                                        │
│ [处理] 配置与密钥加密备份                                                      │
│                                       ▼                                        │
│ [输出] 隔离环境定期恢复验收                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 容量规划

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 容量规划                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 评估仓库对象与 CI 并发                                                  │
│                                       ▼                                        │
│ [处理] 监控内存、磁盘、队列                                                    │
│                                       ▼                                        │
│ [处理] 保留清理策略                                                            │
│                                       ▼                                        │
│ [输出] 增长前扩容存储                                                          │
└────────────────────────────────────────────────────────────────────────────────┘
```

#### 故障排查

```text
┌────────────────────────────────────────────────────────────────────────────────┐
│ 故障排查                                                                       │
├────────────────────────────────────────────────────────────────────────────────┤
│ [触发] 检查容器与反向代理日志                                                  │
│                                       ▼                                        │
│ [处理] 核对磁盘和数据库连接                                                    │
│                                       ▼                                        │
│ [处理] 确认证书与 DNS                                                          │
│                                       ▼                                        │
│ [输出] 回滚到已验证镜像版本                                                    │
└────────────────────────────────────────────────────────────────────────────────┘
```

### 真实报错与修复

- **502 Bad Gateway**：检查反向代理到应用端口、容器健康与内存，先读日志再重启。
- **Repository has been deleted**：先验证备份与挂载卷，禁止在无备份时重建数据目录。

> [!WARNING]
> **安全与合规边界**：平台只对内网或受保护域名开放；保留防火墙，最小权限、MFA、TLS、备份和审计，禁止提交真实凭据。
