# 附录：随时翻查的口袋宝典

---

## 附录 A：零基础核心名词总词典（一句话大白话）

| 名词 | 一句话大白话解释 | 对应课程 |
| :--- | :--- | :--- |
| **OS（操作系统）** | 电脑大管家（Windows、macOS、Ubuntu、Android） | 第 1 课 |
| **开源 / 闭源** | 配方公开可免费看改 / 配方保密只给成品 | 第 1 课 |
| **Linux 内核（Kernel）** | 真正管硬件的“发动机”，本身无桌面 | 第 1 课 |
| **发行版（Distro）** | 发动机 + 桌面 + 软件打包好的完整系统（如 Ubuntu） | 第 1 课 |
| **LTS** | 长期支持版，主打稳定省心，学习工作首选 | 第 1 课 |
| **GUI / CLI** | 鼠标点图标 / 黑框框敲文字命令 | 第 1 课 |
| **终端 / Shell（`bash`）** | 打字的窗口（电话机） / 听懂并执行命令的程序（客服） | 第 1 课 |
| **CPU / RAM / SSD** | 厨师 / 断电清空的菜板 / 断电不丢的冰箱（快抽屉） | 第 2 课 |
| **`amd64` / `arm64`** | 普通电脑芯片（Intel+AMD 全选它） / 手机、苹果 M 芯片等 | 第 2 课 |
| **虚拟机（VM）** | 大电脑里隔出的独立小电脑，弄崩不伤外面 | 第 2、4 课 |
| **根目录 `/` 与 家目录 `~`** | 唯一总入口 / 你的私人房间 `/home/用户名` | 第 7 课 |
| **绝对路径 / 相对路径** | 从 `/` 算起的完整地址 / 从当前站位算起的简称 | 第 8 课 |
| **管道符 `\|`** | 把左边命令结果像水管一样直接喂给右边命令 | 第 10 课 |
| **`root` / `sudo`** | 最高权限大老板 / 普通人临时借用一次老板权限 | 第 12 课 |
| **`inode`** | 文件的“目录编号牌”，用光了也会报磁盘已满 | 第 13 课 |
| **软链接 / 硬链接** | 快捷方式（删原失效） / 同一个 `inode` 贴两个门牌 | 第 13 课 |
| **信创 / openEuler / 麒麟** | 国内政企常用的 Linux 发行版，核心与 Ubuntu 通用 | 第 15 课 |
| **进程 / PID / 信号** | 跑起来的程序 / 工号 / 给它的通知（15 优雅、9 强杀） | 第 16 课 |
| **`systemd`** | 系统总管家（PID 1），管开机自启、后台服务与日志 | 第 17 课 |
| **GRUB / `initramfs`** | 开机启动选单 / 临时加载驱动的小系统 | 第 18 课 |
| **挂载（`mount`）** | 把新硬盘“挂”到某个空文件夹下才能使用 | 第 19 课 |
| **LVM / Swap** | 可在线扩容的“硬盘水池” / 救急用的硬盘虚拟内存 | 第 19 课 |
| **`crontab` / `logrotate`** | 服务器定时闹钟 / 自动切割压缩旧日志防爆盘 | 第 20 课 |
| **环境变量 `PATH`** | 告诉系统敲命令时去哪些文件夹翻找 | 第 21 课 |
| **IP / 网关 / DNS / 端口** | 门牌号 / 小区出口 / 域名电话本 / 屋里的房间号 | 第 24 课 |
| **TCP / UDP** | 必达可靠的挂号信 / 极速不保证回执的大喇叭 | 第 24 课 |
| **反向代理 / 负载均衡** | 前台替后端接待并保护 / 把人流平分给多个窗口 | 第 28 课 |
| **OOM Killer** | 内存彻底撑爆时，系统被迫挑个进程杀掉自保 | 第 30 课 |
| **Load Average** | 系统忙碌排队指数（要结合 CPU 核数和 IO 一起看） | 第 31 课 |
| **消息队列（MQ）** | 餐厅取餐排队小票机，防瞬间高并发挤爆后台 | 第 32 课 |
| **CDN / WAF** | 家门口缓存便利店加速 / 挡在网站门口的智能安检门 | 第 32 课 |
| **Docker / Podman** | 集装箱模具与实例（Podman 无守护进程、默认 Rootless） | 第 35、36 课 |
| **Namespace / Cgroups / eBPF** | 容器“隔离墙”与“限额表” / 内核级观测网络安全技术 | 第 31、36 课 |
| **Ansible / 幂等性** | SSH 批量指挥几十台机器 / 执行 1 遍和 100 遍结果一致 | 第 37 课 |
| **Prometheus / Grafana** | 指标档案库（心电图记录） / 可视化监控大屏 | 第 38 课 |
| **CI/CD / 灰度发布** | 自动测试构建上线流水线 / 先放 5% 用户试用防全崩 | 第 39 课 |
| **VPC / 安全组 / OSS / RDS** | 云上私密小区 / 云防火墙 / 便宜对象存储 / 托管数据库 | 第 40 课 |
| **K8s（Pod / Deployment / Service / Gateway API）** | 容器调度中心：最小包装 / 监工 / 固定入口 / 新一代路由网关 | 第 42 课 |
| **备份 3-2-1 / RPO / RTO** | 3 份 2 介质 1 异地 / 容忍丢多久数据 / 多久恢复上线 | 第 43 课 |
| **Terraform / OpenTofu / GitOps** | 用代码搭云机房（OpenTofu 为开源分支） / 线上自动对齐 Git 仓库 | 第 51、53 课 |
| **CUDA / 量化** | 让 AI 借用显卡飞算的桥梁 / 压缩大模型省显存 | 第 59、61 课 |
| **OWASP Top 10** | 全球公认最常见的 10 类网页安全漏洞清单 | 第 62 课 |
| **交叉编译 / 设备树** | 在 PC 提前造好芯片程序 / 描述电路板硬件接线的说明书 | 第 67、68 课 |

