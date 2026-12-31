# 实用密码学工程与常见编码/算法识别实战


> **工程与合规声明**：本课程面向开发者与安全防御工程师，系统讲授**编码、哈希、对称加密、非对称加密、数字签名与 PKI 证书链**的工程原理、二进制/流量特征识别与代码审计防坑规范。严格遵循密码学工程准则：**仅使用经公开同行评审的标准算法与成熟官方库，禁止自造加密算法，禁止用于未授权破解他人数据。**
> **版本说明**：Python `cryptography`、`OpenSSL`、OWASP 参数建议与 NIST 后量子标准持续更新，具体 API 签名与推荐迭代参数以官方最新文档为准。
> **主流开发工具 / IDE**：VS Code + Python 3.11+（`cryptography`）+ OpenSSL CLI + Wireshark + Ghidra（合法授权防御分析环境，勿用系统记事本编写脚本或规则）。

## 零基础总览：核心术语与混合加密架构

| 术语 | 大白话含义 | 可逆性 / 密钥 | 典型算法或格式 |
| --- | --- | :---: | :--- |
| **编码（Encoding）** | 换一种字符或字节格式方便传输 | 无需密钥，完全可逆 | Base64、Base64URL、Hex、URL |
| **哈希（Hashing）** | 把任意长度输入压成固定长度指纹 | 单向不可逆，无密钥 | SHA-256、SHA-512、BLAKE3 |
| **MAC（消息认证码）** | 带密钥的防伪校验指纹 | 单向，需共享密钥 | HMAC-SHA256 |
| **KDF（密钥派生）** | 将口令或主密钥加工成定长子密钥 | 单向，需 Salt / 迭代 | Argon2id、scrypt、HKDF |
| **对称加密** | 加解密共用同一把密钥 | 双向可逆，单密钥 | AES-256-GCM、ChaCha20-Poly1305 |
| **AEAD（认证加密）** | 加密与完整性认证标签一次完成 | 双向可逆，密钥 + Nonce | AES-GCM、ChaCha20-Poly1305 |
| **非对称加密 / 签名** | 公钥公开、私钥保密的一对数学密钥 | 公私钥成对 | RSA-OAEP/PSS、Ed25519、X25519 |
| **CSPRNG** | 操作系统级密码学安全随机源 | 不可预测 | `secrets`、`os.urandom`、`crypto/rand` |

```text
编码 (Base64/Hex · 可逆无密钥)  |  哈希 (SHA-256 · 单向防篡改)
对称加密 (AES-GCM · 同密钥高速) |  非对称 (RSA/ECDSA/Ed25519 · 公私钥验签与密钥协商)

现代安全通信（HTTPS / TLS 1.3）混合协同流程:
[X.509 证书 + RSA-PSS/ECDSA 验签] --> 确认对方真身
[ECDHE / X25519 密钥协商]         --> 双方独立得出临时共享秘密 (前向保密 PFS)
[HKDF-SHA256]                     --> 派生双向对称会话密钥与 IV
[AES-256-GCM / ChaCha20-Poly1305] --> 高速加密业务正文 + 逐帧 Auth Tag 防篡改
```

---

## 阶段一：分清“编码、哈希与加密”三大家族（第 1–6 课）

### 第 1 课 新手第一大误区：编码（Encoding）≠ 哈希（Hashing）≠ 加密（Encryption） `【零基础必修】`

三者在工程与安全审查中承担完全不同的职责，用三个生活物件区分：
1. **编码（Encoding，如 Base64 / Hex / URL / UTF-8）**：类似把中文转为摩斯电码——**无密钥、任何人都能直接还原**，仅解决传输兼容问题，**保密性为零**。
2. **哈希（Hashing，如 SHA-256）**：类似把苹果榨成固定味道的果汁——**单向不可逆**，同一输入永远得到相同摘要，改动 1 比特即雪崩变化，用于完整性校验与口令验证。
3. **加密（Encryption，如 AES-GCM）**：类似把信锁进保险箱——**依赖秘密密钥**，仅持正确密钥者能还原明文。

**错误做法 vs 正确做法**：

| 场景 | 错误做法 | 正确做法 |
| --- | --- | --- |
| 配置文件保护数据库密码 | 写 `Base64("pass123")` 称“已加密” | 走环境变量 / KMS / Vault 托管 |
| 防止回调参数被篡改 | 只传参数 `sha256(body)` | 传双方共享密钥计算的 `HMAC-SHA256` |
| 保护接口敏感报文 | 用自定义异或 `byte ^ 0x5A` 混淆 | 启用 TLS 1.3，敏感字段额外使用 `AES-256-GCM` |

### 第 2 课 编码全家桶：ASCII、UTF-8、Hex、Base64、Base32 与 URL 编码 `【零基础必修】`

不同传输通道对字符集有约束（如 JSON 不允许裸二进制字节，URL 不允许裸中文和 `&`、`=`、`?`），因此衍生多种可逆编码：

| 编码 | 字符集 | 体积膨胀 | 典型特征与用途 |
| --- | :--- | :---: | :--- |
| **Hex（十六进制）** | `0-9 a-f` | +100% | 1 字节变 2 字符；哈希值、抓包字节转储 |
| **Base64** | `A-Z a-z 0-9 + /` + `=` | +33% | 3 字节变 4 字符；邮件附件、证书 PEM 体 |
| **Base64URL** | `A-Z a-z 0-9 - _`（常去 `=`） | +33% | URL/HTTP Header 安全；JWT（自带签名的电子通行证令牌） 三段载荷 |
| **Base32** | `A-Z 2-7` | +60% | 不区分大小写；TOTP 动态口令种子 |
| **URL 百分号编码** | `%XX` 十六进制 | 视非 ASCII 比例 | 查询参数中文与保留符号转义 |

**Python 零依赖对照与 Base64+Gzip 识别示例**：

```python
import base64, gzip, urllib.parse

text = "你好Zero2026"
raw = text.encode("utf-8")
print("UTF-8 Hex:", raw.hex())
print("Base64   :", base64.b64encode(raw).decode())
print("Base64URL:", base64.urlsafe_b64encode(raw).rstrip(b"=").decode())
print("URL      :", urllib.parse.quote(text))

# 常见抓包/取证模式：Base64 字符串解码后以 1F 8B 08 开头 -> 实为 Gzip 压缩
b64_gz = base64.b64encode(gzip.compress(raw)).decode()
decoded = base64.b64decode(b64_gz)
if decoded.startswith(b"\x1f\x8b"):
    print("检测到 Base64+Gzip:", gzip.decompress(decoded).decode("utf-8"))
```

技巧：标准 Gzip 数据经 Base64 编码后，前缀通常以 **`H4sI`** 开头。遇到此特征可直接尝试 `base64.b64decode` 再 `gzip.decompress`。

**Base64 / Base64URL 常见解码故障**：
- **`Incorrect padding`**：Base64URL 常省去末尾 `=`，解码前可用 `s + "=" * (-len(s) % 4)` 自动补齐。
- **URL 中 `+` 变空格**：标准 Base64 拼入查询参数未转义时，`+` 会被服务端解码为空格导致密文损坏；传输参数一律改用 Base64URL 或 `urllib.parse.quote`。
- **字符集误判**：遇到纯大写 `A-Z` 与数字 `2-7`（不含 `0/1/8/9`）优先尝试 `base64.b32decode`（常见于 MFA/TOTP 种子）。

