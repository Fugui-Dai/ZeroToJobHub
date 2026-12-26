## 阶段十：CI/CD 自动化发布流水线（第 59～62 课）

> **阶段目标**：彻底告别“手动 SSH 上服务器传文件、重启服务”的作坊做法！搭起自动流水线：程序员只要 `git push` 提交代码，系统自动跑测试 → 打包镜像 → 安全扫描 → 推送仓库 → 自动上线与失败回滚。

### 第 59 课：什么是 CI/CD？看懂自动流水线全貌
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**CI/CD 就是给软件发布造了一条“全自动工厂流水线”：代码一放上传送带，机器自动质检、打包、做安检、贴版本号、最后稳稳送到线上货架。**

#### 核心知识（大白话精讲）
**拆解三个容易混的缩写**：
- **CI（Continuous Integration，持续集成）**：每次代码合并/提交，自动跑代码检查、单元测试、BuildKit 构建镜像，早早发现“谁把主分支弄坏了”。
- **CD（Continuous Delivery，持续交付）**：把测好的镜像推到仓库，准备好一切，**最后点一下“人工确认按钮”就上线**（最适合生产环境）。
- **CD（Continuous Deployment，持续部署）**：连人工确认按钮都省了，测试全绿就全自动直接发布到线上！

**标准 6 步流水线**：
```text
① git push 提交代码 ──► ② 代码检查 & 单元测试 ──► ③ BuildKit 构建多架构镜像
         ──► ④ Trivy 漏洞扫描门禁 ──► ⑤ 推送镜像 (带 Git SHA) 到仓库 ──► ⑥ 部署上线 + 健康检查 + 通知
```

**四个常用名词人话翻译**：
- **Pipeline / Workflow（流水线）**：整份自动化流程图（通常是个 YAML 文件，放在代码仓库里）。
- **Stage / Job（阶段 / 任务）**：流水线里的一个个工位（如“测试工位”、“打包工位”、“部署工位”）。
- **Step（步骤）**：工位里的具体动作（如“拉取代码”、“执行 pytest”）。
- **Runner / Agent（执行机）**：真正蹲在后台接单干活的那台电脑/容器。

#### 动手实操 / 真实示例
> **流程梳理**：把你以前手工发版要做的 8 个动作画成两列对比表，心里立刻明白为什么公司非要 CI/CD 不可：

| 步骤 | 传统手工发版（易出错！） | CI/CD 自动流水线（可重复！） |
| :--- | :--- | :--- |
| 拉代码 / 测 Bug | 口头问“测过了吗？” | 自动跑 Lint + 单元测试，挂了直接拦住 |
| 打镜像 | 个人笔记本环境不一 | 干净 Runner 按同一份 Dockerfile 构建 |
| 漏洞检查 | 基本靠想起来再查 | 每次提交自动跑 Trivy |
| 上线版本号 | 全覆盖成 `:latest` | 自动打 `:sha-a8f3c2d`，随时精确回滚 |
| 留痕审计 | 群里吼一嗓子“我发了” | 每次发版谁触发、哪行改动、耗时全有记录 |

#### 新手最容易踩的坑
1. **没有自动化测试就直接做全自动 CD 部署**：相当于把质检员开除了还把传送带开到最快——Bug 会以光速直达所有真实用户！
2. **只给测试机用流水线，生产依然 SSH 手动敲命令**：环境不一致的问题永远消不掉。
3. **把流水线写得又慢又没缓存**：每次提交都重新下载 2GB 依赖等 20 分钟，大家就会忍不住绕过流水线。记得配依赖缓存和 BuildKit 缓存！

#### 小练习与思考
1. 请用自己的话区分 **持续交付（Continuous Delivery）** 和 **持续部署（Continuous Deployment）** 的关键差别。
2. 如果一家金融公司的核心转账系统刚引入 CI/CD，你建议它生产环境先采用哪一种 CD 模式？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 关键差别在**最后上线生产那一步是否需要人工审批**：持续交付是随时可发版、但最后由人工点确认；持续部署是所有自动检查通过后全自动上线，无人值守。
2. 金融核心系统建议采用 **持续交付**（测试/预发环境可全自动部署，生产环境必须保留审批、变更窗口与金丝雀灰度验证）。

</details>

---

### 第 60 课：GitHub Actions 实战
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**只要在 GitHub 仓库里新建一个 `.github/workflows/ci.yml` 文件并提交上去，GitHub 就免费送你一台干净的 Ubuntu 执行机，每次 `git push` 自动帮你测代码、打镜像、推仓库！**

#### 核心知识（大白话精讲）
看懂 GitHub Actions YAML 的 **5 个骨架关键词**：
- **`on:`**：什么时候触发（如推到 `main` 分支 `push`、提 `pull_request`）；
- **`permissions:`**：给本次任务发的最小权限通行证（安全好习惯！）；
- **`jobs:`**：要干哪些任务（默认并行，可用 `needs:` 规定先后顺序）；
- **`runs-on:`**：去哪种执行机上跑（常用 `ubuntu-latest`）；
- **`uses:` / `run:`**：`uses` 调用别人写好的成熟插件（Action），`run` 直接敲 Shell 命令。

> **免注册 Docker Hub 秘诀**：GitHub 自带免费的 **GHCR（GitHub Container Registry，`ghcr.io`）**，用内置自动生成的 `${{ secrets.GITHUB_TOKEN }}` 就能直接登录推送镜像，不用到处申请密码！

#### 动手实操 / 真实示例
> **完整可跑模板**：保存到项目仓库的 `.github/workflows/ci.yml`。