---

## 附录 B：一页纸高频 Linux 命令速查卡

| 场景 | 命令 | 一句话作用 |
| :--- | :--- | :--- |
| **看帮助** | `命令 --help` / `man 命令` | 看用法 / 看完整官方手册（`q` 退出） |
| **目录跳转** | `pwd` / `ls -lah` / `cd ..` / `cd ~` / `cd -` | 看位置 / 详列含隐藏 / 上层 / 回家 / 回上个目录 |
| **增删改搬** | `mkdir -p` / `touch` / `cp -r` / `mv` / `rm -r` | 建目录 / 建空文件 / 复制 / 搬家改名 / 删除（慎用！） |
| **找文件** | `find /路径 -name "*.log" -size +10M` | 按名字和大小精准找文件 |
| **看文本** | `cat` / `less` / `head -n 20` / `tail -f` | 短文件 / 翻大书 / 看头 / 实时盯滚动日志 |
| **筛改统** | `grep -rn` / `sed -i.bak` / `awk '{print $1}'` | 搜索 / 替换 / 按列提取 |
| **压缩传输** | `tar -czvf` / `tar -xzvf` / `rsync -avzP` | 打包压缩 / 解压 / 增量同步传文件 |
| **权限账号** | `sudo` / `chmod 755` / `chown user:group` | 借老板权 / 改权限 / 改主人和组 |
| **软件安装** | `sudo apt update && sudo apt install -y 包名` | 刷目录并装软件（红帽系换 `dnf`） |
| **进程服务** | `ps aux \| grep 名` / `htop` / `kill PID` / `systemctl status` | 找进程 / 实时看 / 优雅关 / 查服务 |
| **磁盘空间** | `df -h` / `df -i` / `du -sh /*` / `lsblk -f` | 容量 / inode / 谁最大 / 硬盘分区图 |
| **网络排错** | `ip a` / `ss -tlnp` / `curl -Iv` / `dig` / `ufw status` | IP / 监听端口 / 测网页 / 查 DNS / 防火墙 |
| **性能内存** | `uptime` / `free -h` / `iostat -xz 1` / `lsof +L1` | 负载 / 真实可用内存(`available`) / 硬盘瓶颈 / 未释放已删文件 |
| **容器集群** | `docker ps` / `docker logs -f` / `docker compose up -d` / `kubectl get pods` | 查容器 / 看日志 / 一键拉起 / 看 K8s Pod |

---

## 附录 C：真实学习时间规划表（拒绝焦虑，踏实通关）

按**每天亲手敲代码**估算（真正的“精通”是在工作里遇到真实用户和故障后用 **1–3 年**磨出来的，这套课稳稳把你送到**能找工作、上手干活**的水平）：