### 第 3 课 结构化二进制编码：Protobuf、JSON、TLV 与压缩魔数（Gzip/Zlib） `【核心必学】`

高频接口常采用二进制 **TLV（Tag-Length-Value）** 思路压缩字段名开销。Protobuf 是代表性实现，其字段头使用 `varint` 编码 `(field_number << 3) | wire_type`。

| 文件/流魔数（Hex） | 格式 | 常见位置 |
| :---: | :--- | :--- |
| `1F 8B 08` | **Gzip** | HTTP 响应体、日志文件 |
| `78 9C` / `78 DA` / `78 01` | **Zlib / Deflate** | TCP 游戏/App 协议内嵌压缩 |
| `50 4B 03 04` | **ZIP / APK / DOCX / JAR** | 安装包、办公文档归档 |
| `28 B5 2F FD` | **Zstandard (zstd)** | 现代高频日志与 RPC 压缩 |
| `89 50 4E 47 0D 0A 1A 0A` | **PNG** | 图片资源 |

```python
# 手工解码 Protobuf varint 整数（用于抓包字段初判）
def read_varint(data: bytes, offset: int = 0) -> tuple[int, int]:
    shift, result = 0, 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
    raise ValueError("Truncated varint")

# 示例：字节 0x08 0x96 0x01 表示 field=1, wire_type=0 (varint), value=150
tag, pos = read_varint(b"\x08\x96\x01", 0)
val, _ = read_varint(b"\x08\x96\x01", pos)
print(f"field={tag >> 3}, wire_type={tag & 0x7}, value={val}")
```

分析自有 App 抓包时若遇到不可读字节流，先排除 **编码（Base64/Hex）→ 压缩魔数（Gzip/Zlib/zstd）→ Protobuf/MsgPack**，再判断是否进入加密层。

```python
import gzip, zlib

def sniff_and_decompress(blob: bytes) -> tuple[str, bytes]:
    if blob.startswith(b"\x1f\x8b\x08"):
        return "gzip", gzip.decompress(blob)
    if blob[:2] in (b"\x78\x01", b"\x78\x9c", b"\x78\xda"):
        return "zlib", zlib.decompress(blob)
    if blob.startswith(b"\x28\xb5\x2f\xfd"):
        return "zstd (需 zstandard 库解压)", blob
    if blob.startswith(b"PK\x03\x04"):
        return "zip/jar/apk 归档", blob
    return "unknown/raw-or-encrypted", blob
```

### 第 4 课 密码学哈希函数：从 MD5/SHA-1 的淘汰到 SHA-256 / SHA-3 `【核心必学】`

密码学哈希必须满足三个安全属性：**原像不可逆（单向性）**、**雪崩效应**（改动 1 bit 导致输出约 50% bit 翻转）与**抗碰撞性**（难以找到两条不同输入算出相同摘要）。

| 算法 | 输出位宽 / Hex 长度 | 当前工程状态 | 说明 |
| :--- | :---: | :---: | :--- |
| **CRC32** | 32 bit / 8 位 | 仅限检错 | 非密码学哈希，毫秒级伪造，禁用于安全校验 |
| **MD5** | 128 bit / 32 位 | **已淘汰** | 存在公开实用碰撞样本 |
| **SHA-1** | 160 bit / 40 位 | **已淘汰** | SHAttered 等实用碰撞已公开 |
| **SHA-256** | 256 bit / 64 位 | **推荐标准** | 签名、文件校验、TLS、Git 演进 |
| **SHA-512 / SHA-3 / BLAKE3** | 256–512 bit | **推荐标准** | 高性能大文件校验或防长度扩展场景 |

**大文件流式计算 SHA-256（避免一次性读爆内存）**：

```python
import hashlib

def sha256_file(path: str, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()

# Python 3.11+ 可直接使用标准库内置流式 helper：
# with open("installer.bin", "rb") as f:
#     digest = hashlib.file_digest(f, "sha256").hexdigest()
```

**工程选型提示**：需要跨网核验且必须防止单文件篡改时，单用 `SHA-256` 仅防“传输误码或镜像意外损坏”，需搭配独立离线私钥的**数字签名**（见第 17 课）才防镜像站被黑客整体替换。

### 第 5 课 消息认证码（HMAC）与恒定时间比对防时序侧信道 `【核心必学】`

- 裸 `SHA-256(body)` 无法防篡改——中间人修改正文后重新计算即可冒充。 **HMAC（`HMAC-SHA256`）** 通过标准双层填充结构绑定共享密钥，既防伪造又免疫 Merkle-Damgård 哈希（MD5/SHA-1/SHA-256）的**长度扩展攻击（Length Extension Attack）**。

**生产级 Webhook 签名与时间戳防重放验签骨架**：

```python
import hashlib, hmac, time

MAX_SKEW_SECONDS = 300  # 允许 5 分钟时钟偏差，防历史合法报文重放

def sign_webhook(secret: bytes, timestamp: str, body: bytes) -> str:
    msg = timestamp.encode("ascii") + b"." + body
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()

def verify_webhook(secret: bytes, timestamp: str, body: bytes, sig: str) -> bool:
    try:
        ts = int(timestamp)
    except ValueError:
        return False
    if abs(int(time.time()) - ts) > MAX_SKEW_SECONDS:
        return False
    expected = sign_webhook(secret, timestamp, body)
    # 恒定时间比对，避免普通 == 按字节提前返回暴露耗时差异（时序侧信道）
    return hmac.compare_digest(expected, sig.lower())
```

| 项 | 错误做法 | 正确做法 |
| --- | --- | --- |
| 拼接方式 | `sha256(secret + body)`（易受长度扩展攻击） | `hmac.new(secret, msg, hashlib.sha256)` |
| 比对方式 | `expected == received_sig` | `hmac.compare_digest(expected, received_sig)` |
| 重放防护 | 只签 `body` 不含时间戳 | 将 `timestamp` 纳入签名并在服务端校验窗口 |

### 第 6 课 口令哈希专精：为什么存密码绝不能用裸 SHA-256？ `【核心必学】`

- `SHA-256` 追求极速（单张消费级显卡每秒可枚举数十亿次），直接用于存储口令在数据库泄露后会被快速撞库。
- 口令存储必须使用 **Memory-Hard（内存困难）带随机盐慢哈希**：**`Argon2id`（OWASP 首推）**、**`scrypt`** 或 **`bcrypt`**（具体内存与迭代参数按硬件性能基准调整，参考 OWASP Password Storage Cheat Sheet 最新文档）。

**Python 标准库 `hashlib.scrypt` 零依赖实现**：

```python
import base64, hashlib, hmac, os

def hash_password(password: str) -> str:
    salt = os.urandom(16)
    # n=2^14, r=8, p=1 约占 16MB 内存；生产环境可按 OWASP 建议适当调大并优先 Argon2id
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt$16384$8$1${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"

def verify_password(password: str, stored: str) -> bool:
    algo, n, r, p, salt_b64, dk_b64 = stored.split("$")
    if algo != "scrypt":
        raise ValueError("Unsupported hash format")
    salt = base64.b64decode(salt_b64)
    expected = base64.b64decode(dk_b64)
    actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=int(n), r=int(r), p=int(p), dklen=len(expected))
    return hmac.compare_digest(actual, expected)
```

