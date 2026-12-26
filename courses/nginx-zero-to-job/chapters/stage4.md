# 阶段四：日志排查与脚本自动化（第 20~22 课）

> 真正把“会装软件的新手”和“能独当一面的运维”拉开差距的，是排查问题的速度和让电脑替你干活的能力。

## 第 20 课：十万行日志一秒找答案（`grep`/`sed`/`awk`） 【求职必学】

**本课目标**：掌握运维面试超高频的“日志分析三剑客”。

管道符 **`|`** 就像流水线：把左边命令的输出，直接交给右边继续加工。

### 一、三大神器核心用法
```bash
# 1. grep：找包含关键词的行
grep "502" /var/log/nginx/access.log          # 找出所有 502 请求
grep -i "error" /var/log/nginx/error.log      # -i 忽略大小写
grep -v "200" access.log                      # -v 反向筛选（排除 200 的）
grep -c "404" access.log                      # -c 直接统计有多少行
grep -E "502|504" access.log                  # -E 支持正则“或”

# 2. awk：按空格分列提取和计算（默认第 1 列是 $1，最后一列是 $NF）
awk '{print $1}' access.log                   # 打印所有访客 IP（通常在第 1 列）
awk '$9 == 502 {print $1, $7}' access.log     # 找出所有状态码为 502 的 IP 和 URL

# 3. sed：批量查找替换（常用改配置）
sed -i 's/old_domain/new_domain/g' demo.conf     # Linux (GNU sed)：直接改文件
sed -i '' 's/old_domain/new_domain/g' demo.conf  # Mac (BSD sed)：-i 后必须多加一个空引号 ''！
sed -n '10,20p' access.log                       # 只看第 10 到第 20 行
```
> **三平台提示**：Mac 终端自带的 `sed` 是 BSD 版本，`sed -i` 不加 `''` 会报错！**Windows PowerShell** 用户推荐在 **WSL 2** 里直接用三剑客；若临时在原生 PowerShell 搜关键字，可用 `Select-String -Pattern "502" access.log`（或 `findstr "502" access.log`）。

### 二、面试必背 3 条经典日志统计命令
```bash
# ① 访问量最高的前 10 个 IP（排查恶意刷接口神器！）
awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -n 10

# ② 访问最多的前 10 个网址路径
awk '{print $7}' access.log | sort | uniq -c | sort -nr | head -n 10

# ③ 统计各种状态码各出现了多少次
awk '{print $9}' access.log | sort | uniq -c | sort -nr
```
> 解释：`sort` 把相同内容排到一起 → `uniq -c` 合并去重并计数 → `sort -nr` 按数字从大到小排 → `head -n 10` 取前 10 名。

### 动手小练习与面试自测
1. **动手练习**：针对你的 `access.log` 跑上面第 ① 和第 ③ 条统计命令，再试着只统计“返回 404 的 URL 前 5 名”。
2. **面试题**：写出一条命令，从 Nginx 日志找出状态码为 `502` 且请求时间集中在今天的记录条数。

<details>
<summary>💡 点我看参考答案</summary>

- **404 URL Top5**：`awk '$9 == 404 {print $7}' access.log | sort | uniq -c | sort -nr | head -n 5`
- **今日 502 条数**：`awk '$9 == 502' access.log | grep "$(date +%d/%b/%Y)" | wc -l`（若日志是 JSON 格式则推荐用 `jq` 或匹配 `"status":502`）。

</details>

---

## 第 21 课：网络通不通、慢在哪？（TCP 握手与抓包排查） 【求职必学】

**本课目标**：用大白话理解 TCP 握手/挥手，并学会标准的 4 步网络排障法。

### 一、TCP 三次握手与四次挥手（大白话版）
HTTP 底层靠 **TCP** 来保证数据不丢不乱。每次建立可靠连接前都要“打招呼”：

- **三次握手（建立连接——打电话）**：
  1. 客户端：“喂，能听到吗？”（`SYN`）
  2. 服务器：“能听到！你能听到我吗？”（`SYN+ACK`）
  3. 客户端：“也能！开始说正事吧。”（`ACK`）