| 里程碑 | 每天 1.5–2 小时 | 每天 3–4 小时 | 达到的能力 |
| :--- | :--- | :--- | :--- |
| **第 1–15 课（入门）** | 约 1 个月 | 约 2–3 周 | 熟练操作 Ubuntu 命令行，不惧报错与不同发行版 |
| **第 16–32 课（熟练）** | 累计 3–4 个月 | 累计 2 个月 | 能独立管服务器、搭网站、配数据库、排查常见故障 |
| **第 33–50 课（可求职）** | 累计 6–9 个月 | 累计 3.5–5 个月 | 具备容器/自动化/云/监控能力 + 完整毕业项目，可投入门岗 |
| **第 51–68 课（选 1 条）** | 再加 2–4 个月 | 再加 1–2 个月 | 形成差异化岗位优势，冲击更高薪或细分专业方向 |

---

## 附录 D：10 个零基础动手闯关实验（做完才算真学会！）

> 强烈建议在你的练习目录 `~/linux-labs-practice`（或虚拟机）里亲手敲一遍！每关先自己想，再点开参考答案核对。

1. **实验 1（目录与批量建文件）**：用一条命令创建 `~/linux-labs-practice/proj/{src,logs,backup}` 三个子目录，并在 `src` 下建一个空文件 `app.py`。
   > **参考答案**：`mkdir -p ~/linux-labs-practice/proj/{src,logs,backup} && touch ~/linux-labs-practice/proj/src/app.py`（花括号 `{}` 叫大括号展开，超省力！）。
2. **实验 2（权限排查）**：新建脚本 `run.sh` 写上 `echo "OK"`，直接执行 `./run.sh` 报 `Permission denied`——修好它并跑出 `OK`。
   > **参考答案**：先 `chmod +x run.sh`（或 `chmod 755 run.sh`），再 `./run.sh`。
3. **实验 3（管道统计日志）**：利用第 10 课生成的 `~/linux-lab/access.log`，找出**所有非 `200` 的请求行**，并统计一共出现了多少条。
   > **参考答案**：`grep -v " 200$" ~/linux-lab/access.log | wc -l`（去掉 `-l` 可以顺便把具体行打印出来确认）。
4. **实验 4（正则抓报错）**：用 `grep -E` 从 `access.log` 中找出所有 **`4xx` 或 `5xx`** 的行（不要误匹配 IP 里的数字！）。
   > **参考答案**：`grep -E ' [45][0-9]{2}$' ~/linux-lab/access.log`。
5. **实验 5（配置对比 `diff`）**：把 `access.log` 复制一份为 `access_v2.log`，用 `sed` 把 `500` 预览改成 `502` 存入新文件，用 `diff -u` 一眼看出改动行。
   > **参考答案**：`sed 's/500$/502/' access.log > access_v2.log && diff -u access.log access_v2.log`。
6. **实验 6（修复 Windows 脚本报错）**：在脚本里人为制造 `\r\n` 换行符模拟报错，用命令检查并用 `sed` 或 `dos2unix` 修好。
   > **参考答案**：`printf '#!/bin/bash\r\necho hi\r\n' > bad.sh && file bad.sh`（会看到 `CRLF line terminators`）；用 `sed -i 's/\r$//' bad.sh` 或 `dos2unix bad.sh` 修复后 `bash bad.sh` 正常输出 `hi`。
7. **实验 7（打包与校验不解压偷看）**：把 `~/linux-labs-practice/proj` 打包成 `proj.tar.gz`，**不解压**的前提下列出包里的所有文件路径。
   > **参考答案**：`tar -czf proj.tar.gz -C ~/linux-labs-practice proj && tar -tzf proj.tar.gz`。
8. **实验 8（软链接与删除测试）**：建文件 `origin.txt` 写 `hello`，建软链接 `slink` 和硬链接 `hlink` 指向它；删除 `origin.txt` 后分别 `cat` 两个链接观察现象。
   > **参考答案**：`cat slink` 报 `No such file or directory`（死链失效）；`cat hlink` 依然正常输出 `hello`（共享 `inode`！）。
9. **实验 9（进程与后台管理）**：在后台启动一个 `sleep 300 &` 任务，用 `ps` 找出它的 PID，再用优雅 `kill` 终止它。
   > **参考答案**：`sleep 300 &` → `pgrep -a sleep`（或 `ps aux | grep sleep`）查 PID → `kill <PID>` 结束。
10. **实验 10（端口与本地 Web 验证）**：用 Python 一行命令临时在 `127.0.0.1:18080` 起一个迷你网页，另开终端用 `ss -tlnp` 和 `curl -I` 验证，测完 `Ctrl+C` 关掉。
    > **参考答案**：终端 1：`python3 -m http.server 18080 --bind 127.0.0.1`；终端 2：`sudo ss -tlnp | grep 18080` 和 `curl -I http://127.0.0.1:18080`。

---

## 附录 E：12 条“新手危险命令黑名单”（一页贴墙保命版）