登录验证永远是“取回该用户的 `salt` 与参数 → 对输入口令重算慢哈希 → 恒定时间比对”，**绝不存在“解密数据库密码”的操作**。

---
## 阶段二：对称加密与认证加密（AEAD）实战防坑（第 7–12 课）

### 第 7 课 对称加密核心概念：分组密码、流密码与密钥长度 `【核心必学】`

对称加密收发双方共用同一把秘密密钥，单核吞吐量可达 GB/s 级别，负责互联网与磁盘中几乎全部大体积正文的加密。

| 算法 | 类型 | 推荐密钥位宽 | 状态与硬件特性 |
| :--- | :--- | :---: | :--- |
| **DES / 3DES** | 分组密码 | 56 / 112 bit | **已淘汰**（密钥过短/Sweet32 攻击） |
| **RC4** | 流密码 | 可变 | **已淘汰**（密钥流偏差漏洞） |
| **AES** | 分组密码（128 bit 块） | **128 / 256 bit** | **标准首选**，x86/ARM 广泛内置硬件指令 |
| **ChaCha20** | 流密码 | **256 bit** | **标准首选**，无 AES 硬件加速芯片上极快且抗缓存时序攻击 |

### 第 8 课 致命陷阱：为什么 `AES-ECB` 模式绝对禁止使用？ `【核心必学】`

**ECB（Electronic Codebook）** 独立加密每个 16 字节分组：相同明文块必然输出相同密文块，会保留数据统计轮廓（经典的“ECB 企鹅图”），且攻击者可直接复制或调换密文块篡改业务语义。

**Java 高危默认陷阱**：

```java
// 错误做法：Java 仅传 "AES" 时，默认填充为极度危险的 AES/ECB/PKCS5Padding!
Cipher bad = Cipher.getInstance("AES");

// 正确做法：显式写全认证加密模式，并在每次加密时生成 12 字节随机 IV
Cipher good = Cipher.getInstance("AES/GCM/NoPadding");
byte[] iv = new byte[12];
new SecureRandom().nextBytes(iv);
good.init(Cipher.ENCRYPT_MODE, secretKey, new GCMParameterSpec(128, iv));
```

代码审计规则：全局搜索 `getInstance("AES")`、`"ECB"`、`MODE_ECB`、`aes-128-ecb`，凡用于业务数据加密一律列为高危整改项。

### 第 9 课 `AES-CBC` 的填充隐患与现代王者：`AES-GCM` / `ChaCha20-Poly1305`（AEAD） `【核心必学】`

| 工作模式 | 加密保密 | 防篡改认证 | 常见误用风险 | 建议 |
| :--- | :---: | :---: | :--- | :---: |
| **ECB** | 弱（暴露块重复） | 否 | 相同明文同密文 | **禁用** |
| **CBC** | 是（须随机 IV） | 否（须外加 HMAC） | 缺 MAC、Padding Oracle 报错差异 | 仅兼容老系统 |
| **GCM (AEAD)** | 是 | **是（128 bit Tag）** | **同一密钥复用 Nonce 会彻底崩溃** | **首选** |
| **ChaCha20-Poly1305** | 是 | **是（128 bit Tag）** | 同上（XChaCha20 可用 24B Nonce 降低碰撞） | **首选** |

**`AES-GCM` 标准存储格式（自描述拼装）**：

```text
+---------------+------------------+----------------------+------------------------+
| version (1B)  | key_id (kid, 4B) | Nonce (12B, 公开随机) | Ciphertext + Tag (16B) |
+---------------+------------------+----------------------+------------------------+
```

- **Nonce 生死铁律**：`Nonce` **无需保密**，直接随密文传输；但在同一把密钥下 **绝对禁止重复**（一旦复用，攻击者可异或还原明文并伪造 Poly1305/GHASH 认证标签）。 当单把密钥加密次数逼近 `2^32` 次时必须轮换密钥，或使用随机 24 字节 Nonce 的 `XChaCha20-Poly1305`。

- **兼容老式 `AES-CBC` 系统的唯一安全姿势（Encrypt-then-MAC）**：若因历史协议限制暂不能切 `AES-GCM`，必须遵循 **“先用独立 `enc_key` 做 `AES-CBC`（每次随机 16B IV），再对 `IV || ciphertext` 用独立 `mac_key` 计算 `HMAC-SHA256`”**；解密前先恒定时间验 MAC，失败立即统一报错，绝不向外部区分“填充错误”与“MAC 错误”（彻底阻断 Padding Oracle）。
### 第 10 课 随机数生死线：伪随机 `Math.random()` vs 密码学安全随机（CSPRNG） `【核心必学】`

普通 PRNG（如 Mersenne Twister、LCG）以可复现统计分布为目标，已知若干输出或启动时间戳即可反推后续值，绝不能用于密钥、Nonce、Salt、Session ID 或短信验证码。

| 语言 | 禁用（普通伪随机） | 必须使用（CSPRNG） |
| :--- | :--- | :--- |
| **Python** | `random.*` | `secrets.token_bytes()` / `secrets.token_urlsafe()` / `os.urandom()` |
| **Node.js / JS** | `Math.random()` | `crypto.randomBytes()` / `crypto.getRandomValues()` |
| **Go** | `math/rand` | `crypto/rand` |
| **Java / Kotlin** | `java.util.Random` | `java.security.SecureRandom` |
| **Rust** | 非加密 RNG 种子 | `getrandom` / `rand::rngs::OsRng` |

### 第 11 课 密钥派生（KDF）：口令派生与主密钥拆分（Argon2 / PBKDF2 / HKDF） `【进阶精通】`

严禁直接把 `"MyCat2026!"` 补零当 AES 密钥，也严禁让同一把密钥同时承担加密与 HMAC 签名（遵循**一钥一用**原则）。

- **低熵人类口令 → 密钥**：使用带随机盐慢 KDF（`Argon2id` / `scrypt` / `PBKDF2-HMAC-SHA256` 高迭代）。
- **高熵主密钥（IKM）→ 多把独立子密钥**：使用高速标准 **`HKDF-SHA256`**，通过不同的 `info` 上下文标签隔离用途。

```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

def derive_subkey(master_key: bytes, salt: bytes, info: bytes, length: int = 32) -> bytes:
    hkdf = HKDF(algorithm=hashes.SHA256(), length=length, salt=salt, info=info)
    return hkdf.derive(master_key)

# 从同一主密钥安全派生互不干扰的两把 256 位子密钥
enc_key = derive_subkey(master, salt, b"app-v1:aes-gcm-enc")
mac_key = derive_subkey(master, salt, b"app-v1:hmac-sha256-auth")
```

### 第 12 课 交互实验室：编码实时转换、算法常量特征与工程选型速查 `【零基础必修】`

使用下方离线实验台测试文本在 UTF-8 Hex / Base64 / URL 之间的转换结果，并对照「算法特征与常量速查」及「工程安全选型清单」：

<!-- WIDGET:crypto_encoding_lab -->

现代工程默认选型组合：**口令存 `Argon2id`/`scrypt` · 正文加密用 `AES-256-GCM` 或 `ChaCha20-Poly1305` · 完整性验签用 `HMAC-SHA256` · 签名用 `Ed25519` · 随机数用 CSPRNG**。

