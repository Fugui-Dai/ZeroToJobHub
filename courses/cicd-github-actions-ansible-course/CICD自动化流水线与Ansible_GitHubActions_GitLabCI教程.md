# CI/CD 自动化流水线与 Ansible 配置管理：GitHub Actions / GitLab CI / 安全发布

> **官方直链**（适配基线：`GitHub Actions · GitLab CI · Ansible Core` · 核验 `2026-12`）：[GitHub Actions 文档](https://docs.github.com/en/actions) · [GitLab CI/CD 文档](https://docs.gitlab.com/ee/ci/) · [Ansible 官方文档](https://docs.ansible.com/) · [Actionlint 校验器](https://github.com/rhysd/actionlint)
> *安全红线：**绝对禁止**在 CI 日志里 `echo $SECRET`；使用 **最小 `permissions`**、固定第三方 Action 的 **commit SHA**（防供应链投毒！），云端部署优先走 **OIDC 短期令牌** 而非永久 AK/SK！*

## 阶段一：CI/CD 与安全流水线（第 1–10 课）
### 第 1 课 `【核心必学】` 告别手工 SSH 上传 Jar/Dist 打包！CI vs CD vs Continuous Deployment
### 第 2 课 `【核心必学】` 一键生成：你的项目标准 GitHub Actions YAML
> 💡 **交互工具提示**：请在离线 HTML 版本中直接体验内置交互工具 `cicd_pipeline_builder`。
### 第 3 课 `【核心必学】` Workflow 四大概念：`on` 触发、`jobs`、`steps`、Runner 环境
### 第 4 课 `【核心必学】` PR 质量门禁：Lint + 单元测试 + 类型检查 + 安全扫描（不过不许合！）
### 第 5 课 `【核心必学】` 依赖缓存（Cache）与并发取消（`concurrency` 防旧构建覆盖新发布！）
### 第 6 课 `【核心必学】` **供应链安全**：固定 Action SHA、防 `pull_request_target` 提权、Trivy 镜像漏洞扫
### 第 7 课 `【核心必学】` **OIDC 无密钥登录云厂商**（AWS/阿里云/GCP），彻底淘汰长期硬编码 AK/SK！
### 第 8 课 `【核心必学】` 多阶段 Docker 构建与镜像不可变 Tag（用 Git SHA，别只用 `:latest`！）
### 第 9 课 `【核心必学】` 环境审批保护（Staging 自动上，Prod 需人工点 Approve！）
### 第 10 课 `【核心必学】` GitLab CI（`.gitlab-ci.yml`）对照与私有 Runner 隔离

## 阶段二：Ansible 批量服务器幂等自动化（第 11–18 课）
### 第 11 课 `【核心必学】` 为什么配 10 台服务器别再挨台 SSH 敲命令？Ansible 免 Agent SSH 哲学
### 第 12 课 `【核心必学】` **核心灵魂：幂等性（Idempotency）**——连跑 10 次结果一模一样！
### 第 13 课 `【核心必学】` `Inventory` 清单（prod/staging 分组）与 `Playbook` 最小样板
```yaml
- name: 配置 Nginx 并确保运行
  hosts: web
  become: true
  tasks:
    - name: 安装 nginx
      ansible.builtin.apt: { name: nginx, state: present, update_cache: true }
    - name: 启动并开机自启
      ansible.builtin.service: { name: nginx, state: started, enabled: true }
```
### 第 14 课 `【核心必学】` Roles 目录分层、Jinja2 模板与 Handlers（仅配置变化时 reload Nginx！）
### 第 15 课 `【核心必学】` **`Ansible Vault`** 加密敏感变量（密文才能安心进 Git！）
### 第 16 课 `【核心必学】` 先演习再真改：**`--check --diff`** 干跑预览！
### 第 17 课 `【核心必学】` 分批滚动更新（`serial: 2`）与失败自动回滚
### 第 18 课 `【核心必学】` Terraform（建云资源）+ Ansible（配机内软件）+ Docker/K8s（跑业务）分工图

## 阶段三：发布回滚与工程规范（第 19–24 课）
### 第 19 课 `【核心必学】` 发布回滚 3 分钟演练（代码可逆 ≠ 数据库迁移可逆！先做 Expand-Contract！）
### 第 20 课 `【核心必学】` 语义化版本、Changelog 自动生成与制品留痕
### 第 21 课 `【核心必学】` Secret Scanning（防不小心把 `.env` 提交 GitHub）
### 第 22 课 `【核心必学】` Monorepo 增量只构建变更子项目（路径过滤 `paths:`）
### 第 23 课 `【核心必学】` CI 构建提速 5 招（矩阵并行/层缓存/只跑受影响测试）
### 第 24 课 `【核心必学】` 毕业实战：给一个后端仓库配齐 PR 门禁 + 镜像扫描 + 一键发布脚本

<details>
<summary>自测：为什么生产 CI 流水线拉取 Docker 镜像并部署时，强烈推荐用精确 Git Commit SHA 标签而非 :latest？</summary>
:latest 是可变标签，会悄无声息被新构建覆盖，导致同一份 K8s/部署配置在不同节点拉出不同版本且无法 100% 精准回滚；用 Git SHA 或镜像 digest 才能保证构建可复现与秒级精确回滚。
</details>

<details>
<summary>自测：在 GitHub Actions 中使用第三方 Action 时，为什么高安全项目推荐钉死完整的 commit SHA 而不是 @v4？</summary>
Tag（如 @v4）可以被仓库所有者或被盗账号强行挪动指向恶意代码，进而窃取流水线里的部署密钥；钉死 40 位 commit SHA 能锁住不可变的源码版本。
</details>

## 附录 A：核心区分
- **Terraform**：声明式创建云基础设施（VPC / RDS / 负载均衡）；
- **Ansible**：幂等配置虚拟机内系统与软件；
- **GitHub Actions / GitLab CI**：驱动代码检查、测试、构建与发布流水线。
## 附录 B：配套衔接
- 上下游对接：[《Git 版本控制》](../git-maven-gradle-course/Git_Maven_Gradle_零基础到协作教程.html) · [《云架构 IaC 与灾备》](../cloud-arch-iac-finops-course/云架构与基础设施实战_DNS_CDN_LB_VPC_Terraform_灾备_FinOps教程.html) · [《Kubernetes 与 SRE》](../kubernetes-sre-course/Kubernetes_CICD与SRE可观测性实战教程.html)

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. CI 安全底线：第三方 GitHub Action 生产仓库建议**钉死 40 位 commit SHA** 而非 `@v4`；云部署优先用 **OIDC 短期令牌**，绝不塞长期永久 AK/SK！
2. 镜像发布别用 `:latest`（无法精准回滚！），用 **不可变 Git SHA 标签**；记得加 `concurrency: cancel-in-progress: true` 防连推 3 次旧构建反覆盖新版本！
3. 跑 Ansible 改生产机前永远先 **`--check --diff`** 干跑预览变动，再用 `serial: 2` 分批滚动发布。

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：CI 流水线直接引用了未知第三方 Action `@main` 导致供应链偷私钥、把生产 SSH 密码明文写在 Playbook、Ansible 脚本不幂等跑两遍把配置写重两份。救火顺序：① 立刻轮换疑似泄露 Secrets 并把 Action 钉死到完整 commit SHA；② 敏感变量移入 Secrets / Vault；③ 改用 Ansible 内置声明式模块保证幂等。

### 三、随身工具箱与老手组合口诀
- actionlint（本地毫秒级抓出 GitHub Actions YAML 语法与安全隐患）
- act（在本地 Docker 里直接跑一遍 GitHub Actions 不用盲推 PR！）
- Ansible Vault + Trivy（变量加密入 Git + 镜像/依赖漏洞门禁）

> **组合用法口诀**：CI 坚持「lint → test → build → 安全扫描 → 制品晋级」→ 流水线权限遵循 `permissions: contents: read` 最小授权 → Ansible 改前必跑 `--check --diff`。

### 四、「一招验真」带徒弟自检
- **通关动作**：写一段最小 GitHub Actions 或 Ansible 任务，连续执行两次证明第二次状态为 `ok`（`changed=0`）且全程无明文密钥落入 Git。