> **⚠️ 下面每一条都能让你一秒重装系统、丢光数据或把自己关在门外！只用来“认脸避雷”，绝对不要在真实电脑上试运行！**

| # | 危险操作形态 | 惨痛后果 | 安全替代习惯 |
| :--- | :--- | :--- | :--- |
| 1 | `rm -rf /` 或 `rm -rf /*` | **瞬间清空整个系统所有文件** | 删前必 `pwd`，先用 `ls` 预览目标 |
| 2 | `rm -rf $DIR/*`（未检查 `$DIR`） | 万一 `$DIR` 为空，变相变成 `rm -rf /*`！ | 脚本加 `set -u` 并写 `${DIR:?}` 判空 |
| 3 | `chmod -R 777 /` 或任意业务目录 | 权限全裸奔，系统服务甚至直接拒绝工作（如 SSH） | 按最小权限设 `755` / `644` / `600` |
| 4 | `chown -R user:user /` | 改乱全系统文件主人，`sudo` 等核心命令全废 | 严禁对 `/` 或 `/etc` 递归 `chown` |
| 5 | `mkfs.ext4 /dev/sda`（写错盘符） | **格式化整块系统盘，数据归零** | 先 `lsblk -f` 核对三遍盘符和大小！ |
| 6 | `dd if=/dev/zero of=/dev/sda` | 用零直接抹平硬盘所有扇区，极其难恢复 | 同上，核对 `of=` 目标盘符！ |
| 7 | `命令 > /etc/重要配置`（少打一个 `>`） | 原本想追加，少打一个 `>` **直接清空整个配置！** | 养成追加永远用 `>>` 或 `tee -a`，改前先备份 |
| 8 | `curl http://陌生网址 \| sudo bash` | 盲目以最高老板权限运行别人代码，极易中木马 | 先下载保存文件，**肉眼看懂内容**再决定跑不跑 |
| 9 | `mv 文件夹 /dev/null` | 误以为是回收站，实际可能把数据搞坏/丢失 | 想扔的先移到 `~/trash_tmp/` 确认后再删 |
| 10 | `crontab -r`（和 `-e` 键挨着！） | **一键无提示清空全部定时任务！** | 先 `crontab -l > cron.bak` 备份；改任务只敲 `-e` |
| 11 | `DELETE FROM 表;` / `UPDATE 表 SET ...;` | 忘了写 **`WHERE`** 条件，瞬间清空/改乱整张生产表！ | 动手前先跑同条件 `SELECT` 看选中几行，或开事务 |
| 12 | `:(){ :\|:& };:`（Fork 炸弹） | 疯狂自我复制进程，瞬间把 CPU/内存卡死宕机 | 纯粹认识它的长相，**永远别好奇复制运行！** |

---

## 附录 F：免费权威学习资源与闯关练手网站清单

*(本书本身 100% 离线可用；当你以后有网时，可以按顺序配合下面这些**全球公认高质量且免费**的网站巩固手感！)*

