# CI/CD 自动化流水线与 Ansible 配置管理：GitHub Actions / GitLab CI / 安全发布


> **官方直链**（适配基线：`GitHub Actions · GitLab CI · Ansible Core` · 核验 `2026-12`）：[GitHub Actions 文档](https://docs.github.com/en/actions) · [GitLab CI/CD 文档](https://docs.gitlab.com/ee/ci/) · [Ansible 官方文档](https://docs.ansible.com/) · [Actionlint 校验器](https://github.com/rhysd/actionlint)
> *安全红线：**绝对禁止**在 CI 日志里 `echo $SECRET`；使用 **最小 `permissions`**、固定第三方 Action 的 **commit SHA**（防供应链投毒），云端部署优先走 **OIDC 短期令牌** 而非永久 AK/SK！*

## 阶段一：CI/CD 与安全流水线（第 1–10 课）

### 第 1 课 `【核心必学】` 告别手工 SSH 上传 Jar/Dist 打包！CI vs CD vs Continuous Deployment

早年小团队上线像一场行为艺术：开发在自己笔记本电脑 `npm run build` / `mvn package`，打开 FTP 把包拖进生产机，手敲 `kill -9` 再重启——结果“在我电脑明明能跑”，线上却缺了个环境变量直接崩盘。**CI/CD** 就是把发布变成**无人值守的标准化汽车装配线**：
- **CI（持续集成）**：每次提交代码自动在干净虚拟机里拉代码、跑 Lint、跑单测、打制品包，早发现早报错；
- **CD（持续交付, Continuous Delivery）**：制品通过门禁后随时就绪，上生产前留一个**人工点按钮审批**的保险闸；
- **Continuous Deployment（持续部署）**：连最后那一下人工按钮都省掉，绿灯全过自动灰度上生产（适合自动化测试覆盖极高的团队）。

```text
git push / PR ──▶ [CI: Lint + 单测 + 构建镜像 + 漏洞扫描] ──▶ [Staging 自动部署] ──▶ (人工审批) ──▶ [Prod 灰度发布]
```

> **生产避坑**：不要在开发者本机打包上传生产环境。**所有线上制品必须且只能由干净、可审计的 CI 流水线从 Git 指定 Commit 构建产出**，避免本地未提交代码混入线上。

| 环节 | 核心目标 | 常用工具 | 安全/合规红线 |
| :--- | :--- | :--- | :--- |
| **CI 持续集成** | Lint、单测、构建、静态扫描 | GitHub Actions / GitLab CI / `actionlint` | 最小 `permissions`、第三方 Action 锁 commit SHA |
| **制品与镜像** | 构建一次、多环境复用 | Docker / GHCR / Harbor / Cosign | 禁把密钥打入镜像层、导出 SBOM |
| **CD 交付/部署** | 可回滚灰度上生产 | Ansible / Argo CD / SSH（受限私钥） | 优先 OIDC 短期令牌，禁日志打印 `$SECRET` |
| **回滚与审计** | 分钟级切回上一稳定版本 | 标签镜像 / 蓝绿 / 金丝雀 | 每次发布保留 commit SHA、审批人与健康探针记录 |

#### CI/CD 流水线与配置管理架构全景

```text
Git Push / PR ──► CI (Lint → 单测 → 构建 → 镜像扫描) ──► 制品库 (Registry/Artifacts)
                                                            │
                                                            ▼
回滚机制 ◄── 健康检查与监控 ◄── CD (Ansible / SSH / K8s 灰度发布)
```


> **主流开发工具 / IDE**：推荐使用 **VS Code（Remote-SSH / YAML / Docker / Git 扩展）** 或 **JetBrains 系列 IDE**，**勿用系统记事本编写代码与配置**。

### 第 2 课 `【核心必学】` 一键生成：你的项目标准 GitHub Actions YAML

- 从零手搓 GitHub Actions YAML 经常在缩进、权限声明、缓存键和并发控制上踩坑。 一份拿得出手的生产级流水线至少包含 4 块骨架：**触发条件 `on`、最小令牌权限 `permissions`、并发防覆盖 `concurrency`、以及带依赖缓存的检查/构建 `jobs`**。
- 直接用下面交互生成器选择你的语言栈与发布目标，一键生成可直接落库 `.github/workflows/ci.yml` 的安全模板：

<!-- WIDGET:cicd_pipeline_builder -->

```bash
# 推送到 GitHub 前，强烈建议本地用 actionlint 一秒揪出 YAML 语法与表达式隐患
actionlint .github/workflows/ci.yml
```

> **生产避坑**：不要把 CI 调试变成“改一行 YAML → `git push` → 干等 3 分钟报错 → 再 push 20 个 `fix ci` commit”！本地装好 `actionlint` 做静态语法校验，复杂步骤用 `act` 在本机 Docker 先跑一遍再推。
### 第 3 课 `【核心必学】` Workflow 四大概念：`on` 触发、`jobs`、`steps`、Runner 环境

- 把 GitHub Actions 想象成一个全自动中央厨房：**`Workflow`** 是整套菜单文件（放在 `.github/workflows/*.yml`）；**`on`** 是点单铃（何时启动，如开 PR、合入 `main`、每天凌晨定时 `cron`）；**`jobs`** 是并行炒菜的几个灶台（如 `lint`、`test`、`build` 默认并发执行，用 `needs:` 指定先后依赖）；**`steps`** 是单个灶台里按顺序执行的切菜、下锅、装盘动作；而真正干活的厨师加灶台机器，就是 **`Runner`**（GitHub 免费托管的一次性干净 Ubuntu/macOS/Windows 虚拟机，跑完即销毁）。

```yaml
name: CI Pipeline
on:
  pull_request: { branches: [main] }
  push:         { branches: [main] }

permissions:
  contents: read  # 最小权限原则：默认只读代码，绝不给 write-all

jobs:
  verify:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - run: echo "当前干净 Runner 系统：$(uname -a)"
```

> **生产避坑**：同一个 Workflow 里不同 `jobs` 默认跑在**完全隔离的不同虚拟机**里！你在 `job1` 里 `npm run build` 生成的 `dist/` 文件夹，到了 `job2` 里压根不存在，必须通过 `actions/upload-artifact` 与 `download-artifact` 显式传递，或推送到镜像仓库。
### 第 4 课 `【核心必学】` PR 质量门禁：Lint + 单元测试 + 类型检查 + 安全扫描（不过不许合）

- 光有 CI 流水线但允许红灯强行合并代码，就像在小区装了门禁却把栏杆拆了——形同虚设！
- 工程团队第一道硬护栏就是**分支保护规则（Branch Protection / Rulesets）+ 必过状态检查（Required Status Checks）**：开发者提 Pull Request 后，自动触发代码风格 Lint、静态类型检查（`tsc` / `mypy`）、单元测试与依赖安全审计，**只要有一项飘红，GitHub 直接把 `Merge` 按钮锁死成灰色**，连技术总监都不能绕过。

```yaml
jobs:
  quality-gate:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: actions/setup-node@39370e3970a6d050c480ffad7ff0ed4d3fdee5af # v4.1.0
        with: { node-version: '22', cache: 'npm' }
      - run: npm ci                 # 严格按 lockfile 装包，绝不用 npm install 飘版本
      - run: npm run lint
      - run: npm run typecheck
      - run: npm test -- --ci
```

> **生产避坑**：CI 里装 Node 依赖一律用 **`npm ci`**（Python 用 `uv sync --frozen` / `pip install --require-hashes`，Go 用 `go test -mod=readonly`），绝不直接跑会暗自升级小版本的 `npm install`，保证每次构建 100% 可复现。
### 第 5 课 `【核心必学】` 依赖缓存（Cache）与并发取消（`concurrency` 防旧构建覆盖新发布）

- 每次提 PR 都要重新从公网下载 800MB 的 `node_modules` 或 Maven 仓库，流水线跑 10 分钟让人抓狂；更吓人的是你连续 `git push` 两次，**旧的慢构建后跑完，反手把新代码部署给覆盖回滚了**！
- 两招立解：第一，用 **`actions/cache`**（或 `setup-node`/`setup-python` 内置 `cache:`）按 `package-lock.json` 的哈希缓存依赖目录，构建耗时直接从 8 分钟砍到 1 分钟；第二，加上 **`concurrency`** 并发锁，同一个 PR 推新提交自动取消旧流水线，而 `main` 分支发布则设 `cancel-in-progress: false` 严格排队防中断部署。

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  # PR 推新提交立刻掐死旧跑任务省钱提速；主干发布排队不中途掐断
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

> **生产避坑**：缓存不是持久化数据库（7 天不命中或总配额超 10GB 会被自动清理），脚本必须能容忍缓存未命中；且**绝对不要在 Cache 里存任何包含密钥或私有凭证的目录**，因为同仓库任意分支都能读取缓存。
### 第 6 课 `【核心必学】` 供应链安全：固定 Action SHA、防 `pull_request_target` 提权、Trivy 镜像漏洞扫

- CI 流水线手里攥着发布密钥和代码仓库写权限，是黑客眼里最肥的肉！ 2025 年知名的 `tj-actions` 供应链投毒事件就是黑客篡改了第三方 Action 的 `@v4` 标签，一夜之间把数万家企业的 CI Secrets 全打进了公开日志。
- 防守三板斧：**① 所有第三方 `uses:` 必须钉死 40 位不可变 Commit SHA**（注释里写版本号方便人读）；**② 极度警惕 `pull_request_target`**——它带着主库 Secrets 运行，如果顺手 checkout 了外部 Fork 的不可信 PR 代码再执行 `npm test`，黑客一行脚本就能偷光所有密钥；**③ 用 `Trivy`** 扫描容器镜像高危漏洞，有 `CRITICAL` CVE 直接阻断发布。

```yaml
- name: Trivy 镜像安全漏洞门禁扫描
  uses: aquasecurity/trivy-action@57a97c7e7821a5776cebc9bb87c984fa69cba8f1 # 0.28.0
  with:
    image-ref: 'ghcr.io/myorg/api:${{ github.sha }}'
    severity: 'CRITICAL,HIGH'
    exit-code: '1'   # 发现高危漏洞立刻打红流水线阻止上线
    ignore-unfixed: true
```

> **生产避坑**：别忘了给 `dependabot.yml` 加上 `package-ecosystem: "github-actions"`，Dependabot 会自动帮你把钉死 SHA 的第三方 Action 升级提 PR，安全与省心两不误。
### 第 7 课 `【核心必学】` OIDC 无密钥登录云厂商（AWS/阿里云/GCP），彻底淘汰长期硬编码 AK/SK。

- 传统部署把云厂商的永久 `ACCESS_KEY_ID` 和 `SECRET_ACCESS_KEY` 塞进 GitHub Secrets，就像把家门万能钥匙刻成铁片到处放——一旦泄露或员工离职忘了轮换，黑客能拿这把永久钥匙在你的云账号里偷挖比特币刷爆百万账单！
- 现代云原生标配是 **OIDC（OpenID Connect）联合身份认证**：运行流水线时，GitHub 实时签发一张**只活 15 分钟、且精确限定“仅允许 `myorg/myrepo` 的 `main` 分支”**的加密 JWT（自带签名的电子通行证令牌） 临时通行证，云厂商核验签名后发一个短期 STS Token，任务一结束立刻作废，**仓库里连一把永久云密钥都不存！**

```yaml
permissions:
  id-token: write   # 声明允许向 GitHub OIDC 提供方申请短期身份令牌
  contents: read

steps:
  - name: OIDC 无密钥获取 AWS 临时凭证
    uses: aws-actions/configure-aws-credentials@e3dd6a429d7300a6a4c196c26e071d42e0343502 # v4.0.2
    with:
      role-to-assume: arn:aws:iam::123456789012:role/github-deploy-prod
      aws-region: ap-southeast-1
```

> **生产避坑**：在云厂商 IAM 配置 OIDC 信任策略（Trust Policy）时，**必须把 `sub` 条件精确写死到仓库名甚至具体分支/环境**（如 `repo:myorg/api:environment:production`）！如果错写成通配符 `repo:myorg/*:*`，仓库里任何测试分支都能拿到生产云权限。
### 第 8 课 `【核心必学】` 多阶段 Docker 构建与镜像不可变 Tag（用 Git SHA，别只用 `:latest`）

- 把源码、编译器、Maven/Go SDK 全打进线上 Docker 镜像，动辄 1.2GB 不仅推送龟速，镜像里还自带 `curl`/`gcc` 给黑客留满作案工具。
- 用 **Multi-stage Build（多阶段构建）**，第一阶段装全套编译工具编出二进制或静态产物，第二阶段只把最终产物拷进 20MB 的精简 `distroless` 或 `alpine` 运行底座，体积立瘦 95%！

推送镜像标签时，**死守不可变原则**：永远用 **`git sha`（如 `sha-a1b2c3d`）或完整镜像 `digest`** 作为部署凭据，绝不拿随时会被覆盖的 `:latest` 上生产。

```dockerfile
# Stage 1: 完整编译环境
FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: 极简非 root 生产运行环境
FROM node:22-alpine
WORKDIR /app
USER node
COPY --from=builder --chown=node:node /app/dist ./dist
COPY --from=builder --chown=node:node /app/node_modules ./node_modules
CMD ["node", "dist/main.js"]
```

> **生产避坑**：生产容器务必加上 **`USER nonroot`**（如 `USER node`），切忌默认以 `root` 身份跑业务进程；一旦应用出现远程代码执行漏洞，非 root 容器能极大限制攻击者容器逃逸半径。
### 第 9 课 `【核心必学】` 环境审批保护（Staging 自动上，Prod 需人工点 Approve）

- 代码合入 `main` 分支后，理想节奏是：**自动丝滑部署到 Staging（预发环境）** 供测试和产品点验，但**进军 Production（生产环境）前必须踩一脚刹车**——停在流水线门口发通知给值班负责人，确认非大促高峰、监控绿灯后，点击 **Review deployments → Approve** 才真正释放生产发布密钥。

在 GitHub 仓库 `Settings → Environments` 里建好 `staging` 和 `production` 两个环境，把生产密钥只绑在 `production` 环境里并勾选 `Required reviewers`，审批通过前流水线压根摸不到生产凭证。

```yaml
jobs:
  deploy-staging:
    runs-on: ubuntu-24.04
    environment: staging
    steps:
      - run: ./scripts/deploy.sh staging "${{ github.sha }}"

  deploy-prod:
    needs: deploy-staging
    runs-on: ubuntu-24.04
    environment: production   # 触发人工审批门禁 + 自动解锁 production 专属 Secrets
    steps:
      - run: ./scripts/deploy.sh prod "${{ github.sha }}"
```


> **生产避坑**：给 `production` 环境顺手勾选 **`Deployment branches: Selected branches (main)`**，防止有人建了个野分支直接触发生产审批甚至误操作发上线上。

### 第 10 课 `【核心必学】` GitLab CI（`.gitlab-ci.yml`）对照与私有 Runner 隔离

国内绝大多数企业内网代码托管在自建 **GitLab** 上，其内置的 **GitLab CI/CD** 逻辑与 GitHub Actions 异曲同工：根目录放一份 `.gitlab-ci.yml`，通过 `stages` 划分阶段，通过 **`tags:`** 把任务路由到指定机房的私有 **GitLab Runner**（执行器）。

私有 Runner 最大的价值在于能直接打通内网私有数据库、私服镜像库和堡垒机网络；但同时也是内网安全的重灾区，必须严格做到**“生产发布 Runner 与日常测试 Runner 物理隔离”**，且启用 `Protected Runners` 只允许受保护分支调度生产机。

```yaml
stages: [test, build, deploy]

unit_test:
  stage: test
  image: python:3.12-slim
  tags: [ci-shared-docker]
  script:
    - pip install -r requirements.txt
    - pytest -q

deploy_prod:
  stage: deploy
  tags: [prod-protected-runner]   # 仅受保护分支可调度的隔离发布机
  rules:
    - if: '$CI_COMMIT_BRANCH == "main"'
      when: manual                # 生产发布显式人工触发
  script:
    - ./scripts/rollout.sh "$CI_COMMIT_SHORT_SHA"
```


> **生产避坑**：自建 GitLab Runner 尽量选 **`docker` 或 `kubernetes` Executor**（每次任务起干净新容器、用完销毁），少用 `shell` Executor——否则多个项目的临时文件、全局环境变量会在宿主机里互相污染打架。

## 阶段二：Ansible 批量服务器幂等自动化（第 11–18 课）

### 第 11 课 `【核心必学】` 为什么配 10 台服务器别再挨台 SSH 敲命令？Ansible 免 Agent SSH 哲学

- 管理 2 台服务器，手动 SSH 上去 `apt install nginx` 改配置还能忍；管到 10 台、50 台服务器，手工逐台敲命令早晚酿成**“雪花服务器（Snowflake Server）”**惨剧——3 号机漏改了 Nginx 超时时间，7 号机忘了配防火墙，出故障查到天亮！
- **Ansible** 为什么能秒杀老牌 Puppet/Chef 成为事实标准？

因为它走的是极简 **Agentless（免客户端）哲学**：被管服务器一台都不用装任何守护进程，只要能 **SSH 连通 + 有 Python**，你在本机或跳板机一条命令就能把标准配置并行下发到 100 台服务器，清清爽爽！

```bash
# 无需写剧本，一行 ad-hoc 命令瞬间探测 web 分组 20 台服务器连通性与磁盘余量
ansible web -i inventory.ini -m ping
ansible web -i inventory.ini -m shell -a "df -h / | tail -n 1"
```


> **生产避坑**：跑批量命令前务必先配置 SSH 公钥免密登录（`ssh-copy-id`），别在命令里传 `-k` 密码交互；大规模节点（50+ 台）记得在 `ansible.cfg` 开启 **`pipelining = True`** 并调大 `forks = 20`，执行速度立翻 3 倍。

### 第 12 课 `【核心必学】` 核心灵魂：幂等性（Idempotency）——连跑 10 次结果一模一样。

- 新手写 Bash 脚本自动化改服务器最常翻车的一幕：`echo "worker_processes auto;" >> /etc/nginx/nginx.conf`——跑第 1 次完美，手滑跑第 2 次文件里被追加了两行重复配置，Nginx 直接报错起不来！
- **幂等性（Idempotency）**好比家里的**空调恒温设定 26°C**：屋里现在 32°C，按一下开制冷降到 26°C；屋里本来就是 26°C，再连按 10 次它纹丝不动！

Ansible 内置模块都是**声明式描述“期望的最终状态”**：你连跑 10 遍 Playbook，第 1 遍显示黄色 `changed=3`，后面 9 遍全绿 `ok=3, changed=0`，这才是随时敢在生产反复执行的安心底气。

```yaml
# ✅ 幂等写法：用 lineinfile 确保该配置行存在且唯一，跑 100 遍也绝不重复追加
- name: 禁止 SSH root 密码登录
  ansible.builtin.lineinfile:
    path: /etc/ssh/sshd_config
    regexp: '^#?PermitRootLogin'
    line: 'PermitRootLogin no'
    validate: 'sshd -t -f %s'   # 写入前自动做语法校验，防把 SSH 改挂锁死在门外！
```

> **生产避坑**：能用 Ansible 内置声明式模块（`apt`、`copy`、`template`、`file`、`lineinfile`、`service`）就**坚决别用 `shell` / `command` 模块**！实在必须跑 `shell` 命令时，一定要配上 `creates:` 参数或 `changed_when:` 条件维持幂等。
### 第 13 课 `【核心必学】` `Inventory` 清单（prod/staging 分组）与 `Playbook` 最小样板

- Ansible 工作靠一文一武两张图纸：**`Inventory`（资产清单）** 管“对哪些机器干活”，把服务器按环境（staging/prod）和角色（web/db）分组，并可挂载分组变量；**`Playbook`（剧本）** 管“具体干什么活”，用一眼就能看懂的 YAML 串联任务，连非运维的后端开发都能 5 分钟读懂当成活文档。

```ini
# inventories/prod/hosts.ini（生产清单与测试清单严格分文件存放！）
[web]
web-01 ansible_host=10.0.2.11
web-02 ansible_host=10.0.2.12

[web:vars]
ansible_user=ops
nginx_worker_connections=4096
```


```yaml
# site.yml
- name: 配置 Nginx 并确保运行
  hosts: web
  become: true
  tasks:
    - name: 安装 nginx
      ansible.builtin.apt: { name: nginx, state: present, update_cache: true }
    - name: 启动并开机自启
      ansible.builtin.service: { name: nginx, state: started, enabled: true }
```


> **生产避坑**：**不要把 `staging` 和 `prod` 的服务器混写在同一个默认 `hosts.ini` 里！** 分目录存放（`inventories/staging` vs `inventories/prod`）并在 `ansible.cfg` 中不设默认 inventory，强迫每次执行显式传 `-i inventories/prod/hosts.ini`，彻底防手滑把测试剧本打到生产机。

### 第 14 课 `【核心必学】` Roles 目录分层、Jinja2 模板与 Handlers（仅配置变化时 reload Nginx）

- 当剧本涨到几百行，全塞进一个 `site.yml` 根本没法复用维护。 Ansible 提供了像搭乐高一样的 **`Roles` 标准目录分层**（`tasks/` 放动作、`templates/` 放动态 Jinja2 模板、`handlers/` 放触发器、`defaults/` 放默认变量）。
- 其中最惊艳的设计是 **`Handlers` + `notify`**：修改 `nginx.conf.j2` 模板时绑定 `notify: Reload Nginx`，**只有当配置文件真正发生字节变更（`changed`）时，才在任务末尾平滑重载一次 Nginx**；如果配置没变，连 reload 都不触发，对线上流量零扰动。

```yaml
# roles/nginx/tasks/main.yml
- name: 渲染 Nginx 虚拟主机配置
  ansible.builtin.template:
    src: vhost.conf.j2
    dest: /etc/nginx/conf.d/app.conf
    mode: '0644'
    validate: 'nginx -t -c /etc/nginx/nginx.conf'
  notify: Reload Nginx

# roles/nginx/handlers/main.yml
- name: Reload Nginx
  ansible.builtin.service:
    name: nginx
    state: reloaded   # 平滑重载不中断现有长连接，切忌动不动 restart
```

> **生产避坑**：如果模板配置改错了导致后续任务报错退出，已触发的 Handler 默认不会跑；且给核心服务（Nginx / SSHD / Sudoers）下发模板时，**永远加上 `validate:` 参数**，让目标机先验语法通过再覆盖旧文件。
### 第 15 课 `【核心必学】` `Ansible Vault` 加密敏感变量（密文才能安心进 Git）

- 用 Ansible 管数据库密码、TLS 私钥和第三方 API Token 时，把明文写进 `group_vars/prod/vars.yml` 直接推 Git 仓库，无异于把银行卡密码贴在公司大厅公告栏！
- **`Ansible Vault`** 内置 AES-256 强加密，既可以把整份敏感变量文件锁成一堆安全密文（`$ANSIBLE_VAULT;1.1;AES256`）安心提交到 Git 做版本审计，也能只加密单条字段（`encrypt_string`），保留键名清晰可读、方便 Git Diff 评审。

```bash
# 方式一：加密单个密码字符串，直接贴进普通 YAML 变量文件里（最推荐，Git Diff 清晰！）
ansible-vault encrypt_string 'SuperS3cretDbPass!' --name 'db_password'

# 方式二：创建/编辑整份加密变量文件
ansible-vault create inventories/prod/group_vars/all/vault.yml

# 执行剧本时通过只读密码文件解密（密码文件放在 CI Secret 或本机安全目录，绝不入 Git！）
ansible-playbook -i inventories/prod/hosts.ini site.yml --vault-password-file ~/.vault_pass
```

> **生产避坑**：在 `.gitignore` 里第一行就拉黑 `*vault_pass*` 与 `*.pem`；同时在 Playbook 中打印或使用敏感变量的任务上必须加上 **`no_log: true`**，防止密码以明文泄露到 CI 或审计终端日志里。
### 第 16 课 `【核心必学】` 先演习再真改：`--check --diff` 干跑预览。

- 直接对 30 台线上服务器盲敲 `ansible-playbook site.yml` 就像蒙着眼睛动手术——万一某个变量名拼错把 `/etc/nginx/nginx.conf` 渲染空了怎么办？
- 老运维动生产前必念的一句保命咒语就是 **`--check --diff`**（干跑模拟 + 逐行差异预览）：Ansible 会连上所有机器真实计算变量与模板，**用红绿 Diff 精确展示“如果真跑，哪台机的哪几行会被改成什么样”，但绝不落盘修改一个字节！** 肉眼核对全符合预期，再去掉 `--check` 正式落子。

```bash
# 先在生产机器上安全“干跑演习”，逐行审查配置改动
ansible-playbook -i inventories/prod/hosts.ini site.yml --check --diff

# 还可以配合 --limit 先只拿 1 台灰度金丝雀机试水，确认无误再推全量
ansible-playbook -i inventories/prod/hosts.ini site.yml --limit web-01
```

> **生产避坑**：`--check` 模式下如果前面的任务（如新建配置文件）没真执行，依赖该文件存在的后续 `shell` 任务可能会假报错；给纯只读探测任务加上 `check_mode: false` 即可让干跑链路丝滑贯通。
### 第 17 课 `【核心必学】` 分批滚动更新（`serial: 2`）与失败自动回滚

- Ansible 默认是把所有目标服务器**同时并发开改**的！ 如果你要升级 10 台后端 Web 节点上的服务，10 台同时停机重启，用户立刻迎来 10 秒全站 502 崩溃！
- 只要在 Playbook 顶部加上 **`serial: 2`**（或按比例先灰 1 台再每批 25%：`serial: [1, "25%"]`）配合 **`max_fail_percentage: 0`**，Ansible 就会像走梯队一样：先摘下 1 台流量 → 升级 → 调本地健康检查确认 200 OK → 挂回流量，再动下一批；**只要金丝雀第 1 台健康检查失败，整套流水线立刻刹车止损**，保护剩下 9 台安然无恙。

```yaml
- name: 零停机分批滚动更新 API 服务
  hosts: web
  become: true
  serial: [1, "25%"]         # 先拿 1 台金丝雀试水，成功后再每批滚 25%
  max_fail_percentage: 0     # 任何一台翻车立刻全停，绝不扩大爆炸面
  tasks:
    - name: 切到新版本软链并重启服务
      ansible.builtin.file:
        src: "/opt/releases/{{ app_sha }}"
        dest: /opt/app/current
        state: link
      notify: Restart App
    - name: 强制立刻执行重启后再做健康探测
      ansible.builtin.meta: flush_handlers
    - name: 健康检查接口返回 200 才放行下一批
      ansible.builtin.uri:
        url: "http://127.0.0.1:8080/healthz"
        status_code: 200
      retries: 10
      delay: 3
```

> **生产避坑**：滚动发布时记得在 `block: ... rescue: ...` 里写好 `rescue` 自动回滚段（把软链切回 `prev_sha` 并重启），实现异常秒级自愈，不留残血节点在线上。
### 第 18 课 `【核心必学】` Terraform（建云资源）+ Ansible（配机内软件）+ Docker/K8s（跑业务）分工图

初学者最容易把基础设施工具链拧成一锅粥：“我都学了 Terraform 还要 Ansible 干嘛？都用了 Docker 还要 Ansible 干嘛？”三者分工明确，像盖房子装修入住的三支专业施工队：
- **Terraform（土木工程队）**：用声明式 HCL 代码向 AWS/阿里云“盖房子”——开 VPC 网络、买云服务器（EC2/ECS）、买 RDS 数据库、配负载均衡和 DNS；
- **Ansible（水电精装队）**：进到刚买好的 Linux 机器里面做系统初始化——加固 SSH 安全、挂磁盘、装 Docker/监控 Agent、配置自建中间件或传统虚拟机软件；
- **Docker / Kubernetes（家具与物业）**：负责把业务代码打成标准不可变镜像，做弹性扩缩容、服务发现与秒级滚动发布。

```text
[Terraform] 建 VPC / 机器 / RDS / LB
      │  (输出机器 IP 清单)
      ▼
[Ansible]   加固 OS / 装 Docker & Node Exporter / 配宿主机基础环境
      │
      ▼
[GitHub Actions / GitLab CI] ──构建镜像──▶ [Docker / K8s] 零停机运行与灰度发布业务
```


> **生产避坑**：**切忌用工具干不擅长的跨界活！** 别拿 Ansible 去管理几百个云 VPC 和安全组（没有状态文件，删资源极难追踪），也别硬拿 Terraform 的 `remote-exec` SSH 塞几百行 Shell 去配机内软件，各司其职才最优雅。

## 阶段三：发布回滚与工程规范（第 19–24 课）

### 第 19 课 `【核心必学】` 发布回滚 3 分钟演练（代码可逆 ≠ 数据库迁移可逆！先做 Expand-Contract）

- 上线新版本 2 分钟后报错率飙升，所有人第一反应是“赶紧回滚上一版镜像！ ”代码切回旧镜像只要 30 秒，但**如果你刚才上线顺手跑了 `ALTER TABLE users DROP COLUMN phone;` 或改了列名，旧代码一回滚立刻全站炸穿**！
- 数据库变更必须遵守大厂铁律——**Expand-Contract（扩张-迁移-收缩）三步法**：① **先扩张**：新版本只加新列、兼容读写新旧两列（此时回滚旧代码毫无压力）；② **数据双写与回填**：后台把历史数据刷齐到新列；③ **下个版本再收缩**：确认稳定几天绝不再回滚后，才在独立迁移里删掉老列。

```sql
-- ❌ 危险一次性改名（上线即断绝回滚退路）
-- ALTER TABLE orders RENAME COLUMN price TO price_cents;

-- ✅ Expand-Contract 第 1 步（完全向前向后兼容，30 秒随时无损回滚）
ALTER TABLE orders ADD COLUMN price_cents BIGINT NULL;
-- 应用代码同时写入 price 和 price_cents，读取时优先读 price_cents 兜底读 price
```

> **生产避坑**：**从未演练过的回滚方案 = 假的回滚方案！** 每季度挑一个 Staging 甚至低峰期生产灰度节点，实测走一遍“一键切回上一版不可变 Git SHA 镜像 + 校验健康灯”，把回滚操作时间压进 3 分钟内。
### 第 20 课 `【核心必学】` 语义化版本、Changelog 自动生成与制品留痕

- 发版记录全靠微信群里吼一句“昨晚我好像上了个修复补丁”，两周后查线上 Bug 谁也说不清当时跑的到底是哪行代码。
- 规范化发布离不开三件套：**① 语义化版本（SemVer `MAJOR.MINOR.PATCH`）**——破坏性升级加主版本、兼容新功能加次版本、修 Bug 加修订号；**② 约定式提交（Conventional Commits：`feat:` / `fix:` / `chore:`）**，配合 `release-please` 或 `semantic-release` 自动算版本号并生成清晰 Changelog；**③ 制品注入元信息**，在构建时把 Git SHA 与构建时间打进接口 `/version` 响应，线上跑的什么代码一查便知。

```yaml
# GitHub Actions 自动按 Conventional Commits 维护 Release PR 与 Changelog
- uses: googleapis/release-please-action@a42211d3c9f58f42f773d2772255b7016060b100 # v4.1.3
  with:
    release-type: node
```

```bash
# 构建二进制/镜像时注入 Git SHA，线上随时 curl /healthz 核验真实版本
go build -ldflags "-X main.GitSHA=$(git rev-parse --short HEAD)" -o app ./cmd/server
```

> **生产避坑**：切忌在 CI 流水线跑完后把源码再打一份新的编译包上生产！遵循 **“Build Once, Deploy Anywhere（一次构建，多环境晋级）”**：Staging 验过的是哪份带 SHA 签名的不可变镜像，原封不动拿同一个 Digest 推去 Production，只通过环境变量切换配置。
### 第 21 课 `【核心必学】` Secret Scanning（防不小心把 `.env` 提交 GitHub）

- 把 OpenAI Key、AWS 密钥或数据库密码连同 `.env` 一把 `git add .` 推上了公开甚至私有 Git 仓库，哪怕你 10 秒后赶紧删掉再推一个新 commit，**旧密钥依然永久躺在 Git 历史记录里**（公网扫描机器人平均 **30 秒内**就能抓走公开仓库里的 AK/SK）！
- 必须建立**“本地拦截 + 远端门禁”双道安检**：本地装 `gitleaks` 配进 `pre-commit` 钩子，提交瞬间发现疑似密钥直接拦在电脑里；同时在 GitHub 仓库开启 **Secret Scanning + Push Protection**，远端再守最后一道闸。

```yaml
# .github/workflows/secret-scan.yml（PR 增量扫描疑似硬编码密钥）
- name: 扫描代码与提交历史是否泄露密钥
  uses: gitleaks/gitleaks-action@cb7149b3d5709739941625060208021a50681833 # v2.3.7
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

> **生产避坑**：万一真的手滑把生产密钥推上了远端仓库，**第一件事绝对不是先去研究怎么 `git filter-repo` 洗历史，而是立刻、马上在云厂商控制台吊销并轮换该密钥！** 只要推送出过一秒，就默认该密钥已经暴露。
### 第 22 课 `【核心必学】` Monorepo 增量只构建变更子项目（路径过滤 `paths:`）

- 公司把前端 Web、后台 Admin、支付服务、订单服务全放进一个 **Monorepo（大单体仓库）** 方便共用类型和原子提交，但很快迎来噩梦：前端改了一个按钮颜色，结果把 12 个后端微服务全重新跑了一遍编译和 20 分钟单测！
- 破解办法是按目录做**增量变更过滤**：简单场景直接用 GitHub Actions 原生的 **`on.push.paths`** 给各子服务拆独立 Workflow；复杂依赖图则用 `dorny/paths-filter` 或 Turborepo / Nx 只跑真正受本次改动的模块。

```yaml
# .github/workflows/svc-order.yml（仅当订单服务或公共库变动时才触发！）
name: Order Service CI
on:
  pull_request:
    paths:
      - 'services/order/**'
      - 'libs/shared-proto/**'
      - '.github/workflows/svc-order.yml'
```

> **生产避坑**：如果某个加了 `paths:` 过滤的 Workflow 同时被设成了分支保护的 **Required Status Check（必过门禁）**，修改无关目录时该 Workflow 根本不触发，会导致 PR 永远卡死在 `Expected — Waiting for status`！此时应保留一个总控 Workflow，内部用 `paths-filter` 动态跳过子步骤，确保总门禁始终返回绿灯。
### 第 23 课 `【核心必学】` CI 构建提速 5 招（矩阵并行/层缓存/只跑受影响测试）

- 研发幸福感的大敌就是“改两行代码，等 CI 跑 25 分钟”。
- 实战压榨 CI 速度的 5 把快刀，用完通常直接提速 3–5 倍：① **拆分独立 Job 并行跑**（Lint、单测、安全扫描同时起跑，总耗时取最慢那个而非相加）；② **测试分片矩阵（Matrix Sharding）**，把 2,000 条耗时单测切给 4 台 Runner 并发跑；③ **开启 Docker Buildx 远端层缓存**（`cache-from: type=gha`），只重编变动的代码层；④ **Dockerfile 排好序**，把很少变的 `package.json` 放前面，天天变的源码放最后；⑤ **依赖全走缓存**，绝不每次公网冷下载。

```yaml
- name: 利用 GitHub Actions 原生缓存极速构建并推送 Docker 镜像
  uses: docker/build-push-action@4f58ea79222b3b9dc2c8bbdd6debcef730109a75 # v6.9.0
  with:
    context: .
    push: true
    tags: ghcr.io/${{ github.repository }}:sha-${{ github.sha }}
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

> **生产避坑**：小心 `cache-to: type=gha,mode=max` 把仓库默认的 10GB 缓存配额迅速撑爆导致旧缓存疯狂互相驱逐！大型镜像推荐把 Buildx 缓存直接存在私有镜像仓库（`type=registry`），既无限容量又能本机和 CI 共享。
### 第 24 课 `【核心必学】` 毕业实战：给一个后端仓库配齐 PR 门禁 + 镜像扫描 + 一键发布脚本
#### Lv1｜零基础最小版（保留本节原实战）

以下原有代码、命令和验收标准继续作为 Lv1 主证据；保留原文不重复堆一套。

#### 核心内容

**一句话：毕业实战：给一个后端仓库配齐 PR 门禁 + 镜像扫描 + 一键发布脚本。**

- 下面是一套可直接落地到真实后端项目的**端到端生产流水线总装模板**：PR 阶段自动跑 Lint + 单测 + 密钥扫描，合入 `main` 后用 Buildx 层缓存打出不可变 Git SHA 镜像，经过 Trivy 高危漏洞门禁后，再进入需要人工审批的 `production` 环境调用 Ansible 分批安全上线。

```yaml
# PR 阶段先跑只读单测与静态检查，Action 固定到提交 SHA 防止供应链漂移
name: Backend Release Pipeline
on:
  pull_request: { branches: [main] }
  push:         { branches: [main] }

permissions:
  contents: read
  packages: write

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

jobs:
  ci-gate:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: actions/setup-python@0b93645e9fea7318ecaed2b359559ac225c90a2b # v5.3.0
        with: { python-version: '3.12', cache: 'pip' }
      - run: pip install -r requirements.txt && ruff check . && pytest -q

  # 合并后才构建镜像并做高危漏洞扫描，扫描失败直接阻止发布
  build-and-scan:
    needs: ci-gate
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - run: docker build -t "ghcr.io/${{ github.repository }}:${{ github.sha }}" .
      - uses: aquasecurity/trivy-action@57a97c7e7821a5776cebc9bb87c984fa69cba8f1 # 0.28.0
        with:
          image-ref: "ghcr.io/${{ github.repository }}:${{ github.sha }}"
          severity: 'CRITICAL'
          exit-code: '1'

  deploy-prod:
    needs: build-and-scan
    runs-on: ubuntu-24.04
    environment: production
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - name: 干跑校验后触发 Ansible 分批滚动部署
        run: |
          ansible-playbook -i inventories/prod/hosts.ini deploy.yml -e "app_sha=${{ github.sha }}" --check --diff
          ansible-playbook -i inventories/prod/hosts.ini deploy.yml -e "app_sha=${{ github.sha }}"
```

> **生产避坑**：在生产执行部署任务前，记得为整个 `deploy-prod` Job 加上 **`timeout-minutes: 15`** 硬超时保护，防止某台远端服务器网络假死把 Runner 一直挂满 6 小时白烧账单。

##### 运行与验收补全

- **目标**：保留上面的 PR 门禁、镜像扫描和人工审批发布流水线作为 Lv1 主干，再用发布前脚本核对 commit、工作区干净和镜像摘要，防止“部署了另一份代码”。
- **最低版本**：Bash 5+、Git 2.30+；GitHub Actions 与 Ansible 版本以项目锁定值和官方当前文档为准。
- **预期输出**：干净提交且摘要匹配时输出 `RELEASE_INPUT=PASS sha=<40位提交>`；脏工作区或缺少摘要时返回非零。
- **故意改错看坑**：只在流水线里用 `latest` 部署，回滚时无法确定线上是哪一个提交。原因是标签可被覆盖，构建输入不可追溯；修法：用 commit SHA/不可变镜像摘要，并让发布记录两者同时落审计。

##### Lv1 可运行发布输入守门脚本

```bash
#!/usr/bin/env bash
set -euo pipefail

expected_sha="${1:?usage: release_input_gate.sh <git-sha> <image-digest>}"
image_digest="${2:?usage: release_input_gate.sh <git-sha> <image-digest>}"
actual_sha="$(git rev-parse HEAD)"

# 发布只允许从干净工作区取材，避免本地未提交改动混进镜像却查不到来源
if [[ -n "$(git status --porcelain)" ]]; then
  echo "RELEASE_INPUT=FAIL dirty_worktree" >&2
  exit 1
fi

# 输入 SHA 必须等于当前检出，防止重跑旧任务时把旧产物推到新环境
if [[ "$actual_sha" != "$expected_sha" ]]; then
  echo "RELEASE_INPUT=FAIL sha_mismatch expected=$expected_sha actual=$actual_sha" >&2
  exit 1
fi

# 只接受 sha256: 或 oci index digest，拒绝 latest/tag-only 模糊引用
if [[ ! "$image_digest" =~ ^sha256:[0-9a-f]{64}$ ]]; then
  echo "RELEASE_INPUT=FAIL immutable_digest_required" >&2
  exit 1
fi

printf 'RELEASE_INPUT=PASS sha=%s image=%s\n' "$actual_sha" "$image_digest"
```

运行：`bash release_input_gate.sh "$(git rev-parse HEAD)" "sha256:<64位摘要>"`。预期输出：

```text
RELEASE_INPUT=PASS sha=<40位提交> image=sha256:<64位摘要>
```

#### Lv2｜进阶升级（正规大厂分层结构）

```text
release-platform/
├── app/                     # 被测后端、单测与依赖锁文件
├── .github/workflows/       # PR、构建、扫描、审批发布
├── deploy/ansible/
│   ├── inventories/prod/    # 主机分组与最小权限账号
│   ├── roles/app/           # 原子发布、探针与回滚
│   └── rollback.yml         # 指定上一摘要批量恢复
├── policies/
│   ├── required-checks.yaml # 合并前门禁
│   └── rollout-policy.yaml  # 批大小、暂停与失败阈值
├── scripts/                 # 发布输入守门与证据归档
└── runbooks/                # 回滚、故障隔离与通知
```

| 分层 | 职责 | 失败边界 |
| --- | --- | --- |
| `.github/workflows/` | PR 触发单测、扫描与构建，产出不可变镜像摘要 | 未通过必需检查不得合并或发布 |
| `deploy/ansible/` | 按 `serial: 1` 分批发布并在健康失败时停止 | 没有上一版本摘要不得执行回滚 |
| `policies/` + `scripts/` | 校验镜像摘要、审批与 rollout 阈值并归档证据 | 摘要不一致或超过失败阈值立即中止 |

`policies/rollout-policy.yaml` 把 Ansible 发布限制为少量批次并要求健康信号，避免一次把所有机器推入故障：

```yaml
# 每次只推进一批主机；健康失败立即停止后续批次
serial: 1
max_fail_percentage: 0
any_errors_fatal: true

tasks:
  - name: 校验镜像摘要与目标版本一致
    assert:
      that:
        - image_digest is match('^sha256:[0-9a-f]{64}$')
        - app_sha is match('^[0-9a-f]{40}$')
      fail_msg: "发布输入缺少不可变 commit 或镜像摘要"

  - name: 部署指定摘要
    include_role:
      name: app
    vars:
      # 回滚时只需替换上一版摘要，流程与正常发布完全一致
      release_image: "{{ registry }}/orders@{{ image_digest }}"

  - name: 等待就绪探针并通过十分钟观察窗
    uri:
      url: "http://{{ inventory_hostname }}:8080/healthz"
      status_code: 200
    retries: 12
    delay: 5
```

预期输出：首批主机健康检查连续通过后才继续下一批；任一断言、探针或失败阈值触发时任务立即失败并保留已发布批次证据。

#### Lv3｜准上线加固清单（Production Readiness Gate）

- [ ] **配置隔离**：Registry、云密钥与 Ansible Vault 口令不落仓库；`.env.example` 和 inventory 仅放非敏感变量。
- [ ] **可观测**：流水线与应用共用 `trace_id`/`request_id` 关联字段，记录 commit、镜像摘要、审批人、批次耗时与错误，日志脱敏。
- [ ] **稳定性**：部署 Job 有硬超时，分批发布带健康检查和自动暂停；应用收到 `SIGTERM` 排空后退出，回滚复用同一条已验证链路。
- [ ] **安全底线**：Actions 权限最小化并固定提交 SHA；扫描高危镜像阻断；部署账号只允许目标目录和必要服务权限。
- [ ] **制品可信**：PR 单测、依赖锁、密钥扫描、SBOM/镜像扫描和签名验证共同构成门禁，禁止绕过审批直接推生产。
- [ ] **交付与演练**：生产发布留审批和证据；每季度演练摘要回滚、镜像拉取失败和 Ansible 中途断开三类故障。

**可测验收**：① 注入脏工作区、错误 SHA 与 tag-only 镜像，发布输入门禁 3/3 拒绝；② 第二批健康检查失败时后续主机零变更，并能在目标时间内回滚上一摘要。

简历量化表述：构建 commit/摘要双绑定的 CI/CD 发布门禁，串联单测、扫描、人工审批与分批 Ansible 部署，覆盖 3 类发布输入错误并实现一键摘要回滚。

## 附录 A：核心区分
- **Terraform**：声明式创建云基础设施（VPC / RDS / 负载均衡）；
- **Ansible**：幂等配置虚拟机内系统与软件；
- **GitHub Actions / GitLab CI**：驱动代码检查、测试、构建与发布流水线。

### 附录：速查表与自查清单（合并）

#### 附录 B：配套衔接
- 上下游对接：[《Git 版本控制》](../git-zero-to-pro/Git版本控制零基础到团队协作与急救精通教程.html) · [《云架构 IaC 与灾备》](../cloud-arch-iac-finops-course/云架构与基础设施实战_DNS_CDN_LB_VPC_Terraform_灾备_FinOps教程.html) · [《Kubernetes 与 SRE》](../kubernetes-sre-course/Kubernetes_CICD与SRE可观测性实战教程.html)

#### R3 定向补强 · cicd-github-actions-ansible-course

##### 反适用边界：什么时候不要用
- 手工发布一月一次且可停机的内部工具，先用固定检查单与制品库；不必为固定部署造复杂编排和自助门户。 CI 流水线不是密钥仓库：fork 的 pull request 不应拿到发布凭据，改用最小权限与受保护环境审批。 缓存能加速但不可信输入可能污染后续任务，秘密也不能进入缓存。
- Ansible 适合主机配置，不是应用每次扩缩容的数据库迁移工具；幂等任务必须处理“已存在”的结果，不能先删再建。 不要用 `latest` 镜像与公开 action 引用做不可追溯生产构建，版本被替换后结果无法解释。

##### 最小实践闭环：一个可回滚的小发布
- 建立从提交到测试、构建带提交哈希的制品、发布到隔离环境的流水线。 先让测试失败时后续发布任务根本不运行；再让健康检查失败自动停在该版本并保留旧版本流量，数据库采用向前兼容迁移，不自动回滚不可逆 schema。
- 完成证据包括权限设置、锁文件、缓存键、同一提交产物哈希、一次重跑不双重部署、审批记录、证书验证关闭零处和回滚后的真实版本；Ansible 在同一台测试机连续跑两遍，第二遍不应重复创建用户或改坏配置。

##### 闭卷自测
<details class="qa-box">
<summary>1. 为什么不能在 shell 里拼接未信任输入？</summary>
<p>可能成为命令注入。应通过环境变量、参数数组与平台输入类型传递，并限制表达式上下文。</p>
</details>
<details class="qa-box">
<summary>2. 缓存命中是否代表依赖没变？</summary>
<p>不。缓存键遗漏锁文件、工具版本或平台会拿到旧依赖；必须可失效、可观察且不含秘密。</p>
</details>
<details class="qa-box">
<summary>3. 数据库迁移为何不宜在回滚应用时自动降级？</summary>
<p>新数据可能按新结构写入，旧代码未必能读；采用扩展迁移和停写窗口，先备份验证再决定。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点
1. CI 安全底线：第三方 GitHub Action 生产仓库建议**钉死 40 位 commit SHA** 而非 `@v4`；云部署优先用 **OIDC 短期令牌**，绝不塞长期永久 AK/SK。
2. 镜像发布别用 `:latest`（无法精准回滚），用 **不可变 Git SHA 标签**；记得加 `concurrency: cancel-in-progress: true` 防连推 3 次旧构建反覆盖新版本。
3. 跑 Ansible 改生产机前永远先 **`--check --diff`** 干跑预览变动，再用 `serial: 2` 分批滚动发布。

### 二、新人最常「交学费」常见问题与排查顺序
> ⚠️ 常见问题：CI 流水线直接引用了未知第三方 Action `@main` 导致供应链偷私钥、把生产 SSH 密码明文写在 Playbook、Ansible 脚本不幂等跑两遍把配置写重两份。排查顺序：① 立刻轮换疑似泄露 Secrets 并把 Action 钉死到完整 commit SHA；② 敏感变量移入 Secrets / Vault；③ 改用 Ansible 内置声明式模块保证幂等。

### 三、随身工具箱与老手组合口诀
- actionlint（本地毫秒级抓出 GitHub Actions YAML 语法与安全隐患）
- act（在本地 Docker 里直接跑一遍 GitHub Actions 不用盲推 PR）
- Ansible Vault + Trivy（变量加密入 Git + 镜像/依赖漏洞门禁）

> **组合用法口诀**：CI 坚持「lint → test → build → 安全扫描 → 制品晋级」→ 流水线权限遵循 `permissions: contents: read` 最小授权 → Ansible 改前必跑 `--check --diff`。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`Ansible`** | Ansible | 免客户端批量配置多台服务器的自动化运维工具 |
| **`SSH`** | Secure Shell | 加密远程登录协议，运维安全连进 Linux 服务器敲命令 |
| **`PR`** | Pull Request | 合并请求：提交代码前请队友审查改动再合入主分支 |
| **`YAML`** | YAML Ain't Markup Language | 靠缩进表示层级的配置文件格式（Docker/K8s/CI 常用） |
| **`OIDC`** | OpenID Connect | 在 OAuth（第三方授权登录框架） 2.0 之上提供身份认证的现代登录协议 |
| **`CI/CD`** | Continuous Integration / Delivery | 自动化构建、测试、打包与发布流水线 |
| **`Terraform`** | Terraform | 用代码定义云主机/网络/数据库的基础设施编排工具 |
| **`VPC`** | Virtual Private Cloud | 云上专属隔离内网，数据库默认放这里不裸露公网 |
| **`RDS`** | Relational Database Service | 云厂商代管的数据库服务（自动备份与高可用） |
| **`Kubernetes`** | Kubernetes (K8s) | 大规模容器集群调度、自愈与滚动升级平台 |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SDK`** | Software Development Kit | 软件开发工具包：打包好可直接调用的代码库与文档 |
| **`SBOM`** | Software Bill of Materials | 软件物料清单：列出程序用到的全部第三方依赖和版本 |


### 精通级毕业验收项目与交付标准（CI/CD 自动化流水线与 Ansible 配置管理：GitHub Actions / GitLab CI / 安全发布）

- **综合实战任务**：交付一套声明式部署包（Dockerfile / Compose / CI 或 K8s 清单）与告警/回滚剧本。核心检验术语：`Ansible`、`SSH`、`PR`、`YAML`。
- **安全与边界红线**：云资源启用最小权限与预算告警（FinOps 防账单爆表）。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 提交代码可自动构建验证，新版本健康检查失败时可秒级回滚 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 用 `latest` 标签裸奔上线，不设资源限制和探针导致雪崩 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