---

## 阶段三：非对称加密、数字签名与 PKI 证书信任链（第 13–18 课）

### 第 13 课 非对称加密原理：公钥与私钥如何解决“千里送钥匙”难题？ `【核心必学】`

| 操作目标 | 发送方使用 | 接收方使用 | 安全效果 |
| :--- | :--- | :--- | :--- |
| **保密传输（加密）** | 接收方**公钥**加密 | 接收方**私钥**解密 | 仅私钥持有者可读 |
| **防伪认主（签名）** | 发送方**私钥**签名 | 发送方**公钥**验签 | 证明来源真实且未被篡改 |

由于大数模幂或椭圆曲线标量乘比 AES 慢数百至数千倍，实际协议（HTTPS、SSH、PGP、端到端通信）均采用**混合加密**：非对称负责身份认证与会话密钥协商，对称 AEAD 负责加密全部正文数据。

- 非对称加密解决“双方没见过面，如何安全地把消息或会话密钥传过去”的问题。 每个人有一对公钥/私钥：公钥可以公开，用来加密或验签；私钥必须保密，用来解密或签名。
- 以 RSA 为例，公钥 `(n,e)`、私钥含 `d`，但实际系统很少直接用 RSA 加密长消息，而是用混合加密：随机生成一次性对称密钥，用 AES-GCM 等认证加密传正文，再用接收方公钥包裹对称密钥。
- ECC 用更短密钥达到相近安全强度，常用于 ECDH 密钥协商、ECDSA/EdDSA 签名；关键是密钥交换和认证，不是把算法名字贴进代码就安全。

- 不要把“加密”与“签名”混为一谈：加密保护机密性，签名证明持有私钥并对内容负责；签名不自动保密，加密不自动证明 sender 身份。
- 需要同时保密和认证时使用 AEAD（如 AES-GCM 或 ChaCha20-Poly1305），每次加密使用唯一 nonce，防止重放；不要把 ECB 模式、固定 IV 或自己设计的协议用于生产。 公钥的真实性靠证书/PKI 或可信渠道，否则攻击者可以替换公钥。
- 不要自行实现密码算法或把密钥硬编码在客户端；使用成熟库、密钥管理、轮换和固定测试向量。 验收产出是一张“机密性/完整性/身份认证/密钥交换”对应表和一个混合加密流程；不同场景按要求选择合适的算法。
### 第 14 课 RSA vs 椭圆曲线（ECC / Ed25519 / X25519） `【核心必学】`

| 算法 | 典型推荐参数 | 近似安全强度 | 签名/公钥尺寸 | 新项目建议 |
| :--- | :---: | :---: | :---: | :--- |
| **RSA** | ≥ 2048 bit（长期 3072） | ~112–128 bit | 256–384 B | 仅兼容老系统；加密必用 `OAEP`，签名用 `PSS` |
| **ECDSA (P-256)** | 256 bit | ~128 bit | 64 B | 兼容性极好，硬件 HSM 普遍支持 |
| **Ed25519** | 256 bit | ~128 bit | 签名 64 B / 公钥 32 B | **SSH 与软件签名首选**（无随机数故障坑） |
| **X25519** | 256 bit | ~128 bit | 公钥 32 B | **ECDHE 密钥协商首选**（支持前向保密 PFS） |

```bash
# 生成 Ed25519 SSH 密钥对（现代默认推荐）
ssh-keygen -t ed25519 -C "eng-workstation-2026"
# OpenSSL 生成 Ed25519 私钥与导出公钥
openssl genpkey -algorithm ED25519 -out ed25519.key
openssl pkey -in ed25519.key -pubout -out ed25519.pub
```

### 第 15 课 数字证书（X.509）、CA 信任链与为什么浏览器会弹红叉警告？ `【核心必学】`

单凭服务器主动出示的一把公钥，客户端无法区分它是目标网站还是中间人。**PKI（公钥基础设施）** 通过层次化签名链建立信任：

```text
[系统/浏览器预置 Root CA 自签根证书]  (受信任锚点，离线严密保护)
            |  (Root CA 私钥签发)
            v
[Intermediate CA 中间证书]            (日常签发站点证书，隔离风险)
            |  (Intermediate CA 私钥签发)
            v
[Leaf Server 站点叶证书 (SAN: example.com)]  (服务器 TLS 握手时出示)
```

- 客户端校验证书至少检查 5 项：① 签名链可回溯至受信 Root CA；② 当前系统时间位于 `notBefore`–`notAfter` 内；③ 域名精确匹配 **SAN（Subject Alternative Name）**（旧式 CN 已不再单独作数）；④ Key Usage 允许用于 TLS Server；⑤ 未被吊销（CRL / OCSP Stapling）。

```bash
# 查看本地证书文件详情与 SHA-256 指纹
openssl x509 -in server.crt -noout -subject -issuer -dates -ext subjectAltName -fingerprint -sha256
# 仅针对自有或公开授权站点测试 TLS 链（注意：排查完及时退出）
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -issuer -dates -ext subjectAltName
```

遇到浏览器“连接不是私密连接 / 证书无效”红页告警时，**停止点击“继续前往”**；需核查证书是否过期、域名是否一致或当前公共网络是否存在中间人劫持。
### 第 16 课 拆解一次完整的 TLS 1.3 握手 `【核心必学】`

TLS 1.3 剔除了 RSA 静态密钥传输、CBC、RC4、SHA-1、MD5 等弱套件，正常新建连接只需 **1-RTT** 即可进入加密通信：

```text
Client                                          Server
  |--- ClientHello (支持的密码套件 + X25519 临时公钥) --->|
  |                                              [选定套件 + 生成临时私钥 -> 算出共享秘密]
  |<-- ServerHello (选定套件 + 服务端 X25519 临时公钥) ---|
  |<-- EncryptedExtensions / Certificate / CertVerify ----| (此后握手消息已加密)
  |<-- Finished (HMAC 确认握手记录完整性) ----------------|
  |--- Finished ----------------------------------------->|
  |<=== AES-256-GCM / ChaCha20-Poly1305 加密业务数据 ====>|
```

- 四类安全目标对应关系：**防窃听**靠 AEAD 对称加密；**防篡改**靠 AEAD Tag 与握手 `Finished` HMAC；**防冒充**靠 X.509 证书与 `CertificateVerify` 非对称签名；**前向保密（PFS）**靠每次握手临时生成的 `X25519` / `ECDHE` 密钥对（即使未来服务器长期私钥泄露，历史上抓下的流量仍无法解密）。

### 第 17 课 代码签名与供应链信任：APK、EXE、Git Commit 与软件哈希核验 `【核心必学】`

- 若官网或镜像同时被入侵，放在同一服务器上的明文 `SHA256SUMS` 可被一并篡改。
- 完整信任链需要**离线私钥签名的数字签名**（GPG / Sigstore Cosign / Windows Authenticode / Apple Notarization / Android APK Signature Scheme v2+）。

```powershell
# Windows PowerShell 计算下载包真实 SHA-256
Get-FileHash .\installer.exe -Algorithm SHA256
```

