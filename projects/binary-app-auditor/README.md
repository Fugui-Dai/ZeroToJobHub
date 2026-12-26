# Binary & App Static Security Auditor（零依赖合规安全体检实战工程）

> **工程定位与法律边界**：本项目是 `ZeroToJobHub` 配套的第 4 套可运行实战作品集工程，100% 使用 **Python 3 标准库（零第三方依赖）** 实现，严格服务于**自有软件构建产物发版前自检、移动 APK/压缩包合规审计、蓝队隔离样本静态初筛与 DevSecOps CI 安全门禁**。严禁用于未经授权扫描或分析他人系统与商业软件。

---

## 核心能力（零依赖纯标准库实现）

1. **真实魔数识别（Magic Bytes）**：不轻信文件后缀，自动识别 Windows PE（`.exe`/`.dll`）、Linux ELF（含 Android `.so`）、macOS/iOS Mach-O（含 Fat 通用二进制）、ZIP/APK/IPA/JAR 与文本源码；并自动告警**后缀名伪装异常**（如可执行文件伪装成 `.jpg`/`.pdf`）。
2. **安全分块哈希与精确香农熵（Shannon Entropy）**：64 KB 流式分块计算 `SHA256`，并按需评估文件及节区熵值（自动标示 `> 7.2` 的高熵加壳/加密异常信号）。
3. **纯 `struct` PE 安全深度体检**：
   - 解析 `e_lfanew`、`PE\0\0`、PE32 / PE32+、`DllCharacteristics`（核验 **ASLR / DEP-NX / Control Flow Guard** 是否开启）；
   - 遍历全部节表，检查是否存在同时可写又可执行（**RWX**）的危险节区及高熵代码节。
4. **纯 `struct` ELF 安全深度体检**：
   - 解析 32/64 位与大小端序，核验是否开启 **PIE**（`ET_DYN`）、是否存在危险 **RWX** `PT_LOAD` 段、以及是否开启栈不可执行（`PT_GNU_STACK` 非执行）与 `PT_GNU_RELRO`。
5. **安全 ZIP / APK / IPA 合规巡检**：
   - 检查是否包含 **Zip Slip 路径穿越条目**（如 `../`）；
   - 检查压缩包内是否误打入敏感残留文件（`.env`、`.keystore`、`.jks`、`.p12`、`.pem`、`.key`、`.map` SourceMap）；
   - 识别 Android APK 结构（`AndroidManifest.xml`、`classes.dex`、`lib/` ABI 清单）。
6. **脱敏密钥与自定义规则引擎（`sample_rules.json`）**：
   - 扫描常见私钥头、明文密钥前缀与禁用调试开关（如 `android:debuggable="true"`、`verify=False`）；
   - 告警报告对疑似敏感值强制**自动脱敏打码**（`ABCD****WXYZ`），绝不将真实密钥原样打印进 CI 日志。
7. **多格式输出与 CI 门禁退出码**：支持终端摘要、结构化 `--format json` 与评审级 `--format md` 报告；支持 `--fail-on high` 返回非零退出码阻断高危发版。

---

## 快速运行

```bash
# 1. 扫描本地构建产物目录并在终端输出 Markdown 体检报告
python auditor.py ./dist --format md

# 2. 扫描单个自有可执行文件或 APK，并导出 JSON 报告到文件
python auditor.py ./my_release.apk --rules ./sample_rules.json --format json --out ./audit_report.json

# 3. 接入 CI 安全门禁：一旦检出 high 级别风险即返回退出码 2 阻断合入
python auditor.py ./dist --format md --out ./audit_report.md --fail-on high
```

---

## 求职简历与面试 STAR 讲解参考

- **背景与痛点**：团队发版前人工核查桌面二进制与 APK 容易遗漏调试标志、硬编码密钥、RWX 异常节区或误打入 `.env`/`.keystore` 文件。
- **架构亮点**：零外部依赖纯标准库实现；流式分块防大文件 OOM；只读模式绝不执行样本；内置 Zip-Slip 与密钥脱敏双防线；规则与代码解耦（`sample_rules.json`），可直接嵌入 GitHub Actions / GitLab CI。
- **可扩展二次开发方向（建议写进你自己的 GitHub 提交记录）**：
  1. 接入 SARIF 2.1.0 输出格式，直接对接 GitHub Code Scanning；
  2. 为 Android APK 增加 `aapt2` 权限白名单 Diff 检查；
  3. 集成 `yara-python` 可选插件加载自定义蓝队规则目录。