```yaml
name: CI Build and Push Image

on:
  push:
    branches: ["main"]
    tags: ["v*"]
  pull_request:
    branches: ["main"]

permissions:
  contents: read
  packages: write          # 仅赋予推送镜像到 GHCR 所需权限（最小权限原则！）

env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: 拉取代码（⚠️ 生产建议将 @v7 锁定为完整 40 位 commit SHA 防 tag 被篡改！）
        uses: actions/checkout@v7

      - name: 安装 Python 3.14
        uses: actions/setup-python@v7
        with:
          python-version: "3.14"

      - name: 语法检查与测试示例
        run: |
          python -m py_compile app.py
          echo "在这里运行 pytest 等单元测试！"

  build-and-push:
    needs: test            # ✅ 铁律：必须等 test 全通过才允许打包！
    runs-on: ubuntu-latest
    steps:
      - name: 拉取代码
        uses: actions/checkout@v7

      - name: 初始化 Buildx
        uses: docker/setup-buildx-action@v4

      - name: 登录 GHCR（PR 不推送，只验证能构建成功）
        if: github.event_name != 'pull_request'
        uses: docker/login-action@v4
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: 生成规范镜像标签（含 Git SHA 与语义化标签）
        id: meta
        uses: docker/metadata-action@v6
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=sha,prefix=sha-
            type=semver,pattern={{version}}

      - name: 构建（推送仅在非 PR 时执行）
        uses: docker/build-push-action@v7
        with:
          context: .
          push: ${{ github.event_name != 'pull_request' }}
          tags: ${{ steps.meta.outputs.tags }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

#### 新手最容易踩的坑
1. **在 `pull_request` 时也设 `push: true`**：外部陌生人提个 PR 就能往你仓库推恶意镜像覆盖标签！务必加 `github.event_name != 'pull_request'` 判断。
2. **忘了写 `needs: test`**：结果测试明明挂了，镜像却照样打包推到仓库里了！
3. **镜像名含大写字母推送 GHCR 报错**：OCI 仓库规范要求镜像路径全部**小写**（若 GitHub 用户名有大写，需转小写处理）。

#### 小练习与思考
1. 在上面的流水线里，`cache-from: type=gha` 和 `cache-to: type=gha,mode=max` 这两行起什么作用？
2. 为什么我们在 `metadata-action` 里优先打 **`type=sha,prefix=sha-`** 标签，而不再只打 `:latest`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 把 BuildKit 的镜像构建缓存直接存到 GitHub Actions 自带缓存里，下一次提交代码打包时就能秒命中未变动的依赖安装层，大幅缩短 CI 耗时。
2. `sha-` 标签把镜像和那一次 Git 提交永久一对一绑定，出问题能精准定位代码版本并按指定旧 SHA 一秒回滚！

</details>

---

### 第 61 课：安全门禁、Secrets 密钥管理、自动部署与一键回滚
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**光会“自动打包推送”还不够稳——专业流水线还要加 3 道保险丝：Trivy 安全门禁（高危漏洞直接亮红灯拦下）、Secrets 加密保险箱（密码绝不写进 YAML）、以及部署失败能一键回滚！**

#### 核心知识（大白话精讲）
1. **安全门禁（Security Gate）**：在推镜像前/部署前跑 Trivy 扫描，设置 `exit-code: '1'`，一旦发现**有补丁可修的高危/严重（HIGH/CRITICAL）漏洞**，流水线立刻变红阻断发布！
2. **GitHub Secrets & Environments**：
   - 把服务器 SSH 私钥、数据库密码、通知 Webhook 放进仓库 `Settings → Secrets and variables → Actions`，YAML 里只用 `${{ secrets.SSH_PRIVATE_KEY }}` 引用（日志里会自动打码成 `***`！）。
   - 给 `production` 配置 **Environment 保护规则**，勾选 `Required reviewers`（上线生产前必须由主管/本人点一下“Approve 批准”！）。
3. **防注入红线**：**永远不要**把不可信的外部输入（如 `${{ github.event.pull_request.title }}`）直接拼进 `run:` 的 Shell 命令里，防止黑客在 PR 标题里写 `$(恶意命令)` 盗取密钥！
4. **回滚思路**：服务器每次部署时把上一版成功运行的 `APP_TAG` 记录在一个文件（如 `.env.prev`），或直接在 K8s 里用 `kubectl rollout undo`。新版健康检查失败就立刻切回旧 SHA 标签！

#### 动手实操 / 真实示例
> **配置片段**：接在第 60 课之后的 Trivy 扫描门禁与 SSH 安全部署/健康检查/回滚 Job。

```yaml
  scan-and-deploy:
    needs: build-and-push
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    runs-on: ubuntu-latest
    environment: production          # 可在 GitHub 设置里开启人工审批保护！
    steps:
      - name: Trivy 安全门禁（发现可修复 CRITICAL 漏洞则阻断上线！生产强烈建议锁 40 位 commit SHA！）
        uses: aquasecurity/trivy-action@v0.36.0
        with:
          image-ref: ghcr.io/${{ github.repository }}:sha-${{ github.sha }}
          format: table
          exit-code: "1"             # 非 0 直接变红停止后续部署！
          ignore-unfixed: true
          severity: CRITICAL

      - name: 通过 SSH 安全部署并自动校验健康检查
        env:
          DEPLOY_HOST: ${{ secrets.DEPLOY_HOST }}
          DEPLOY_USER: ${{ secrets.DEPLOY_USER }}
          DEPLOY_KEY: ${{ secrets.DEPLOY_SSH_KEY }}
          NEW_TAG: sha-${{ github.sha }}
        run: |
          mkdir -p ~/.ssh && chmod 700 ~/.ssh
          printf '%s\n' "$DEPLOY_KEY" > ~/.ssh/id_deploy && chmod 600 ~/.ssh/id_deploy
          # 建议提前把服务器指纹存进 secrets.SSH_KNOWN_HOSTS，避免 StrictHostKeyChecking=no
          echo "${{ secrets.SSH_KNOWN_HOSTS }}" > ~/.ssh/known_hosts

          ssh "${DEPLOY_USER}@${DEPLOY_HOST}" "bash -se" << EOF
            set -euo pipefail
            cd /opt/myapp
            PREV_TAG=\$(cat .current_tag 2>/dev/null || echo "")
            echo "APP_TAG=${NEW_TAG}" > .tag.env
            docker compose --env-file .tag.env -f compose.yaml -f compose.prod.yaml pull api
            docker compose --env-file .tag.env -f compose.yaml -f compose.prod.yaml up -d api

            # 健康检查，失败则自动回滚！
            if curl -fsS --retry 6 --retry-delay 3 http://127.0.0.1:8080/health >/dev/null; then
              echo "${NEW_TAG}" > .current_tag
              echo "✅ 新版上线并体检通过：${NEW_TAG}"
            else
              echo "❌ 新版体检失败！触发回滚 -> \$PREV_TAG"
              [ -n "\$PREV_TAG" ] && echo "APP_TAG=\$PREV_TAG" > .tag.env && \
                docker compose --env-file .tag.env -f compose.yaml -f compose.prod.yaml up -d api
              exit 1
            fi
          EOF