```bash
# Linux / macOS 核验哈希清单与 GPG 分离签名
sha256sum -c SHA256SUMS --ignore-missing
gpg --verify SHA256SUMS.asc SHA256SUMS
```

### 第 18 课 密钥管理（KMS / Vault / 环境变量）与信封加密 `【核心必学】`

硬编码在源码或移动端包体里的密钥等同公开。企业级存储常采用**信封加密（Envelope Encryption）**：

```text
[明文敏感数据] -- AES-256-GCM(DEK) --> [密文]
[数据密钥 DEK] -- KMS 托管主密钥(KEK)加密 --> [密文 DEK] (与密文一同落库)
```

优势：KEK 永不离开云 KMS / HSM 硬件边界；轮换数据密钥无需将海量存量密文全量解密重写，支持通过 `kid`（Key ID）平滑升级。同时在 Git 提交钩子与 CI 中接入 `gitleaks` 自动阻断误提交密钥：

```bash
# CI 或本地仓库扫描历史与暂存区（先核验官方 Releases 与 SHA-256）
gitleaks detect --source . --verbose --redact
```

**自定义 `.gitleaks.toml` 误报白名单与业务前缀规则示例**：

```toml
title = "Project secret scan rules"

[[rules]]
id = "internal-api-token"
description = "Detect internal service token prefix"
regex = '''svc_live_[A-Za-z0-9]{24,}'''
entropy = 3.5

[allowlist]
description = "Ignore synthetic doc placeholders"
regexes = ['''AKIAFAKE[A-Z0-9]+''', '''sk_fake_[A-Za-z0-9_-]+''']
```

- **密钥泄露应急轮换标准顺序（4 步）**：① 立刻在 KMS/云控制台生成新密钥（分配新 `kid`）并设为写入激活态；② 保留旧密钥仅用于解密过渡（若确认已外泄则立即评估失效窗口并强制吊销会话/Token）；③ 后台任务平滑重加密存量字段或吊销旧 API Key；④ 从 Git 历史清理泄露文件并复核 CI 门禁阻断。

---

## 阶段四：代码与二进制审计中的密码学特征识别实战（第 19–24 课）

### 第 19 课 如何在蓝队分析与代码审计中快速认出标准密码学算法？ `【进阶精通】`

分析自有编译产物或隔离授权样本时，标准密码学算法常携带公开固定的数学常量（魔数）与查表特征：

| 算法 | 典型魔数常量 / 结构特征 | 定位提示 |
| :--- | :--- | :--- |
| **CRC32** | 多项式 `0xEDB88320`（256 项查找表） | 校验和/协议帧尾 |
| **MD5 / SHA-1** | `0x67452301`, `0xEFCDAB89`, `0x98BADCFE`, `0x10325476` | 哈希初始化状态 |
| **SHA-256** | 初始向量 `0x6A09E667`, `0xBB67AE85`；首轮常量 `0x428A2F98` | 现代摘要与 HMAC |
| **AES** | S-Box 前 8 字节 `63 7C 77 7B F2 6B 6F C5` 或 `AESENC` 指令 | 分组对称加解密 |
| **ChaCha20** | ASCII 常量 `"expand 32-byte k"`（16 字节） | 现代流加密 |
| **SM4（国密）** | 系统参数 `FK = 0xA3B1BAC6, 0x56AA3350, ...` | 合规国密组件 |

**小型二进制常量扫描参考脚本（仅扫描自有构建产物）**：

```python
import struct

SIGNATURES = {
    "AES_SBOX": bytes.fromhex("637c777bf26b6fc5"),
    "CHACHA20_CONST": b"expand 32-byte k",
    "SHA256_K0_LE": struct.pack("<I", 0x428A2F98),
    "MD5_IV_A_LE": struct.pack("<I", 0x67452301),
    "CRC32_POLY_LE": struct.pack("<I", 0xEDB88320),
}

def scan_bytes(data: bytes) -> list[tuple[str, int]]:
    hits = []
    for name, sig in SIGNATURES.items():
        pos = data.find(sig)
        if pos != -1:
            hits.append((name, pos))
    return hits
```

### 第 20 课 熵值分析（Shannon Entropy）：定位高熵密文与疑似密钥 `【进阶精通】`

香农熵衡量字节或字符分布的随机程度：`H = -Σ p_i \log_2 p_i`。普通英文文本熵约 `3.5–5.0`，高度压缩或高质量加密后的二进制数据接近理论上限 `8.0` bits/byte。

```python
import math
from collections import Counter

def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())

print("重复文本:", round(shannon_entropy(b"aaaaaaaaaa" * 20), 2))          # 0.0
print("普通英文:", round(shannon_entropy(b"hello security engineering " * 10), 2))
import os
print("随机字节:", round(shannon_entropy(os.urandom(2048)), 2))            # ~7.9
```

工程用途：① 二进制节区（PE/ELF Section）熵值 > 7.2 提示可能存在压缩/加壳或内嵌密文资源；② 密钥扫描器结合正则前缀与熵值阈值减少纯占位符字符串（如 `AKIAEXAMPLE...`）的误报。注意：高熵也可能是正常 PNG/ZIP/字体资源，必须结合文件头与结构判断。

| 熵值区间（bits/byte） | 常见数据形态 | 初筛判断 |
| :---: | :--- | :--- |
| `0.0 – 1.5` | 全零填充、重复字符串、空白缓冲 | 未初始化或占位区 |
| `3.5 – 5.2` | 英文/代码明文、JSON、XML | 可读文本/配置 |
| `5.5 – 6.8` | 编译后的常规机器码（x86/ARM `.text`） | 正常二进制代码段 |
| `7.2 – 8.0` | 高压缩包、媒体资源、加壳段或密文 | 先验魔数（PNG/ZIP/Gzip），再查加密 |

### 第 21 课 代码白盒审计：十大密码学误用「错误 vs 正确」对照表 `【核心必学】`

| # | 错误写法（反模式） | 正确写法 |
| :---: | :--- | :--- |
| 1 | `Base64` / `Hex` / 固定异或当加密 | 使用 `AES-256-GCM` 或 `ChaCha20-Poly1305` |
| 2 | `MD5` / `SHA-1` / 裸 `SHA-256` 存密码 | `Argon2id` / `scrypt` / `bcrypt`（随机盐） |
| 3 | `AES-ECB` 或 Java `Cipher.getInstance("AES")` | 显式 `AES/GCM/NoPadding` |
| 4 | 写死常量 IV 或全 0 Nonce | 每次加密由 CSPRNG 生成唯一 12 字节 Nonce |
| 5 | `Math.random()` / `random` 生成 Token | `secrets` / `crypto.randomBytes` / `SecureRandom` |
| 6 | 签名校验用 `==` 字符串直接相等 | `hmac.compare_digest` / `timingSafeEqual` |
| 7 | 密钥硬编码进源码、APK 或前端 JS | KMS / Vault / 环境变量 + `gitleaks` 门禁 |
| 8 | `verify=False` / `InsecureSkipVerify: true` | 严格校验证书链与域名 SAN |
| 9 | 自创加密或 `sha256(secret + msg)` | 标准 `HMAC-SHA256` 与成熟密码学库 |
| 10 | `DES` / `3DES` / `RC4` / `TLS 1.0/1.1` | `AES-GCM` / `ChaCha20` + `TLS 1.2/1.3` |