| 资源名称 | 类型 | 为什么强力推荐 | 适合阶段 |
| :--- | :--- | :--- | :--- |
| **[Linux Journey](https://linuxjourney.com/)** | 互动入门教程 | 界面清爽，把命令、权限、进程拆成超短小卡片 | 第 1–20 课 |
| **[OverTheWire: Bandit](https://overthewire.org/wargames/bandit/)** | **SSH 闯关游戏** | 像玩密室逃脱一样，用真实 SSH 登录找密码进下一关，练完前 20 关命令行直接起飞！ | 第 8–23 课 |
| **[SadServers](https://sadservers.com/)** | **线上故障排查靶场** | 给你一台真坏掉的 Linux 云机器，限时修好（磁盘满、Nginx 报错、权限坑全都有！） | 第 24–49 课 |
| **[explainshell.com](https://explainshell.com/)** | **命令拆解神器** | 贴进任何看不懂的长命令，自动画线把每个参数翻译出来 | 全阶段 |
| **[Ubuntu 官方文档](https://documentation.ubuntu.com/)** | 官方权威手册 | 最准确的 Ubuntu 安装、服务器、安全配置参考 | 全阶段 |
| **[MDN HTTP 状态码与指南](https://developer.mozilla.org/zh-CN/docs/Web/HTTP)** | 中文权威文档 | 查 HTTP 方法、状态码、CORS 跨域、HTTPS 最清晰 | 第 24–28 课 |
| **[Kubernetes 官方中文文档](https://kubernetes.io/zh-cn/docs/home/)** | 中文权威手册 | 概念讲解配图极好，还有免费交互式教程 | 第 42、52 课 |
| **[Docker 官方文档](https://docs.docker.com/)** | 官方权威手册 | `Dockerfile` 与 `compose.yaml` 最佳实践源头 | 第 35–36 课 |

---

## 附录 G：30 分钟不跳步迷你综合实战（从零跑通 + 故意制造 `502` 救回来！）

> **强烈建议在你的 Ubuntu 练习机（WSL2 或虚拟机）里一行不跳亲手敲完！** 做完这一遍，你就能亲眼把 **Python 程序 + `systemd` 服务 + Nginx 反向代理 + `ss` 端口 + `journalctl` 日志 + `502` 故障排查** 全部串起来！

### 第 1 步：建项目目录并写一个带接口的 Python 小网站

```bash
sudo mkdir -p /opt/minidemo
sudo chown "$USER":"$USER" /opt/minidemo

cat << 'EOF' > /opt/minidemo/server.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/health":
            body = json.dumps({"status": "ok", "msg": "迷你后端运行正常！"}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
        else:
            body = "<h1>你好，这是我亲手部署的 Ubuntu 反向代理小站！</h1>".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 18000), Handler).serve_forever()
EOF
```

### 第 2 步：把它托管给 `systemd` 总管（后台常驻、挂了自动爬起来）

```bash
sudo tee /etc/systemd/system/minidemo.service << EOF
[Unit]
Description=Mini Demo Python Backend
After=network.target

[Service]
Type=simple
User=${USER}
WorkingDirectory=/opt/minidemo
ExecStart=/usr/bin/python3 /opt/minidemo/server.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now minidemo
sudo systemctl status minidemo --no-pager
```
- **你应该看到**：绿色的 `active (running)`！
- **验证端口和接口**：
  ```bash
  sudo ss -tlnp | grep 18000
  curl http://127.0.0.1:18000/api/health
  ```
  *(应该返回：`{"status": "ok", "msg": "迷你后端运行正常！"}`)*

### 第 3 步：装上 Nginx 做“总前台”，反向代理到 `18000`

```bash
sudo apt update && sudo apt install -y nginx

sudo tee /etc/nginx/sites-available/minidemo << 'EOF'
server {
    listen 8088;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:18000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/minidemo /etc/nginx/sites-enabled/minidemo
sudo nginx -t
sudo systemctl reload nginx
```
- **你应该看到**：`nginx: configuration file /etc/nginx/nginx.conf test is successful`。
- **从前台 8088 访问（模拟真实用户）**：
  ```bash
  curl -i http://127.0.0.1:8088/api/health
  ```
  *(应该看到 `HTTP/1.1 200 OK` 以及 `Server: nginx/...` 和后端 JSON 内容！)*

### 第 4 步：亲手制造一次经典的 **`502 Bad Gateway`** 并查日志救回来！

```bash
# ① 故意停掉后端程序，模拟进程崩溃！
sudo systemctl stop minidemo

# ② 再次从 Nginx 前台访问（亲眼见证 502！）
curl -i http://127.0.0.1:8088/api/health

# ③ 像真运维一样去翻 Nginx 报错日志找元凶！
sudo tail -n 5 /var/log/nginx/error.log
```
- **你应该看到**：`502 Bad Gateway`，且日志里明明白白写着 `connect() failed (111: Connection refused) while connecting to upstream, upstream: "http://127.0.0.1:18000/api/health"`！
- **④ 修复恢复**：
  ```bash
  sudo systemctl start minidemo
  curl -i http://127.0.0.1:8088/api/health   # 瞬间恢复 200 OK！
  ```

### 第 5 步：实验完干干净净清理现场（好习惯！）

```bash
sudo systemctl disable --now minidemo
sudo rm -f /etc/systemd/system/minidemo.service
sudo systemctl daemon-reload
sudo rm -f /etc/nginx/sites-enabled/minidemo /etc/nginx/sites-available/minidemo
sudo nginx -t && sudo systemctl reload nginx
sudo rm -rf /opt/minidemo
```

---

> **v3.0 终极封版寄语**：到这里，这本书已经把**零基础扫盲 → 核心基本功 → 系统/网络/数据库/安全 → 容器/云/AI → 架构规范 → 毕业项目/工单/面试 → 5 大方向专修 → 实验/黑名单/实战演练**全部收齐。**不要再纠结“还缺啥知识”了——合上目录，打开你的练习机，从第 3 课开始敲下第一行命令吧！坚持 6 个月后的你，一定会感谢今天的自己！**