- **四次挥手（断开连接——挂电话）**：
  1. 客户端：“我说完了，先挂吧。”（`FIN`）
  2. 服务器：“收到，等我把最后几句话说完。”（`ACK`）
  3. 服务器：“我也说完了，再见。”（`FIN`）
  4. 客户端：“好的再见！”（`ACK`）——然后主动断开的一方会进入 **`TIME_WAIT`** 状态等一会儿，防止最后一句没送到。

> 高并发时，如果服务器产生大量 `TIME_WAIT`，就是短连接开太猛、关太快造成的（第 36 课会教怎么优化）。

### 二、网站打不开？按这 4 步从外到内查！
```bash
# 第 1 步：查域名解析对不对（DNS）
dig www.example.com +short          # 或 nslookup www.example.com

# 第 2 步：查网络和端口通不通
ping -c 4 www.example.com           # 注意：很多云服务器禁 ping，不通不代表网站挂了！
nc -zv 127.0.0.1 8080               # 测试目标端口有没有真打开（推荐！）
traceroute www.example.com          # 看中间哪个路由器节点卡住了

# 第 3 步：用 curl -v 透视完整 HTTP 对话和耗时
curl -vI http://127.0.0.1:80
# 看各个阶段耗时（单位秒，查慢请求超好用！）
curl -o /dev/null -s -w "DNS:%{time_namelookup} 连接:%{time_connect} TLS:%{time_appconnect} 首字:%{time_starttransfer} 总计:%{time_total}\n" https://www.baidu.com

# 第 4 步：终极杀器 tcpdump 抓包（看看包到底有没有到达网卡）
sudo tcpdump -i any port 80 -nn -c 20
```

### 三、Windows PowerShell 与 Mac 终端的常用等价排查命令
> **⚠️ Windows PowerShell 超级大坑**：在 PowerShell 5.1 里，敲 `curl` 其实调用的是 `Invoke-WebRequest`（参数和 Linux 完全不一样！）。**真要用 curl 必须敲 `curl.exe`！**

```powershell
# ===== Windows PowerShell =====
Resolve-DnsName www.example.com             # 替代 dig
Test-NetConnection 127.0.0.1 -Port 8080     # 替代 nc -zv 测端口连通
curl.exe -vI http://127.0.0.1:80            # 一定要加 .exe！
Get-NetIPAddress -AddressFamily IPv4        # 替代 ip addr
Get-NetRoute                                # 替代 ip route
# Windows hosts 文件位置：C:\Windows\System32\drivers\etc\hosts（需管理员权限编辑）
```
```bash
# ===== Mac 终端 =====
dig www.example.com +short                  # 系统自带
nc -zv 127.0.0.1 8080                       # 系统自带
ifconfig                                    # 查网卡 IP（Mac 没有 ip addr）
netstat -rn                                 # 查默认网关路由
# Mac hosts 文件位置：/etc/hosts（sudo vim /etc/hosts，改后若未生效执行 sudo dscacheutil -flushcache）
```

### 四、看懂 Linux 本机网络配置（网卡 / 路由 / DNS 文件）
```bash
ip addr                 # 查看网卡名称和本机 IP（代替老命令 ifconfig）
ip route                # 查看默认网关和路由表（出不去网先看 default via）
cat /etc/resolv.conf    # 查看当前系统用哪台 DNS 服务器查域名
cat /etc/hosts          # 本机最高优先级“静态地址本”（测试新域名上线前常改它绕过 DNS！）
```

### 动手小练习与面试自测
1. **动手练习**：运行 `ip addr`、`ip route` 和 `curl -o /dev/null -s -w "总耗时:%{time_total}s\n" https://www.baidu.com`。
2. **面试题**：`ping` 不通一台云服务器，是否就说明这台服务器上的网站挂了？想在正式改 DNS 前提前测试新服务器上的 `www.example.com`，怎么测？

<details>
<summary>💡 点我看参考答案</summary>