### 第 22 课 量子计算与后量子密码（PQC）理性科普 `【看方向选学】`

- **事实边界**：可威胁主流 RSA/ECC 的大规模容错量子计算机仍处于长期演进阶段；但“先采集、后解密（Harvest Now, Decrypt Later）”风险促使长期保密通信提前升级。
- **对称与哈希抗性**：`AES-256` 与 `SHA-256/512` 对已知量子算法（Grover）仍具高强度，维持 ≥ 256 位密钥/输出即可。
- **非对称迁移标准**：NIST 已发布首批后量子标准（以 [NIST PQC 官网](https://csrc.nist.gov/projects/post-quantum-cryptography) 最新公告为准）：**ML-KEM（FIPS 203，原 Kyber，密钥封装）**、**ML-DSA（FIPS 204，原 Dilithium，数字签名）**、**SLH-DSA（FIPS 205，原 SPHINCS+，哈希签名）**。
- **业务落地方式**：业务代码无需手写 PQC 算法，保持 OpenSSL、浏览器、操作系统与云网关更新，即可逐步启用 **X25519 + ML-KEM 混合密钥交换**。

### 第 23 课 安全使用成熟密码学库：带版本化密钥的 Python `AESGCM` 封装 `【核心必学】`
#### 核心内容

**一句话：安全使用成熟密码学库：带版本化密钥的 Python AESGCM 封装。**

```python
# 依赖：pip install cryptography（API 详情以 cryptography.io 官方最新文档为准）
import base64, os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class EnvelopeCipher:
    def __init__(self, keyring: dict[str, bytes], active_kid: str):
        self._keyring = keyring
        self._active_kid = active_kid

    def encrypt(self, plaintext: bytes, aad: bytes) -> str:
        kid = self._active_kid
        aesgcm = AESGCM(self._keyring[kid])
        nonce = os.urandom(12)  # 每次加密重新生成 96-bit 随机 Nonce
        ct = aesgcm.encrypt(nonce, plaintext, aad)  # ct 末尾自带 16 字节 Auth Tag
        blob = base64.urlsafe_b64encode(nonce + ct).decode("ascii")
        return f"v1:{kid}:{blob}"

    def decrypt(self, token: str, aad: bytes) -> bytes:
        ver, kid, blob = token.split(":", 2)
        if ver != "v1" or kid not in self._keyring:
            raise ValueError("Unknown cipher version or key id")
        raw = base64.urlsafe_b64decode(blob.encode("ascii"))
        nonce, ct = raw[:12], raw[12:]
        return AESGCM(self._keyring[kid]).decrypt(nonce, ct, aad)

# 用法示例：真实 key 应来自 KMS 或环境变量，严禁硬编码
cipher = EnvelopeCipher({"k2026": AESGCM.generate_key(bit_length=256)}, "k2026")
aad = b"tenant:acme|user:10086|field:id_no"  # 绑定记录上下文，防跨行挪用密文
tok = cipher.encrypt(b"demo-sensitive-value", aad)
assert cipher.decrypt(tok, aad) == b"demo-sensitive-value"
```

绑定 `aad` 的意义：即使攻击者能修改数据库密文字段，也无法把用户 A 的合法密文复制到用户 B 的记录里通过解密验证。

**跨语言成熟密码学库选型速查表**：

| 语言 | 推荐标准库 / 官方生态 | 典型 AEAD / 签名实现 |
| :--- | :--- | :--- |
| **Python** | `cryptography`、`argon2-cffi` | `AESGCM`、`ChaCha20Poly1305`、`Ed25519` |
| **Go** | 标准库 `crypto/*` + `golang.org/x/crypto` | `cipher.NewGCM`、`chacha20poly1305`、`argon2` |
| **Node.js** | 内置 `node:crypto` | `createCipheriv('aes-256-gcm', ...)`、`timingSafeEqual` |
| **Java / Kotlin** | JCA + BouncyCastle / Google Tink | `AES/GCM/NoPadding`（推荐优先用 Tink 降低误用） |
#### 核查与边界

| **Rust** | RustCrypto / `ring` | `aes-gcm`、`chacha20poly1305`、`ed25519-dalek` |
### 第 24 课 毕业演练：自有项目密码学与凭据体检清单 `【求职考证】`

对本地自有项目执行以下 4 项验收操作：
1. **静态关键词清查**：检索 `MD5`、`SHA1`、`ECB`、`DES`、`RC4`、`Math.random`、`verify=False`、`InsecureSkipVerify`、`setInsecure` 及硬编码密钥前缀，形成待改清单。
2. **Webhook/接口验签实现**：用 `HMAC-SHA256` + `timestamp` 防重放窗 + `hmac.compare_digest` 完成一次签名与篡改拒绝演示。
3. **证书检查**：用 `openssl x509` 查看一个合法公开或本地生成证书的颁发者、SAN 与有效期。
4. **口述架构闭环**：用三分钟清晰说明编码、哈希、HMAC、AEAD、非对称签名、X.509 与 TLS 1.3 各自解决的威胁模型。

---

> **配套实战工程**：[backend-auth-outbox-starter](../../projects/backend-auth-outbox-starter/README.md) 可直接运行。建议动手：核查随机 Token、密码哈希、常量时间比较与编码边界。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：对自有演示数据实现 AES-GCM 加解密与 `kid` 密钥轮换，验证篡改被拒绝且 Base64 不被误当加密。

**Lv1｜零基础最小版（10 分钟跑通）**

最低版本：`Python 3.12+`、`cryptography 44+`（官方 PyPI 安装；代码不使用真实密钥）。

建目录（exact 命令）：

```bash
mkdir -p crypto-audit && cd crypto-audit
```

完整代码 `aead_demo.py`：生成演示密钥与 96 位 nonce，绑 AAD，验证密文完整性与篡改拒绝。

```python
import base64
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def demo() -> None:
    # 仅用于本地演示；生产密钥必须来自 KMS 或受控环境变量
    key = AESGCM.generate_key(bit_length=256)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # 同一密钥下绝不能重复使用 nonce
    aad = b"version=1|purpose=lab|tenant=demo"
    plaintext = b"demo-message-not-a-real-secret"

    ciphertext = aesgcm.encrypt(nonce, plaintext, aad)
    assert aesgcm.decrypt(nonce, ciphertext, aad) == plaintext

    # 改 1 字节就应触发认证失败，不能返回半截明文
    tampered = bytearray(ciphertext)
    tampered[-1] ^= 0x01
    try:
        aesgcm.decrypt(nonce, bytes(tampered), aad)
    except InvalidTag:
        tamper_result = "rejected"
    else:
        raise AssertionError("篡改密文未被拒绝")

    # Base64 只是可逆编码，不提供机密性
    encoded = base64.urlsafe_b64encode(plaintext)
    assert base64.urlsafe_b64decode(encoded) == plaintext
    print(
        "aead=ok "
        f"tamper={tamper_result} "
        f"key_bytes={len(key)} "
        "nonce_bytes=12 base64=encoding_only"
    )

if __name__ == "__main__":
    demo()
```

运行命令与预期输出：

```bash
python -m pip install "cryptography>=44"
python aead_demo.py
```

```text
aead=ok tamper=rejected key_bytes=32 nonce_bytes=12 base64=encoding_only
```

真实报错：解密时少传或多传 AAD，会抛出 `cryptography.exceptions.InvalidTag`。修法：加密和解密必须逐字节传入同一 `aad`，并将认证失败直接拒绝，不能捕获异常后返回明文。

**Lv2｜进阶升级（正规大厂目录结构）**

```text
crypto-audit/
├── app/password.py          # PBKDF2/Argon2 口令 KDF
├── app/aead.py              # AES-GCM 加解密与 AAD
├── app/keyring.py           # kid 版本、轮换与旧信封解密
├── audit/inventory.csv      # 算法、用途、数据等级、负责人
├── tests/vectors/           # 官方向量与篡改反例
└── .github/workflows/ci.yml # 向量回归、密钥扫描与许可证门禁
```

关键增量 `keyring_demo.py`：`kid` 写入信封头，新数据用 v2，历史 v1 密文仍能安全解密并逐步轮换。

```python
import os
import struct

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEYRING = {
    1: AESGCM(AESGCM.generate_key(bit_length=256)),
    2: AESGCM(AESGCM.generate_key(bit_length=256)),
}
LATEST_KID = 2

def seal(message: bytes, aad: bytes, kid: int = LATEST_KID) -> bytes:
    # 每条信封独立随机 nonce，同一密钥下重复使用会破坏 GCM
    nonce = os.urandom(12)
    ciphertext = KEYRING[kid].encrypt(nonce, message, aad)
    # kid 放进明文头以便选钥匙，但认证范围由 GCM tag 和 AAD 共同保护
    return struct.pack(">B", kid) + nonce + ciphertext

def open_sealed(envelope: bytes, aad: bytes) -> bytes:
    if len(envelope) < 1 + 12 + 16:
        raise ValueError("envelope too short")
    # 按信封中的版本号选历史密钥，未知版本直接拒绝而非猜测
    kid = envelope[0]
    if kid not in KEYRING:
        raise ValueError(f"unknown kid: {kid}")
    nonce, ciphertext = envelope[1:13], envelope[13:]
    return KEYRING[kid].decrypt(nonce, ciphertext, aad)

aad = b"schema=1|tenant=demo"
old_envelope = seal(b"old-record", aad, kid=1)
new_envelope = seal(b"new-record", aad)
# 新旧密钥并存时应各用各的 kid 解密，轮换不需要停机
assert open_sealed(old_envelope, aad) == b"old-record"
assert open_sealed(new_envelope, aad) == b"new-record"
tampered = bytearray(old_envelope)
tampered[-1] ^= 1
try:
    open_sealed(bytes(tampered), aad)
except InvalidTag:
    rejected = True
else:
    rejected = False
assert rejected and old_envelope[0] == 1 and new_envelope[0] == 2
print("rotate=ok old_kid=1 new_kid=2 tamper=rejected algorithm=AES-256-GCM")
```

运行与预期输出：

```bash
python keyring_demo.py
```

```text
rotate=ok old_kid=1 new_kid=2 tamper=rejected algorithm=AES-256-GCM
```

**Lv3｜准上线加固（Production Readiness Gate）**

- **密钥隔离**：密钥只从 KMS/HSM 或经审批的 Secret 注入，仓库只放 `REPLACE_WITH_KID` 与 `.env.example`；密钥材料、明文、nonce 不进日志、异常栈或工单。
- **可观测与健康**：结构化输出 `request_id`、`kid`、算法、结果与耗时，不记录明文/密文；启动时检查 KMS 可达与密钥版本，失败即拒绝服务而非降级明文。
- **稳定性与超时**：KMS 调用设 1 秒超时与有限重试，密钥轮换按幂等 `kid` 发布；认证失败快速终止，进程收到 `SIGTERM` 后清空内存密钥缓存。
- **算法与安全**：AEAD 固定 256 位密钥与 96 位随机 nonce，AAD 绑定版本/租户；口令用 Argon2id 或 PBKDF2-HMAC-SHA256 高强度参数，不用裸 SHA/MD5 或 Base64 冒充加密。
- **CI 与回滚**：CI 跑官方已知向量、篡改/错误 AAD 反例、已知密钥扫描与依赖许可证；发布前预置新 `kid`，验证旧数据可读后再切默认，回滚不删除旧密钥。
- **验收**：①AES-GCM 已知向量与 HMAC 常量时间比对全过；②密文/AAD 各篡改 1 字节均 100% 返回 `InvalidTag`，轮换后旧 `kid=1` 仍可解密。
- **简历**：示例写法（按审计清单替换数值）：审计 14 个自有模块，修复 5 项密钥或算法误用，已知向量/篡改测试 100% 通过，密钥轮换中断时间为 0。

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A：官方权威标准与文档入口
- OWASP Cryptographic Storage Cheat Sheet：`https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html`
- OWASP Password Storage Cheat Sheet：`https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html`
- NIST 后量子密码标准化官方页面：`https://csrc.nist.gov/projects/post-quantum-cryptography`
- Python `cryptography` 官方文档：`https://cryptography.io/`

**常用公开 RFC 标准速查**：

| RFC / FIPS | 主题 |
| :--- | :--- |
| `RFC 4648` | Base16 (Hex) / Base32 / Base64 / Base64URL 编码规范 |
| `RFC 2104` | HMAC 键控哈希消息认证码 |
| `RFC 5869` | HKDF 基于 HMAC 的密钥派生函数 |
| `RFC 8032` | EdDSA（含 Ed25519）数字签名算法 |
| `RFC 8446` | TLS 1.3 传输层安全协议 |
| `RFC 9106` | Argon2 抗内存侧信道口令哈希 |

#### 附录 B：关键概念核验速查

| 常见问题 | 准确结论 |
| :--- | :--- |
| Base64 能保护接口里的密码吗？ | 不能。Base64 无密钥，仅作传输编码，保密性为零 |
| 为什么不能用 `SHA-256` 直接存用户密码？ | 计算过快，泄露后易遭 GPU 字典撞库；应改用带盐慢哈希 `Argon2id`/`scrypt` |
| `AES-GCM` 中 Nonce 需要保密吗？ | 不需要保密，随密文公开传输；但同一密钥下必须唯一不重复 |
| JWT 默认是加密的吗？ | 常见 JWS 格式 JWT 仅做 Base64URL 编码 + 签名（防篡改），不保密，禁放敏感明文 |
| 为什么签名比对不能用 `==`？ | 普通字符串比较遇首个不匹配字节即返回，可能泄露耗时差异（时序侧信道） |

#### 附录 C：排障速查表

| 症状 | 常见根因 | 排查与修复 |
| :--- | :--- | :--- |
| `InvalidTag` 解密失败 | 密钥错、Nonce 截错、`aad` 不一致或密文被改 | 核对 `kid`、`nonce[:12]` 切分及拼装 `aad` 字节顺序 |
| 解码 Base64 报错 `Incorrect padding` | 使用了去填充的 Base64URL 或含换行空格 | 先 `strip()` 去除空白，按需补齐 `=` 并改用 `urlsafe_b64decode` |
| TLS 报 `CERTIFICATE_VERIFY_FAILED` | 缺中间证书、SAN 不匹配或本机时钟错误 | `openssl s_client` 核对链完整性、SAN 与系统日期 |
| 跨语言 `HMAC` 结果不一致 | 编码格式（Hex/Base64）、大小写或 JSON 空格差异 | 对原始字节流计算，统一 UTF-8 与小写 Hex/Base64 输出 |

#### R3 定向补强 · applied-cryptography-encoding-course

##### 反适用边界：什么时候不要用
- Base64、URL 编码与十六进制是表示方式，不能加密或认证；哈希适合完整性/口令派生输入，不用于需要还原的数据。 不要自创密码算法、拼接密钥、用 ECB 或固定 nonce 的 AES-GCM，改用标准库与文档推荐的 AEAD。
- MD5、SHA-1 不适合安全签名，简短 SHA-256 也不等于抗猜测口令；口令应使用 Argon2id/bcrypt/scrypt 等带盐慢 KDF 和官方参数建议。 签名与 MAC 别混：公钥签名让持私钥方认证，共享密钥 MAC 只适用于共享双方；不要把 JWT 的 base64 内容当隐私。

##### 官方工具清单
- **libsodium、 cryptography（Python）、OpenSSL 官方文档/示例**：选择经审计接口与安全随机数，核对返回码与认证失败，版本以官方当前资料为准。
- **NIST/项目标准化资料与 RFC 官方文档**：核对算法模式、nonce 长度、填充和迁移建议，不凭博客参数表。
- **标准测试向量与密钥容器工具**：验证正确实现与互操作，测试密钥仅限样例，不加载真实生产私钥。
- **浏览器 Web Crypto 与密钥管理服务官方文档**：认证加密的 nonce 必须唯一，密钥存受控环境并按用途分离。

##### 学习方法与结构图解
先分清要防窃听、篡改、抵赖还是猜口令，再选原语；假学习是能写“加密”函数却说不清密钥从哪来。每个实验先写威胁，再比较错误标签、空数据、错误密钥与篡改一字节。
```text
┌──────────────────────────┐
│ 明文 → 随机 DEK + nonce  │
│          │               │
│          ▼               │
│ AEAD 密文与认证标签      │
│          │               │
│          ▼               │
│ 密钥包装：KEK/公钥加密   │
│          │               │
│          ▼               │
│ 存版本/算法；解密先验标签│
└──────────────────────────┘
```

##### 最小实践闭环：一个小文件的安全封装
- 用库生成随机内容密钥，以认证加密写文件头、nonce、密文和标签；密钥意图用非对称公钥封装并获得必要私钥。 每次加密 new nonce，篡改密文头部和标签都必须失败且不输出部分明文；密钥轮换保留旧版本标识。
- 完成证据包括算法参数、随机来源、测试向量、加密/解密/拒绝案例、密钥不写进文件与仓库、失败日志不泄密以及弃用迁移说明。

##### 闭卷自测
<details class="qa-box">
<summary>1. 哈希加盐能还原密码吗？</summary>
<p>不能，也不需要；验证时重算派生值并以常量时间比较。随机盐防预计算，慢成本抵抗离线猜测。</p>
</details>
<details class="qa-box">
<summary>2. 同一 AES-GCM 密钥重复 nonce 会怎样？</summary>
<p>可能泄露明文关系并破坏认证。不得随机碰运气重复，应管理唯一 nonce 并在达到边界前轮换密钥。</p>
</details>
<details class="qa-box">
<summary>3. HMAC 与数字签名如何选？</summary>
<p>双方共享密钥时 MAC 证明持有者；需要公开验签和不可伪造归属时用非对称签名，但都需管理算法与密钥生命周期。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. **使用公开检验标准算法与成熟库**：`Argon2id`/`scrypt` 存密码、`AES-256-GCM`/`ChaCha20-Poly1305` 加密、`HMAC-SHA256` 验签、`Ed25519` 签名、`CSPRNG` 产生随机源。
2. **数据识别按三步推进**：先判 **Hex / Base64 / URL 编码** → 再查前 4 字节是否为 **Gzip / Zlib / ZIP / zstd 压缩魔数** → 最后判断是否进入加密层或私有二进制协议。
3. **审计优先看三类高危坑**：Java `Cipher.getInstance("AES")` 默认 ECB、固定常量 IV/Nonce、以及关闭 TLS 证书校验（`verify=False` / `setInsecure()`）。

### 二、常见问题与排查顺序
- 遇到 `AES-GCM` 固定 Nonce 或历史裸 MD5 密码库时：① 立刻生成带新 `kid` 的主密钥并修复代码为每次随机 Nonce；② 存量密码采用“旧哈希外套 Argon2id 过渡 + 登录成功无感升级纯 Argon2id”的平滑迁移方案；③ 接入 CI 静态规则与 `gitleaks` 防止回归。

### 三、随身工具箱
- Python 标准库 `hashlib` / `hmac` / `secrets` / `base64` 与 `cryptography`
- `openssl` CLI（证书链查看、Ed25519 密钥生成、TLS 诊断）
- OWASP Cheat Sheet Series（选型与参数核对）

> **工程口诀**：编码哈希莫混加密 → 密码慢算加盐底 → 数据认证用 AEAD → 密钥托管常轮换。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`AES`** | Advanced Encryption Standard | 主流对称加密标准：同一密钥加解密，速度快 |
| **`HMAC`** | Hash-based Message Authentication Code | 带共享密钥的消息防篡改签名 |
| **`SHA-256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对安装包是否被篡改 |
| **`TLS`** | Transport Layer Security | 传输层安全加密协议，给网络连接上锁（SSL 的现代版） |
| **`SHA256`** | Secure Hash Algorithm 256-bit | 安全哈希指纹算法，核对下载文件完整性 |
| **`MD5`** | Message-Digest Algorithm 5 | 老旧指纹算法，易碰撞伪造，禁用于密码或安全签名 |
| **`Ed25519`** | Edwards-curve Digital Signature | 高速安全的现代签名算法，SSH 密钥推荐 |
| **`OWASP`** | Open Worldwide App. Security Project | 权威 Web 安全组织，每年发布常见漏洞清单 Top 10 |
| **`RSA`** | Rivest–Shamir–Adleman | 经典非对称加密算法：公钥加密/验签，私钥解密/签名 |
| **`KMS`** | Key Management Service | 密钥管理服务：集中保管、轮换和审计加密主密钥 |
| **`UTF-8`** | Unicode Transformation Format 8-bit | 全球通用文字编码，保存文本和代码默认选它防中文乱码 |
| **`JSON`** | JavaScript Object Notation | 最常用的轻量数据格式，键值对写法，人机易读 |
| **`APK`** | Android Package | Android 应用安装包（`.apk`） |
| **`PKI`** | Public Key Infrastructure | 靠数字证书与签发机构（CA）建立可信身份的体系 |


### 精通级毕业验收项目与交付标准（实用密码学工程与常见编码/算法识别实战）

- **综合实战任务**：仅在自有/授权本地靶场完成一次「漏洞复现 → 根因定位 → 最小修复 → 回归验证」报告。核心检验术语：`AES`、`HMAC`、`SHA-256`、`TLS`。
- **安全与边界红线**：严禁对未授权目标执行扫描、渗透或攻击。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 附可复现证据与修复前后对比，不留新绕过口 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 只靠扫描器导出报告不验证，或只在前端做假拦截 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