```

#### 新手最容易踩的坑
1. **在 CI 日志里手抖 `echo ${{ secrets.DB_PASS }}`**：虽然 GitHub 会尽力打码，但一旦经过 base64 或拼接变换就会明文泄露到公开日志！
2. **用 `github.sha` 完整 40 位哈希和 `metadata-action` 生成的 7 位短哈希对不上**：注意检查两边标签格式完全一致（上面 `sha-${{ github.sha }}` 需与前面标签规则对齐，生产常在 Job 间通过 `outputs` 传递**唯一准确镜像标签**！）。
3. **部署步骤只 `up -d` 不做健康检查**：容器刚起 1 秒就崩溃退出，流水线却绿灯庆祝“部署成功”！

#### 小练习与思考
1. 上面 Trivy 步骤里如果把 `exit-code: "1"` 改成 `"0"`，作用会变成什么？什么时候团队过渡期会临时用 `"0"`？
2. 为什么部署时推荐在 CI 用 `env:` 中转 Secret，而不是直接把 `${{ secrets.xxx }}` 随便塞进 Shell 双引号命令里？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 改成 `"0"` 表示“只打印扫描报告提醒大家，但不阻断发布”。很多老项目刚接入漏洞扫描时会有上百个历史漏洞，通常会先设 `"0"` 观察治理，等清零后再改成 `"1"` 强制门禁！
2. 通过环境变量传入能避免特殊字符破坏 Shell 语法、也降低命令注入风险。

</details>

---

### 第 62 课：企业常见的另两种工具：GitLab CI 与 Jenkins 入门对比
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**GitHub Actions、GitLab CI、Jenkins 三者就像三家不同牌子的自动洗衣机：按钮位置不一样，但核心逻辑全都是“触发 → 阶段 → 跑命令/插件 → 报红绿灯”，学会一个一天就能上手另外两个！**

#### 核心知识（大白话精讲）

| 对比维度 | GitHub Actions | GitLab CI | Jenkins |
| :--- | :--- | :--- | :--- |
| **常见出没地** | 开源项目、海外/初创公司 | **国内自建私有代码库极普遍！** | 传统大厂、国企、老牌 Java 企业 |
| **配置文件名** | `.github/workflows/*.yml` | `.gitlab-ci.yml` | `Jenkinsfile`（Groovy 语法） |
| **是否需要自建服务器** | 云端全托管，免运维 | 可托管，企业常私有部署 + Runner | **必须自己搭建维护 Jenkins 主从节点** |
| **上手难度** | 非常简单，插件生态极肥 | 非常顺滑，内置容器仓库一条龙 | 插件多但稍重、老项目包袱多 |

#### 动手实操 / 真实示例
> **一图秒懂“换汤不换药”**：对比同一套“测试 → 打包”在 `.gitlab-ci.yml` 和 `Jenkinsfile` 里长什么样：

```yaml
# ===== GitLab CI (.gitlab-ci.yml) =====
stages:
  - test
  - build

unit_test:
  stage: test
  image: python:3.14-slim
  script:
    - python -m py_compile app.py

build_image:
  stage: build
  image: docker:29
  services:
    - docker:29-dind           # 注意：Docker-in-Docker 在生产需关注安全权限，或改用 Kaniko/BuildKit!
  script:
    - docker login -u "$CI_REGISTRY_USER" -p "$CI_REGISTRY_PASSWORD" "$CI_REGISTRY"
    - docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA" .
    - docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"
```

```groovy
// ===== Jenkins 声明式流水线 (Jenkinsfile) =====
pipeline {
    agent any
    stages {
        stage('Test') {
            steps {
                sh 'python3 -m py_compile app.py'
            }
        }
        stage('Build') {
            steps {
                sh 'docker build -t harbor.company.com/team/app:${BUILD_NUMBER} .'
            }
        }
    }
    post {
        failure {
            echo '构建失败，请发告警通知负责人！'
        }
    }
}
```

#### 新手最容易踩的坑
1. **在面试里说“我只用过 GitHub Actions，不会 GitLab CI 所以干不了”**：自信地告诉面试官核心思想完全相通（Trigger/Stages/Secrets/Build/Scan/Rollback），给一天熟悉语法就能落地！
2. **用 Jenkins 还在网页上纯手点配置“自由风格项目”（Freestyle）**：一旦 Jenkins 挂了所有配置全丢！现代最佳实践永远是把流水线写成 **`Jenkinsfile` / `.gitlab-ci.yml`** 存进 Git 仓库（**Pipeline as Code**）。
3. **不注意 Jenkins 插件升级与权限管理**：Jenkins 历史漏洞较多，绝不裸露管理界面到公网、不给所有人管理员权限！

#### 小练习与思考
1. 对照第 60 课和本课的 3 份文件，分别指出 GitHub Actions、GitLab CI、Jenkins 里“执行 shell 命令”的关键词叫什么？
2. 某传统银行规定所有代码绝不准上传公网 GitHub，需要内网自建代码托管 + 内置 CI + 内置镜像仓库一套搞定，你推荐选哪一个？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. GitHub Actions 用 **`run:`**；GitLab CI 用 **`script:`**；Jenkins 用 **`sh '...'`**。
2. 首选 **GitLab（私有化部署）**，一站式涵盖代码托管、MR 审批、GitLab CI、Runner 与内置镜像仓库（也可配合 Harbor）。

</details>

---

## 阶段十一：Kubernetes（K8s）与可观测性三大支柱（第 63～77 课）

> **阶段目标**：迈过中大厂与高薪云原生/DevOps/SRE 岗位最核心的门槛！彻底搞懂 K8s 架构、核心工作负载、网络存储、探针扩缩、安全隔离、`etcd` 备份、高频排障、Helm、GitOps，以及指标 + 日志 + 链路追踪“可观测性三大支柱”。

### 第 63 课：为什么有了 Docker 还要 K8s？
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**Docker 像一个个标准集装箱，1 台机器上搬十几个箱子靠 `docker compose` 就够了；但当公司有 50 台货船（服务器）、3000 个集装箱时，你就需要一位 24 小时不睡觉的“船队总调度长”——Kubernetes（简称 K8s）！**

#### 核心知识（大白话精讲）
**`docker compose` vs Kubernetes 解决的痛点**：
1. **故障自愈（Self-healing）**：半夜 3 点 2 号服务器主板烧了，K8s 自动发现上面跑的 10 个容器失联，**几秒内自动在 3 号、4 号健康服务器上重新拉起！**（Compose 做不到跨机自动搬家。）
2. **弹性扩缩容**：晚上 8 点搞活动流量暴增 10 倍，K8s 自动把后端从 3 份扩到 30 份；半夜流量回落自动缩回 3 份省钱！
3. **滚动更新与零停机回滚**：发新版先起 1 个新容器体检通过，再关 1 个旧容器，慢慢全部替换，用户全程零感知；发现不对一条命令秒回滚！
4. **服务发现与负载均衡**：不管容器漂移到哪台机器、IP 怎么变，K8s 给你发一张永远不变的“固定门牌（Service）”自动把流量分给健康的容器。
5. **“期望状态”哲学（最核心思想！）**：你不跟 K8s 说“先启动 A 再启动 B”；你递给它一张清单写着 **“我要永远保持 3 份 `web:v1.2` 在跑”**，剩下的死盯现实与期望对比（**Reconciliation 控制循环**）、发现少了就补、多了就砍，全是 K8s 的活！

**再次澄清面试常见误区：K8s 和 Docker 什么关系？**  
- **Docker** = 打包工具（做镜像）+ 单机运行工具。
- **K8s** = 集群编排调度平台。自 K8s v1.24 起移除了 `dockershim`，直接调用底层的 **`containerd`**（或 `CRI-O`）来启动容器；但你用 Docker 构建的 **OCI 标准镜像在 K8s 里 100% 通用！**

#### 动手实操 / 真实示例
> **思维热身**：在下面 5 个场景里判断应该用 **Docker Compose** 还是 **K8s**？

| 场景 | 推荐工具 | 理由 |
| :--- | :--- | :--- |
| 个人博客 / 公司内部小工具（1 台 4 核 8G 服务器） | **Docker Compose** | 简单省心零多余成本，**别杀鸡用牛刀！** |
| 本地笔记本联调前后端 + 数据库 | **Docker Compose** | 一条命令拉起，开发体验最棒 |
| 电商/SaaS 几十个微服务、多机高可用、要求零停机发布 | **Kubernetes** | 自动调度、跨机容灾、弹性扩缩 |
| 几百个 GPU 训练任务 / 定时批处理任务池 | **Kubernetes** | 队列调度与资源配额精细强大 |

#### 新手最容易踩的坑
1. **只有 1 台 2 核 2G 小服务器还非要上 K8s**：K8s 控制平面本身就要吃掉不少 CPU 和内存，小业务用 Docker Compose 才是成熟工程师的务实选择！
2. **用“命令式思维”对待 K8s**：喜欢天天 `kubectl edit` 在线手改，不维护 YAML 文件；记住：**Git 里的 YAML 清单才是期望状态的唯一来源！**
3. **不知道 `K8s` 名字怎么来的**：`K` + `ubernete`（8 个字母）+ `s` = `K8s`（希腊语“舵手”）。

#### 小练习与思考
1. 如果你告诉 K8s“我期望永远运行 3 份 `web`”，结果你手滑 `kubectl delete pod` 删掉了其中 1 份，K8s 会开心答应只留 2 份吗？它会怎么做？
2. 面试官问“K8s 已经不直接用 Docker 了，我还要学 Docker 吗？”，你怎么漂亮地回答？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 不会！它发现“当前只有 2 份 ≠ 期望 3 份”，控制循环会**立刻自动再创建 1 份新 Pod** 凑回 3 份！想真正减到 2 份，必须改期望值（如 `replicas: 2`）。
2. “K8s 移除的只是桥接层 `dockershim`，底层直接走符合 OCI 标准的 `containerd`。容器核心原理（Namespace/Cgroups/OverlayFS/网络）、Dockerfile 构建优化、镜像安全与排障思路完全通用，学透 Docker 是学好 K8s 的必经地基！”

</details>

---

### 第 64 课：K8s 核心架构大白话 + 免费搭练习集群
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**K8s 集群就是一个标准公司：总指挥部（Control Plane）里有“唯一接待总台、核心账本、HR 派活官、纠偏管家”四个核心角色；下面是一群干活的工人节点（Worker Node）。**

#### 核心知识（大白话精讲）
**总指挥部（控制平面 Control Plane）4 大角色**：

| 组件名 | 公司部门比喻 | 职责（面试必考！） |
| :--- | :--- | :--- |
| **`kube-apiserver`** | **总前台 / 唯一窗口** | 所有人（`kubectl` 和其他组件）都**必须找它**说话，负责认证授权校验，**只有它能直接读写 etcd！** |
| **`etcd`** | **绝密总账本数据库** | 存着整个集群的一切配置与状态（Pod 在哪、多少副本、Secret 是啥）——丢了它集群全瘫！ |
| **`kube-scheduler`** | **派活调度员** | 新 Pod 来了，看哪台工人节点有空位、内存够、没贴拒绝标签，决定派它去哪住 |
| **`kube-controller-manager`** | **永不睡觉的纠偏管家** | 不断对比“期望状态”和“当前状态”，挂了一个立刻通知 API Server 补一个！ |

**工人节点（Worker Node）3 大角色**：
- **`kubelet`**：驻扎在每台机器上的“工头”，听指挥部派活，真指挥容器运行时把 Pod 启动起来并定期体检汇报。
- **`kube-proxy`**：维护本机转发规则（iptables/IPVS），让访问 Service 固定门牌的流量能准确转给真正的 Pod。
- **容器运行时（`containerd`）**：真正干苦力拉镜像、启动容器（底层仍调用 `runc`）。

#### 动手实操 / 真实示例
> **运行环境**：已装 Docker 的电脑（**`kind`**：用几个 Docker 容器免费模拟出一整套多节点 K8s 集群！零花钱、玩坏了一秒重建！）。

```bash
# 1. 安装 kubectl（K8s 的命令行遥控器）和 kind（三平台任选其一！）
# --- macOS (Homebrew，自动适配 Apple Silicon / Intel) ---
# brew install kubectl kind
#
# --- Windows (原生 PowerShell；也推荐直接装在 WSL2 Ubuntu 里！) ---
# winget install Kubernetes.kubectl Kubernetes.kind
#
# --- Linux amd64（ARM64 服务器把末尾 amd64 换成 arm64！kind v0.33.0 默认起 K8s 1.37.0，最新 K8s 为 v1.38.0） ---
# curl -Lo ./kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64
# chmod +x ./kind && sudo mv ./kind /usr/local/bin/kind
# curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
# chmod +x ./kubectl && sudo mv ./kubectl /usr/local/bin/kubectl

# 2. 用 1 份配置免费建出“1 控制面 + 2 工人节点”的练习集群！
cat << 'EOF' > /tmp/kind-cluster.yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
EOF

kind create cluster --name lab --config /tmp/kind-cluster.yaml

# 3. 验收集群！
kubectl cluster-info
kubectl get nodes -o wide            # 看到 3 个节点全是 Ready 就大功告成！
kubectl get pods -n kube-system      # 亲眼看见上面表格里的 4+ 组件正以 Pod 形式跑着！

# 提示：不需要时删除练习集群省内存：
# kind delete cluster --name lab
```

> **备选工具**：`minikube`（经典单机练习）或 **`k3s`**（轻量真实发行版，适合放在 2 核 4G 小云服务器上长期玩！）。

#### 新手最容易踩的坑
1. **分不清 `etcd` 是谁访问的**：面试高频陷阱！**只有 `kube-apiserver` 直接连接 `etcd`**，Scheduler、Controller Manager、kubelet 全部只能通过 API Server 间接通信！
2. **用 `kubectl` 连不上集群报错 `connection to localhost:8080 was refused`**：说明没找到 `~/.kube/config` 凭证文件或 `KUBECONFIG` 环境变量指向错了。
3. **建 `kind` 集群卡在拉节点镜像超时**：和 Docker 拉镜像一样检查代理/镜像配置。

#### 小练习与思考
1. 运行 `kubectl get pods -n kube-system`，在打印列表里找出分别对应 **`apiserver`、`etcd`、`scheduler`、`controller-manager`、`kube-proxy`** 的 Pod！
2. 如果你电脑里同时有“公司测试集群”和“本地 `kind-lab` 集群”，怎么看自己当前 `kubectl` 指向哪个集群（防手滑删错生产！）？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会看到形如 `kube-apiserver-lab-control-plane`、`etcd-lab-control-plane`、`kube-scheduler-...`、`kube-controller-manager-...`、`kube-proxy-...` 的系统 Pod，以及 `coredns`（集群内置 DNS）和 `kindnet`（CNI 网络插件）！
2. 运行 **`kubectl config current-context`** 查看当前正在操作哪个集群；用 `kubectl config get-contexts` 列出全部，强烈推荐安装提示符工具（如 `kubectx` + `starship`）把当前集群名醒目显示在命令行里！

</details>

---

### 第 65 课：核心对象（上）：Pod 与 Deployment
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**K8s 不会直接裸管单个容器，它管的是叫 **`Pod`** 的“合租小公寓”；而 **`Deployment`** 就是保证“这栋楼里永远住着 3 间一模一样健康 Pod”的物业大管家！**

#### 核心知识（大白话精讲）
- **Namespace（命名空间，和 Linux Namespace 不同！）**：K8s 里的“逻辑小区/部门分区”，比如 `dev`、`staging`、`prod`、`monitoring`，避免所有人把资源全堆在 `default` 里重名打架！
- **Pod**：K8s 里**最小的可调度单位**。通常 1 个 Pod 里住着 1 个业务容器；有时也会多住 1 个辅助小帮手容器叫 **Sidecar（边车，比如专门帮忙收集日志或加密流量）**。**同一 Pod 里的容器共享同一个 IP、`127.0.0.1` 和端口空间！**
- **Labels & Selector（标签与标签选择器）**：K8s 的万能胶水！给 Pod 贴标签 `app: web`、`tier: frontend`，Deployment 和 Service 就靠 Selector 找“所有贴着 `app: web` 的 Pod”来管！
- **Deployment → ReplicaSet → Pod 三层关系**：你只负责改 **Deployment**（期望几份、镜像版本是什么），Deployment 自动创建一个 **ReplicaSet**（副本控制器，每次升级换代留着旧的方便一秒回滚！），ReplicaSet 再去把真正的 **Pod** 凑齐数量。

#### 动手实操 / 真实示例
> **运行环境**：已搭好的 `kind` / `minikube` / `k3s` 练习集群。

```bash
# 创建一个独立练习命名空间，干净整洁！
kubectl create namespace demo

cat << 'EOF' > /tmp/web-deploy.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-deploy
  namespace: demo
spec:
  replicas: 3                       # 期望永远保持 3 份 Pod！
  selector:
    matchLabels:
      app: web                      # 必须和下面 template.metadata.labels 完全一致！
  template:                         # 造 Pod 的模板
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.30-alpine
          ports:
            - containerPort: 80
          resources:
            requests:
              cpu: "50m"
              memory: "64Mi"
            limits:
              cpu: "200m"
              memory: "128Mi"
EOF

kubectl apply -f /tmp/web-deploy.yaml      # 声明式下发（创建和更新都用 apply！）
kubectl get deploy,rs,pods -n demo -o wide # 一眼看见 Deployment -> RS -> 3 个 Pod！

# 亲眼见证“自愈魔法”：随便删掉其中一个 Pod，再立刻看列表！
ONE_POD=$(kubectl get pods -n demo -l app=web -o jsonpath='{.items[0].metadata.name}')
kubectl delete pod "$ONE_POD" -n demo
kubectl get pods -n demo                   # 瞬间又自动长出一个全新的 Pod 凑回 3 个！

# 临时扩缩容到 5 份（正式环境应改 YAML 后 apply）
kubectl scale deploy/web-deploy -n demo --replicas=5
kubectl get pods -n demo
```

#### 新手最容易踩的坑
1. **`selector.matchLabels` 和 `template.metadata.labels` 对不上**：`kubectl apply` 直接报错拒绝创建！
2. **线上直接单独创建一个“裸 Pod”（`kind: Pod`）**：节点一重启或被删了就永远没了，不会自动重建！**生产环境永远用 Deployment / StatefulSet 等控制器管理 Pod！**
3. **忘了加 `-n 命名空间`**：明明 `apply` 成功了，敲 `kubectl get pods` 却显示 `No resources found in default namespace`！

#### 小练习与思考
1. 在 `demo` 命名空间里，运行 `kubectl describe pod <任意web-pod名> -n demo`，拉到最底部看 **`Events`** 区块，读懂 K8s 从“调度→拉镜像→创建→启动”的每一步记录。
2. 为什么 K8s 要在 `Deployment` 和 `Pod` 之间再多放一层 `ReplicaSet`？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. `Events` 里会按时间顺序清晰显示 `Scheduled`（调度到哪台节点）→ `Pulling`（拉镜像）→ `Pulled` → `Created` → `Started`，**以后排障 90% 的答案都在最下面的 Events 里！**
2. 每次升级 Deployment 的镜像版本，它都会创建一个**全新的 ReplicaSet** 并保留旧的（缩容到 0 份），这样一旦新版出故障执行 **`rollout undo`**，只需要把旧 ReplicaSet 扩回原副本数、新 ReplicaSet 缩到 0，瞬间回滚！

</details>

---

### 第 66 课：核心对象（下）：StatefulSet、DaemonSet、Job 与 CronJob
> **标签**：刚需补课 | **里程碑**：M3

#### 一句话搞懂
**面试 K8s 几乎必考题：“Deployment、StatefulSet、DaemonSet、Job 有啥区别？”——一句话记住：普通网站用 Deployment，数据库用 StatefulSet，每台机器装一个保安用 DaemonSet，跑完就收工的批处理用 Job / CronJob！**

#### 核心知识（大白话精讲）

| 工作负载 | 英文直觉 | Pod 名字长相 | 典型用途 |
| :--- | :--- | :--- | :--- |
| **`Deployment`** | 无状态可随时替换 | `web-7d9f8-x2kp9`（随机乱码） | **前端、API 后端、无状态微服务**（任意死一个补一个长得一样） |
| **`StatefulSet`** | **有状态**、要身份和专属硬盘 | **`db-0`、`db-1`、`db-2`**（固定编号有序！） | **MySQL/PG/Redis/Kafka/ES 集群**（每个副本必须死死认准自己那块独立盘和网络身份！） |
| **`DaemonSet`** | 守护精灵 | 每台工人节点**自动精准装 1 个** | **日志采集（Fluent Bit / Grafana Alloy）、节点监控（node_exporter）、网络插件（Calico/Cilium）** |
| **`Job`** | 一次性任务 | 跑完状态变 `Completed` | 数据库迁移脚本、一次性报表导出 |
| **`CronJob`** | 集群级 `crontab` 闹钟 | 按 Cron 表达式定时拉起 Job | 每天凌晨 3 点备份数据库、每小时发对账单 |

#### 动手实操 / 真实示例
> **配置片段**：一份干净清晰的 `CronJob`（每天凌晨 3 点定时跑任务）和 `StatefulSet` 核心结构对比。

```yaml
# CronJob 示例：每天 03:00 定时打印一条巡检记录（可在 kind 里直接 apply 体验！）
apiVersion: batch/v1
kind: CronJob
metadata:
  name: nightly-report
  namespace: demo
spec:
  schedule: "0 3 * * *"                # 注意默认按控制平面/UTC 时区！新版 K8s 支持 timeZone 字段！
  timeZone: "Asia/Shanghai"
  concurrencyPolicy: Forbid            # 上一次还没跑完就别重复启动这一次！
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 2                  # 失败最多重试 2 次
      template:
        spec:
          restartPolicy: OnFailure     # Job/CronJob 只能用 OnFailure 或 Never，不能用 Always！
          containers:
            - name: report
              image: alpine:3.25
              command: ["sh", "-c", "date; echo 巡检任务执行成功"]
```

```yaml
# StatefulSet 核心特征骨架（配合 Headless Service: clusterIP: None 使用）
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: pg-cluster
  namespace: demo
spec:
  serviceName: "pg-headless"           # 为每个 Pod 分配稳定 DNS：pg-cluster-0.pg-headless.demo.svc.cluster.local
  replicas: 2
  selector:
    matchLabels:
      app: pg
  template:
    metadata:
      labels:
        app: pg
    spec:
      containers:
        - name: postgres
          image: postgres:19-alpine
          ports:
            - containerPort: 5432
          volumeMounts:
            # ⚠️ PG 18+/19 挂载点已改为 /var/lib/postgresql（老版 PG ≤17 才是 /var/lib/postgresql/data！）
            - name: data
              mountPath: /var/lib/postgresql
  volumeClaimTemplates:                # ⭐ 关键区别：自动给 pg-cluster-0 和 pg-cluster-1 各申请一块专属独立 PVC 硬盘！
    - metadata:
        name: data
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 5Gi
```

#### 新手最容易踩的坑
1. **在 `Job` / `CronJob` 里忘了改 `restartPolicy`**：默认是 `Always`，直接 `apply` 会报错！Job 只允许 `OnFailure` 或 `Never`。
2. **给 `CronJob` 不设 `concurrencyPolicy: Forbid` 和历史清理限制**：慢任务叠加越跑越多把集群拖死，或者积攒几百个已完成 Pod 列表污染 etcd。
3. **以为删掉 `StatefulSet` 会顺手删掉它的 PVC 数据盘**：**默认不会**（K8s 为了保护数据库数据故意保留 PVC！）。需要确认不要后再单独清理 PVC。

#### 小练习与思考
1. 如果你要给 K8s 集群的每一台服务器节点（包括以后新扩容加进来的第 10 台、第 11 台）都自动装一个日志收集器 `fluent-bit`，应该选哪一种工作负载对象？
2. 执行 `kubectl apply` 上面的 `nightly-report` CronJob 后，不想等到凌晨 3 点，怎么手动立刻触发它跑一次测试？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 选 **`DaemonSet`**！它会自动在当前每台节点及以后新加入的每台节点上各启动 1 个 Pod。
2. 执行 **`kubectl create job --from=cronjob/nightly-report test-run-1 -n demo`**，然后用 `kubectl get jobs,pods -n demo` 和 `kubectl logs job/test-run-1 -n demo` 立刻验收！

</details>

---

### 第 67 课：流量入口：Service 与 Ingress
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**Pod 随时会生老病死换新 IP，所以 K8s 给同一组 Pod 发了一个永远不变的“固定门牌 + 内置负载均衡器”叫 **`Service`**；再给整个集群配一个“按域名和路径分流的总前台”叫 **`Ingress`**！**

#### 核心知识（大白话精讲）
**1. Service 的 3 种常用类型**：

| 类型 | 谁能访问 | 形象比喻 |
| :--- | :--- | :--- |
| **`ClusterIP`（默认）** | **仅集群内部** Pod 互访 | 公司内部分机号（最安全、90% 后端服务用它！） |
| **`NodePort`** | 在**每台工人节点**开一个 `30000-32767` 高位端口对外 | 给每栋楼侧面开个小门（适合测试/临时访问） |
| **`LoadBalancer`** | 找云厂商自动买一台公网 SLB/ALB 接过来 | 正式大气的迎宾正门（云上集群生产常用） |

**记忆口诀（3 个 port 彻底分清！）**：
- **`port`**：**Service 自己**对外展示的门牌端口；
- **`targetPort`**：**后端 Pod 容器**里程序真正监听的端口；
- **`nodePort`**：开在工人**宿主机节点**上的 `30000-32767` 端口。

**2. 现代流量标准：Gateway API（取代已退役的社区版 `ingress-nginx`！）**  
不可能给 50 个域名各买 50 个公网负载均衡器（太贵！）。总前台按域名和路径把流量分给后端 Service，并统一挂 HTTPS 证书（配合 `cert-manager`）：
- `shop.example.com` → 转给 `shop-svc:80`
- `api.example.com` → 转给 `api-svc:8000`
- `admin.example.com` → 转给 `admin-svc:80`

> **🚨 2026 年 3 月重要变化（面试超加分！）**：社区版 **`kubernetes/ingress-nginx`** 已于 **2026 年 3 月正式停止维护（EOL）**，不再接收安全补丁！（注：Ingress API 本身仍可用，F5 维护的商业/独立版 `nginxinc/kubernetes-ingress` 与 `NGINX Gateway Fabric` 也不受影响。）  
> **新项目推荐直接使用 `Gateway API`**（角色更清晰：`Gateway` 给运维管入口和证书，`HTTPRoute` 给开发管路由，告别满屏自定义注解！），常见后端控制器有 **Traefik、Envoy Gateway、Cilium、F5 NGINX Gateway Fabric**。

#### 动手实操 / 真实示例
> **运行环境**：延续第 65 课 `demo` 命名空间里的 `web-deploy`。

```bash
cat << 'EOF' > /tmp/web-svc.yaml
apiVersion: v1
kind: Service
metadata:
  name: web-svc
  namespace: demo
spec:
  type: ClusterIP
  selector:
    app: web                  # 自动找到所有贴着 app: web 标签的健康 Pod！
  ports:
    - name: http
      port: 80                # Service 自己的固定端口
      targetPort: 80          # Pod 里 nginx 真正监听的端口
EOF

kubectl apply -f /tmp/web-svc.yaml

# 看看 Service 有没有成功关联到 3 个 Pod 的 IP（Endpoints 为空就说明 selector 写错了！）
kubectl get svc,endpoints -n demo

# 集群内验证固定域名访问（K8s 内置 CoreDNS 格式：<服务名>.<命名空间>.svc.cluster.local）
kubectl run curl-test --rm -it --restart=Never -n demo --image=alpine:3.25 -- \
  wget -qO- http://web-svc.demo.svc.cluster.local | head -n 5

# 本地快速把内部 Service 映射到自己电脑浏览器体验（端口转发，调试神器！）
# kubectl port-forward -n demo svc/web-svc 8080:80
```

```yaml
# 【2026 新项目推荐】Gateway API 示例（需提前安装 Gateway API CRD 及控制器，如 Traefik / Envoy Gateway / Cilium）
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: shop-gateway
  namespace: demo
spec:
  gatewayClassName: traefik
  listeners:
    - name: http
      protocol: HTTP
      port: 80
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web-route
  namespace: demo
spec:
  parentRefs:
    - name: shop-gateway
  hostnames: ["shop.example.com"]
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /
      backendRefs:
        - name: web-svc
          port: 80
---
# 【存量项目仍常见】传统 Ingress 示例（请选仍在维护的控制器，如 traefik / F5，勿再新装社区版 ingress-nginx！）
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: demo
spec:
  ingressClassName: traefik
  tls:
    - hosts: ["shop.example.com"]
      secretName: shop-tls-secret
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web-svc
                port:
                  number: 80
```

#### 新手最容易踩的坑
1. **Service 访问不通，第一步没看 `kubectl get endpoints <svc名>`**：如果 `ENDPOINTS` 显示 `<none>`，99% 是 **Service 的 `selector` 标签和 Pod 的标签拼错了一个字母！**
2. **光 `apply` 了一个 `Ingress` / `HTTPRoute` YAML，以为集群就会自动监听 80/443**：必须先安装对应的控制器（如 **Traefik、Envoy Gateway、Cilium**；**切记不要再为新集群安装已于 2026 年 3 月 EOL 停更的社区版 `ingress-nginx`！**），YAML 只是递给前台的“分流清单”！
3. **跨命名空间互访只写了 `http://api-svc`**：同命名空间可以直接写短名 `api-svc`；跨命名空间必须写 **`api-svc.backend.svc.cluster.local`**（或至少 `api-svc.backend`）。

#### 小练习与思考
1. 如果你把 `web-deploy` 里的 `app: web` 改成 `app: myweb`，但没改 `web-svc` 的 selector，运行 `kubectl get endpoints web-svc -n demo` 会显示什么？
2. 说出下面三种端口：`port: 80`、`targetPort: 8000`、`nodePort: 30080` 分别代表流量路径上哪个位置的端口？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 会变成 **`<none>`**（空），访问 `http://web-svc` 会立刻报 `Connection refused`。
2. 流量流向：外部访问 **`nodePort (30080)`** → 进入 Service 的 **`port (80)`** → 最终转给后端 Pod 里程序真正监听的 **`targetPort (8000)`**。

</details>

---

### 第 68 课：配置、密码与存数据：ConfigMap、Secret、PV/PVC
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**`ConfigMap` 放普通配置纸，`Secret` 放密码本（⚠️ 默认只做了 Base64 编码不是加密！）；而 **`PV / PVC / StorageClass`** 就是 K8s 世界的“房源、租房合同和全自动中介”！**

#### 核心知识（大白话精讲）
**1. ConfigMap vs Secret**：
- **`ConfigMap`**：存非敏感配置（如 `APP_ENV=prod`、`nginx.conf` 文件内容），可以以环境变量或只读配置文件方式挂进 Pod。
- **`Secret`**：存数据库密码、API Key、TLS 证书。
  - **🚨 面试必考安全澄清**：K8s 默认的 Secret **只是做了 Base64 编码（任何小学生一秒就能解码还原！），绝对不是加密！**
  - 生产必须配合：**① etcd 静态加密（EncryptionConfiguration）+ 严格 RBAC 控制谁能读 Secret + 绝不把真实 Secret YAML 明文提交进 Git**（企业常用 **External Secrets Operator** 或 **Sealed Secrets** / Vault）。

**2. PV / PVC / StorageClass（“租房三件套”秒懂！）**：
- **`PV`（PersistentVolume，持久卷）**：真实准备好的硬盘“房源”（可能是一块云硬盘、NFS 目录）。
- **`PVC`（PersistentVolumeClaim，持久卷声明）**：应用程序递交的“租房合同”，写着“我要一块 10Gi、能单节点读写的盘”。
- **`StorageClass`（动态供应中介）**：现代云上最常用的！你只要递交 PVC 合同，StorageClass 自动去阿里云/AWS 现买一块对应大小的新云盘并绑定好！

#### 动手实操 / 真实示例
> **运行环境**：延续 `demo` 命名空间。

```bash
# 1. 创建一个 ConfigMap 和一个 Secret（实际生产 Secret 不要把密码明文敲进 bash 历史！）
kubectl create configmap app-config -n demo \
  --from-literal=APP_ENV=staging \
  --from-literal=LOG_LEVEL=info

kubectl create secret generic db-secret -n demo \
  --from-literal=DB_PASSWORD='DemoOnly_ChangeMe!'

# 2. 亲眼验证：Secret 默认真的是 Base64，一秒就能解回来！！
kubectl get secret db-secret -n demo -o jsonpath='{.data.DB_PASSWORD}' | base64 -d; echo

# 3. 申请一块 PVC（kind 默认内置 local-path-provisioner StorageClass，会自动动态绑盘！）
cat << 'EOF' > /tmp/app-pvc.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: app-data-pvc
  namespace: demo
spec:
  accessModes:
    - ReadWriteOnce           # 单节点可读写（多节点同时读写需 ReadWriteMany，如 NFS/EFS）
  resources:
    requests:
      storage: 1Gi
EOF

kubectl apply -f /tmp/app-pvc.yaml
kubectl get pvc -n demo       # 注意绑定时机：若 StorageClass 是 WaitForFirstConsumer，需等有 Pod 挂载时才会变 Bound！
```

#### 新手最容易踩的坑
1. **把 `Secret` YAML 提交到 Git 仓库还洋洋得意觉得“反正加密成乱码了”**：Base64 不是加密！立刻会被泄露扫描抓个正着！
2. **看到 PVC 一直是 `Pending` 就以为坏了**：如果是云上或 `kind` 默认的 `WaitForFirstConsumer` 延迟绑定策略，它只是在贴心地等“真有 Pod 要用它且确定了住哪个节点”才建盘绑定，防止盘建在 A 可用区、Pod 跑在 B 可用区挂不上！
3. **修改了 ConfigMap，以环境变量注入的 Pod 没自动更新**：环境变量只在 Pod 启动瞬间读取一次，改完必须滚动重启 Deployment（`kubectl rollout restart deploy/xxx`）！

#### 小练习与思考
1. 在 `ReadWriteOnce (RWO)`、`ReadOnlyMany (ROX)`、`ReadWriteMany (RWX)` 三种访问模式中，如果你有一个 `Deployment` 开了 3 个副本分布在 3 台不同服务器上，且 3 个副本需要**同时往同一个共享上传目录写入用户图片**，应该选哪一种（或改用什么更好的云方案）？
2. 执行 `echo -n "hello123" | base64` 再解码回来，深刻记住 Secret 的默认性质。

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 共享同时写入必须选 **`ReadWriteMany (RWX)`**（如 NFS/EFS/CephFS）；但**在现代云原生架构里，更推荐直接把用户图片存进对象存储（OSS/S3）**，应用完全无状态化！
2. 编码后是 `aGVsbG8xMjM=`，`echo "aGVsbG8xMjM=" | base64 -d` 一秒变回 `hello123`。所以一定要配合 RBAC 最小权限、etcd 静态加密与外部密钥管理方案！

</details>

---

### 第 69 课：健康检查、自动扩缩（HPA）与滚动更新/回滚
> **标签**：必学 | **里程碑**：M3

#### 一句话搞懂
**K8s 靠三种“医生体检探针”保证流量绝不打给生病的 Pod，靠 `RollingUpdate` 做到发版零停机，靠 `HPA` 在晚高峰自动加人手——坏了还能一秒钟 `rollout undo` 时光倒流！**

#### 核心知识（大白话精讲）
**面试必考！三种健康检查探针（Probes）**：

| 探针名称 | 问的问题 | 体检失败怎么办 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **`startupProbe`（启动探针）** | “你启动完热身好了吗？” | 等不到就重启 | 启动极慢的老 Java 应用（未通过前不让下面两个探针误杀！） |
| **`livenessProbe`（存活探针）** | “你还活着还是死锁假死了？” | **直接杀掉重启容器！** | 检测死循环、假死进程 |
| **`readinessProbe`（就绪探针）** | “你准备好接待客人了吗？” | **暂时从 Service 摘掉流量（不重启！）** | 启动初始化中、临时连不上依赖时别往它导流量 |

**零停机滚动更新（Rolling Update）**：  
两个控制节奏的旋钮：
- **`maxUnavailable: 0`**（更新期间最少保持原定可用副本数，不降容！）；
- **`maxSurge: 1`**（更新期间最多额外多起 1 个新 Pod，等它通过 **`readinessProbe`** 后再安全删 1 个旧 Pod！）。

**HPA（Horizontal Pod Autoscaler，水平自动扩缩）**：  
盯着 Pod 的 CPU/内存平均使用率（需要集群装了 **`metrics-server`**！）。比如规则写“CPU 超过 70% 就自动扩容，最多 10 份，最少 2 份”，流量高峰再也不用半夜爬起来手动改副本数！

#### 动手实操 / 真实示例
> **运行环境**：延续 `demo` 命名空间。亲手演练一次“升级镜像 → 故意写错版本 → 一秒回滚！”

```bash
cat << 'EOF' > /tmp/web-ha.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-deploy
  namespace: demo
spec:
  replicas: 3
  revisionHistoryLimit: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.30-alpine
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 2
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 5
            periodSeconds: 10
          resources:
            requests:
              cpu: "50m"
              memory: "64Mi"
            limits:
              cpu: "200m"
              memory: "128Mi"
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web-hpa
  namespace: demo
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web-deploy
  minReplicas: 2
  maxReplicas: 8
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
EOF

kubectl apply -f /tmp/web-ha.yaml
kubectl rollout status deploy/web-deploy -n demo

# 故意把镜像改成一个不存在的坏版本（模拟线上发版事故！）
kubectl set image deploy/web-deploy nginx=nginx:99.99-bad -n demo
kubectl get pods -n demo               # ⭐ 注意：因为 maxUnavailable: 0，原来的 3 个健康旧 Pod 全都稳稳活着，用户零影响！

# 查看发布历史并一秒回滚到上一个好版本！
kubectl rollout history deploy/web-deploy -n demo
kubectl rollout undo deploy/web-deploy -n demo
kubectl rollout status deploy/web-deploy -n demo
```

#### 新手最容易踩的坑
1. **给 `livenessProbe` 检测了外部数据库连通性**：结果数据库临时抖动 5 秒，K8s 误以为 20 个 API Pod 全死锁了，把它们**同时全部重启**，引发雪崩！**铁律：`livenessProbe` 只查进程自身是否卡死；依赖外部服务状态放在 `readinessProbe`（摘流量不重启）！**
2. **配了 HPA 却忘了在 Deployment 里写 `resources.requests.cpu`**：HPA 算不出利用率百分比，会一直显示 `<unknown>/70%` 根本不扩缩！
3. **发版配了 `readinessProbe` 却还是丢少量请求**：结合第 49 课——容器还要处理好优雅停机（`SIGTERM`）或配 `preStop: sleep 5` 让转发规则同步完再退！

#### 小练习与思考
1. 如果一个新版本的 Pod 镜像本身没问题，但里面的代码刚启动时要花 20 秒预热缓存，期间访问 `/health` 会返回 503。你应该配 `livenessProbe`、`readinessProbe` 还是配合 `startupProbe`？为什么？
2. 执行上面“故意改坏镜像”演练时，为什么线上 3 个老 Pod 一个都没有挂掉？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 先配 `startupProbe`（容忍前 30～60 秒预热不被 `livenessProbe` 误杀），再配 `readinessProbe`（预热完成返回 200 前不给它转入真实用户流量）。
2. 因为设置了 `maxUnavailable: 0` 且新起的那 1 个 Pod 始终拉镜像失败未能通过 `readinessProbe`，K8s 绝不会杀掉任何健康的旧 Pod！

</details>

---

### 第 70 课：资源配额（Requests/Limits/QoS）与调度规则
> **标签**：刚需补课 | **里程碑**：M3

#### 一句话搞懂
**`requests` 是订餐厅时“保证留给我的最小座位数”（决定调度到哪台机器），`limits` 是“吃多了就赶我走的天花板”；而节点标签、亲和性与污点容忍就是 K8s 安排“谁住豪华套房、谁住 GPU 专机”的选房规则！**

#### 核心知识（大白话精讲）
**1. `requests` vs `limits`**：
- **`requests`（保底请求）**：**Scheduler 调度员只看它！** 节点剩余可用内存 ≥ Pod 的 `requests.memory` 才允许住进去。
- **`limits`（硬上限）**：
  - 超过 **CPU limit**：不会死，但会被内核强行**节流降速（CPU Throttling）**，接口莫名其妙延迟变高！
  - 超过 **Memory limit**：毫不留情立刻 **`OOMKilled`（退出码 `137`）**！

**2. 节点内存紧张时谁先被踢出去？——三大 QoS 服务质量等级（面试必考！）**：
K8s 不用你手填等级，它会自动根据你的 `requests`/`limits` 算出来：
1. **`Guaranteed`（最高级，VIP 保底）**：所有容器的 `cpu` 和 `memory` 都设置了且 **`requests == limits`** → 最后才会被杀！（核心数据库首选）
2. **`Burstable`（中间级，弹性户）**：设了部分资源或 `requests < limits` → 中间被踢。
3. **`BestEffort`（最低级，蹭座户）**：`requests` 和 `limits` **全没设** → **资源一紧第一个开刀驱逐它！**

**3. 调度规则三板斧（决定 Pod 住哪台工人节点）**：
- **`nodeSelector`**：最简单的硬条件（比如节点打上 `disk=ssd`，Pod 写 `nodeSelector: {disk: ssd}`）。
- **亲和性 / 反亲和性（Affinity / Anti-Affinity）**：更灵活！比如 **“同一个 `web` 的 3 个副本尽量分散住到不同物理机上（反亲和性）”**，防止一台机器挂了全团灭！
- **污点与容忍（Taints & Tolerations）**：节点贴一张“排斥贴纸（污点）”（比如 GPU 节点贴 `gpu=true:NoSchedule`），**普通 Pod 一律不准住进来！** 只有脸上贴着对应“通行证（容忍 `tolerations`）”的 AI 训练 Pod 才能住进去！

#### 动手实操 / 真实示例
> **运行环境**：`kind` 多节点集群（`lab-worker`、`lab-worker2`）。

```bash
# 1. 给其中一个工人节点贴上标签和污点（演练专用机隔离！）
kubectl label node lab-worker disk=ssd
kubectl taint node lab-worker workload=gpu:NoSchedule

# 2. 查看节点标签与污点
kubectl describe node lab-worker | grep -E "Labels:|Taints:" -A 3

# 3. 编写一个带“Guaranteed QoS”和“容忍污点 + 反亲和性”理念的示例 Pod
cat << 'EOF' > /tmp/vip-pod.yaml
apiVersion: v1
kind: Pod
metadata:
  name: vip-worker
  namespace: demo
spec:
  nodeSelector:
    disk: ssd                     # 只去带 ssd 标签的节点
  tolerations:                    # 持有通行证，可以住进带 workload=gpu 污点的节点！
    - key: "workload"
      operator: "Equal"
      value: "gpu"
      effect: "NoSchedule"
  containers:
    - name: app
      image: nginx:1.30-alpine
      resources:                  # requests == limits -> 自动获得最高级 Guaranteed QoS！
        requests:
          cpu: "100m"
          memory: "128Mi"
        limits:
          cpu: "100m"
          memory: "128Mi"
EOF

kubectl apply -f /tmp/vip-pod.yaml
kubectl get pod vip-worker -n demo -o wide
kubectl get pod vip-worker -n demo -o jsonpath='{.status.qosClass}'; echo  # 输出 Guaranteed!

# 【演示完记得把污点去掉（结尾加减号 -），免得影响后续练习调度！】
kubectl taint node lab-worker workload=gpu:NoSchedule-
```

#### 新手最容易踩的坑
1. **把所有 Pod 都不设 `requests`/`limits`（全成 `BestEffort`）**：一个失控容器就能吃爆整台节点内存，引发连环驱逐！同时可以用命名空间级 **`LimitRange`** 和 **`ResourceQuota`** 强制兜底。
2. **盲目把 CPU `limits` 卡得极死（如 `100m`）**：哪怕宿主机 CPU 非常闲，应用启动瞬间或 GC 也会被强行节流卡顿，很多团队生产上对延迟敏感服务会**谨慎放宽或按压测设 CPU limit**，但 **Memory 必须有合理限额！**
3. **打完污点发现之前跑的 Pod 怎么还在**：`NoSchedule` 只拦“以后新来的”，已经住进去的不会被赶走（`NoExecute` 才会把没容忍的旧 Pod 也踢出去！）。

#### 小练习与思考
1. 如果 K8s 集群里的 `control-plane` 节点默认也贴着 `node-role.kubernetes.io/control-plane:NoSchedule` 污点，请问这起什么保护作用？
2. 某线上数据库 Pod 因为没写 `requests` 被节点 OOM 优先驱逐了。应该怎么改资源字段才能让它升级成最高级的 **`Guaranteed`**？

<details><summary>点击查看参考答案 / 排查思路</summary>

1. 防止普通业务 Pod 被调度到总指挥部控制平面节点上抢占资源，保护 `kube-apiserver` 和 `etcd` 的绝对稳定！
2. 为该 Pod 里**所有容器**同时设置 `cpu` 和 `memory` 的 `requests` 和 `limits`，并且保证 **`requests.cpu == limits.cpu`** 且 **`requests.memory == limits.memory`**。

</details>