- **`ping` 不通 ≠ 网站挂**：很多服务器和云安全组禁用了 ICMP（ping），应该用 `nc -zv IP 80/443` 或 `curl -I` 测业务端口。
- **提前测试新站**：在自己测试机改 `/etc/hosts` 临时把域名指向新 IP，或者更优雅地直接用 `curl --resolve www.example.com:443:新IP https://www.example.com/`！

</details>

---

## 第 22 课：让重复工作自动跑起来（Shell 与 `crontab`） 【求职必学】

**本课目标**：写一个真正能在公司用的 Nginx 配置自动备份脚本，并让它每天凌晨自己跑。

### 一、Shell 脚本 10 分钟入门
创建 `backup_nginx.sh`：
```bash
#!/bin/bash
# Nginx 配置自动备份脚本（保留最近 7 天）

set -euo pipefail   # 遇错立刻停，防止带病继续执行

SRC_DIR="/etc/nginx"
BAK_DIR="/data/backups/nginx"
DATE=$(date +"%Y%m%d_%H%M%S")
OUT_FILE="${BAK_DIR}/nginx_${DATE}.tar.gz"

mkdir -p "${BAK_DIR}"

if [ -d "${SRC_DIR}" ]; then
    tar -czf "${OUT_FILE}" "${SRC_DIR}"
    echo "[$(date)] 备份成功: ${OUT_FILE}"
else
    echo "[$(date)] 错误: 找不到目录 ${SRC_DIR}" >&2
    exit 1
fi

# 清理 7 天前的旧备份
find "${BAK_DIR}" -name "nginx_*.tar.gz" -mtime +7 -delete
```
赋权限并手动试跑一次：
```bash
chmod +x backup_nginx.sh
sudo ./backup_nginx.sh
```

### 二、`crontab` 定时任务
时间表达式有 **5 个星号**，记住口诀：**「分 时 日 月 周」**：
```text
*  *  *  *  *   要执行的命令
│  │  │  │  └─ 星期几 (0-7，0和7都是周日)
│  │  │  └──── 月份 (1-12)
│  │  └─────── 日期 (1-31)
│  └────────── 小时 (0-23)
└───────────── 分钟 (0-59)
```
常用例子：
```bash
crontab -e      # 编辑定时任务
# 每天凌晨 2 点 30 分执行备份，并把日志追加到文件
30 2 * * * /usr/local/bin/backup_nginx.sh >> /var/log/backup_nginx.log 2>&1

# 每 5 分钟跑一次健康检测
*/5 * * * * /usr/local/bin/check_web.sh

crontab -l      # 查看已有任务
```
> **⚠️ `crontab` 经典坑**：定时任务里的 `PATH` 环境变量很精简，**脚本和命令尽量写绝对路径**（比如 `/usr/local/bin/backup_nginx.sh`），并且务必先手动跑通再挂到定时任务里！
>
> **⚠️ Windows 写脚本传 Linux 的大坑**：如果在 Windows 记事本写完 `.sh` 脚本传到服务器执行报错 `$'\r': command not found`，是因为 Windows 默认用了 `CRLF` 换行！用 VS Code 把右下角切换为 `LF` 保存，或在 Linux 上执行 `sed -i 's/\r$//' backup_nginx.sh` 即可修复。

### 动手小练习与面试自测
1. **动手练习**：亲手跑一次 `backup_nginx.sh`，再用 `tar -tzf 生成的备份文件 | head` 确认里面真的有 `nginx.conf`！
2. **面试题**：为什么脚本手动运行正常，放到 `crontab` 里却报错找不到命令？`*/10 * * * *` 代表什么频率？

<details>
<summary>💡 点我看参考答案</summary>

- **定时任务报错原因**：`cron` 默认环境变量极简（`PATH` 可能不包含 `/usr/local/bin`），也没有加载用户的 `.bashrc`。解决：在脚本顶部写明 `PATH=...` 且命令全部使用绝对路径；同时把日志 `>> log 2>&1` 留下来排查。
- **`*/10 * * * *`**：每隔 10 分钟执行一次。

</details>
