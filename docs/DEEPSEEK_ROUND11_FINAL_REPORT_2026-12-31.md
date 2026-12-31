# ZeroToJobHub 第十一轮代码实战升级终审报告

> 任务：`R11-T1 ~ R11-T10`  
> 状态：`DONE`，等待 PM 终审  
> 完成日期：`2026-12-31`  
> 范围：`77` 门技术课（`dev 44`、`client 16`、`ai 11`、`hw 6`）

## 一、总览

- `77 / 77` 门课程的 `#### 毕业最小交付` 已原位升级为 `Lv1 零基础最小版 → Lv2 正规大厂分层结构版 → Lv3 准上线加固门禁`，未新增空壳节号。
- `154 / 154` 个主代码块齐备（Lv1 77 块、Lv2 77 块）；Lv1 为 `28–65` 行、Lv2 为 `15–45` 行，均带中文“为什么这样写”注释。
- `77 / 77` 门具备大厂分层目录树，最大显示宽度 `70` 列，未超过 `72` 列红线；均有运行命令、预期输出、真实报错与修法、2 条验收标准及 1 句量化简历表述。
- QA1 提出的 `149` 项问题已全部销号：`resolved=149`、`remaining=0`；QA2 复跑 `40 / 40` 组正反例通过，另完成 `68 / 68` 个 Python 代码块 AST 解析。
- 全站 `verify_hub.py`、`release_check.py --check-only` 均返回 `PASS`；`R11-T10` 无损保活既有资产并完成串行收口。

## 二、改动范围与边界

- 本轮施工范围仅为 `docs/deepseek_round11_state.json` 所列 `77` 门课程的 Markdown、对应构建 HTML，以及 `R11-T10` 统一生成的状态、目录数据、索引哈希和本报告。
- `R11-T10` 串行执行：`inject_origins.py → build_catalog.py → release_check.py --check-only → verify_hub.py`。
- 最终真实数据：`courses=353`、`lessons=11432`、`catalog.js` 哈希前缀 `9cefc073`、`index.html` 静态计数 `11,432`；`data/catalog.js?v=9cefc073` 已同步。
- 最终 `courses/` 体积为 `105,418,383` 字节，即项目门禁口径 `100.534804 MiB`（`build_catalog.py` 显示 `100.53MB`）、十进制 `105.418383 MB`，低于 `103.5 MiB` 上限。
- 18 门镜像/数据驱动课基线 `398` 个受保护文件哈希复核：`protected_changed=0`。
- 未修改 `assets/*`、`scripts/*`、学习路线、分类与顺序；未新建测试文件；QA 临时目录已清理。仓库中既有的 `test_*.py` 为基线文件，本轮未新增或修改。
- 未打开浏览器、未执行任何 `git add / commit / push / reset --hard`。

## 三、77 门课程结果

| 任务 | 泳道 | 完成数 | 课程 |
|---|---|---:|---|
| R11-T1 | Worker-A | 11/11 | typescript-language-course；uniapp-taro-cross-platform-course；frontend-perf-core-web-vitals；java-core-se-course；maven-gradle-build-course；jvm-internals-gc-concurrency-tuning；web-scraping-compliance-course；computer-architecture-assembly-sim；api-grpc-graphql-course；auth-security-iam-course；backend-business-patterns-course |
| R11-T2 | Worker-A | 11/11 | saas-multitenant-arch-quota-audit；design-patterns-ddd-course；functional-programming-fp-course；wechat-alipay-payment-course；billing-ledger-reconciliation-fin-core；high-concurrency-net-io-course；distributed-systems-consensus-course；system-design-whiteboard-cases；sql-zero-to-pro；mongodb-document-db-course；nosql-storage-sharding-course |
| R11-T3 | Worker-B | 11/11 | gitops-argocd-helm-k8s-delivery；git-zero-to-pro；github-tools-mastery；gitlab-bitbucket-gitea-selfhost；svn-zero-to-pro；code-review-engineering-collaboration；software-testing-automation-course；api-load-testing-k6-jmeter-pytest；mobile-app-qa-appium-maestro-perf；applied-cryptography-encoding-course；cloud-k8s-container-security-defense |
| R11-T4 | Worker-B | 11/11 | privacy-compliance-data-security-pipl；enterprise-secops-course；btc-eth-tron-principles-course；blockchain-web3-course；reverse-engineering-zero-foundation；wireshark-network-forensics-course；windows-internals-dfir-course；linux-internals-dfir-memory-forensics；desktop-binary-analysis-defense-course；mobile-app-analysis-hardening-course；modern-re-ecosystem-rea-course |
| R11-T5 | Worker-C | 8/8 | harmonyos-arkts-course；flutter-dart-course；kotlin-multiplatform-kmp-compose；mobile-offline-sync-push-deeplink；electron-tauri-desktop-course；app-pc-store-publishing-course；android-init-boot-verified-boot；android-hal-aidl-selinux-treble |
| R11-T6 | Worker-C | 8/8 | android-camera-audio-media-hal；automotive-can-uds-doip-someip；autosar-qnx-hypervisor-course；car-projection-dev-course；automotive-electronics-adas；opengl-es-graphics-course；camera-isp-video-capture-course；realtime-media-server-rtc-course |
| R11-T7 | Worker-D | 11/11 | prompt-context-engineering-course；diffusion-image-ai-course；ai-ml-zero-foundation；cs-math-logic-foundation；dsa-algorithms-course；classic-ml-xgboost-course；pytorch-ai-engineering-course；transformer-huggingface-course；multimodal-vlm-vision-architecture-course；cv-embodied-ai-course；speech-ai-asr-tts-course |
| R11-T8 | Worker-D | 6/6 | electronics-circuits-foundation；pcb-kicad-emc-hardware-design-course；fpga-verilog-digital-ic-basics-course；semiconductor-chip-dev-course；bluetooth-wifi-wireless-course；electrician-strong-current-course |

### 主代码语言分布

按每门课 Lv1、Lv2 各取 1 个主代码块统计，共 `154` 块：Python `68`、Bash `21`、TS/TSX `18`、C++ `9`、Java `5`、JavaScript `4`、SystemVerilog `4`、Go `3`、Kotlin `3`、SQL `3`、XML `2`、YAML `2`、Solidity `2`、PowerShell `2`、ArkTS `2`、Dart `2`、Rust `1`、AIDL `1`、Protobuf `1`、配置片段 `1`。所有主代码语言均与该课技术栈匹配。

## 四、Triple-Pass 三次独立检查

| 检查 | 关键证据 | 结论 |
|---|---|---|
| Pass 1 完整度与语法 | 77 门结构有效、Lv1/Lv2 各 77 块、目录树最大 70 列、77 门均有输出/报错/修法/量化简历；QA2 实跑或编译 40/40 组，Python AST 68/68 | PASS |
| Pass 2 安全与原创度 | 初次 QA 149 项全部销号；`safety=0`、`banned=0`、跨课重复代码组 `0`、三门以上重复段落 `0`、稀疏注释块 `0`、简历占位 `0`、受保护文件变更 `0` | PASS |
| Pass 3 资产与全站门禁 | 目标课 `cards=toc=total=2237`、目标内联图解 `67→67`、全站图解 `329`、起源卡 `353`、先修卡 `335`、`ztjh-deepdive open=72`、外链脚本 `0`、注释泄漏 `0`、`v20/v13` 未降级 | PASS |

### QA 问题销号

- QA1：`149` 项，分布于 Worker-A `24`、Worker-B `49`、Worker-C `19`、Worker-D `57`。
- 类型：中文关键注释 `68` 项、量化简历 `40` 项、技术与运行实测 `41` 项。
- QA2：`resolved=149`、`remaining=0`、`ready_for_t10=true`。

## 五、三门不同语言完整代码原文抽样

以下均为对应课程 Lv1 主代码块的完整原文，未删行。

### 1. Java｜`java-core-se-course`

```java
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class OrderAggregator {
    record Offer(String supplier, long priceCents, boolean available) {}
    record Quote(String orderId, List<Offer> offers, long totalCents) {}

    interface Supplier {
        CompletableFuture<List<Offer>> load(String sku, ExecutorService pool);
    }

    static Supplier delayedSupplier(String name, long priceCents, boolean available) {
        return (sku, executor) -> CompletableFuture.supplyAsync(() -> {
            try {
                Thread.sleep(60);
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt(); // 捕获中断后恢复中断标记，让上层线程池能正确感知取消
                throw new IllegalStateException("supplier interrupted", interrupted);
            }
            return List.of(new Offer(name, priceCents, available));
        }, executor);
    }

    static Quote aggregate(String orderId, ExecutorService pool, List<Supplier> suppliers)
            throws Exception {
        List<CompletableFuture<List<Offer>>> futures = new ArrayList<>();
        for (Supplier supplier : suppliers) {
            futures.add(supplier.load("SKU-01", pool));
        }
        CompletableFuture.allOf(futures.toArray(CompletableFuture[]::new)) // 并发发起供应商请求，再统一等待，避免串行累加延迟
                .orTimeout(800, TimeUnit.MILLISECONDS) // 给整批供应商调用设置总预算，慢请求不能无限占用线程
                .join();

        List<Offer> valid = futures.stream()
                .flatMap(future -> future.join().stream())
                .filter(Offer::available)
                .sorted(Comparator.comparingLong(Offer::priceCents))
                .toList();
        long total = valid.stream().mapToLong(Offer::priceCents).sum();
        return new Quote(orderId, valid, total);
    }

    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(3);
        try {
            List<Supplier> suppliers = List.of(
                    delayedSupplier("华东仓", 12_900, true),
                    delayedSupplier("华南仓", 9_900, true),
                    delayedSupplier("停售仓", 11_000, false));
            Quote quote = aggregate("ORD-1001", pool, suppliers);
            System.out.println(quote.orderId() + " totalCents=" + quote.totalCents());
            quote.offers().forEach(offer ->
                    System.out.println(offer.supplier() + ":" + offer.priceCents()));
        } finally {
            pool.shutdownNow(); // 无论成功或失败都在 finally 收束线程池，避免进程挂住
        }
    }
}
```

### 2. SQL｜`sql-zero-to-pro`

```sql
PRAGMA foreign_keys = ON;  -- SQLite 默认外键检查关闭，显式打开才能约束关联表
DROP TABLE IF EXISTS ledger_entries;
CREATE TABLE ledger_entries (
  id INTEGER PRIMARY KEY,
  order_id TEXT NOT NULL,
  account TEXT NOT NULL,
  side TEXT NOT NULL CHECK (side IN ('DR', 'CR')),
  amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
  booked_at TEXT NOT NULL
);

INSERT INTO ledger_entries VALUES
  (1, 'ORD-1', 'cash',    'DR', 10000, '2026-12-01T09:00:00Z'),
  (2, 'ORD-1', 'cash',    'CR',    60, '2026-12-01T09:01:00Z'),
  (3, 'ORD-1', 'revenue', 'CR', 10000, '2026-12-01T09:02:00Z'),
  (4, 'ORD-2', 'cash',    'DR',  5000, '2026-12-02T10:00:00Z'),
  (5, 'ORD-2', 'revenue', 'CR',  5000, '2026-12-02T10:01:00Z'),
  (6, 'ORD-3', 'cash',    'CR',  1000, '2026-12-03T11:00:00Z'),
  (7, 'ORD-3', 'revenue', 'DR',  1000, '2026-12-03T11:01:00Z');

WITH signed_entries AS (
  SELECT account,
         substr(booked_at, 1, 10) AS biz_date,
         CASE side WHEN 'DR' THEN amount_cents ELSE -amount_cents END AS net_cents  -- 借方取正、贷方取负，先把符号统一再按日汇总
  FROM ledger_entries
  WHERE account = 'cash'
),
daily AS (
  SELECT biz_date, SUM(net_cents) AS net_cents
  FROM signed_entries
  GROUP BY biz_date
)
SELECT biz_date,
       net_cents,
       SUM(net_cents) OVER (
         ORDER BY biz_date
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW  -- 窗口累计从首日滚到当日，明确得到运行余额
       ) AS running_cents
FROM daily
ORDER BY biz_date;

SELECT SUM(CASE side WHEN 'DR' THEN amount_cents ELSE -amount_cents END) AS ending_cash  -- 期末现金用同一符号口径全量复核，不能只看窗口最后一行
FROM ledger_entries
WHERE account = 'cash';
```

### 3. Python｜`ai-ml-zero-foundation`

```python
import math
import random

def make_data(seed=7):
    # 固定随机种子与生成顺序，任何指标变化都能归因到模型或切分策略。
    rng = random.Random(seed)
    rows = []
    for i in range(60):
        x = rng.gauss(0, 1) + (0.8 if i % 3 == 0 else 0.0)
        label = 1 if (i % 3 == 0 or rng.random() < 0.08) else 0
        rows.append(([x], label))
    return rows

def sigmoid(z):
    return 1 / (1 + math.exp(-z))

def train(rows, epochs=80, lr=0.15):
    w, b = 0.0, 0.0
    for _ in range(epochs):
        gw = gb = 0.0
        for xs, y in rows:
            # 逻辑回归的梯度按样本累加后再取均值，避免批量越大步长越猛。
            error = sigmoid(w * xs[0] + b) - y
            gw += error * xs[0]
            gb += error
        n = len(rows)
        w -= lr * gw / n
        b -= lr * gb / n
    return w, b

def scores(rows, model):
    w, b = model
    # 先累计混淆矩阵再派生指标，确保准确率、精确率与召回率口径一致。
    tp = fp = fn = tn = 0
    for xs, y in rows:
        pred = 1 if sigmoid(w * xs[0] + b) >= 0.5 else 0
        tp += int(pred == 1 and y == 1)
        fp += int(pred == 1 and y == 0)
        fn += int(pred == 0 and y == 1)
        tn += int(pred == 0 and y == 0)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"accuracy": (tp + tn) / len(rows), "precision": precision,
            "recall": recall, "f1": f1}

rows = make_data()
random.Random(7).shuffle(rows)
train_rows, test_rows = rows[:42], rows[42:]
# 空测试集会令准确率分母归零，必须在进入评估前明确失败。
assert test_rows, "test split must not be empty"
model = train(train_rows)
print({k: round(v, 3) for k, v in scores(test_rows, model).items()})
```

## 六、实机运行与未实机验证清单

### 已实机运行或编译

QA2 共执行 `40 / 40` 组正反例与语法/运行检查，主要包括：

- Python `3.11.6`：`68 / 68` 个 Python 代码块经 `ast.parse` 通过；实际运行代码评审门禁、ADR 校验、证据链、Prompt 评测、Diffusion、AI-ML、数理逻辑、DSA、Transformer、电子、PCB、强电、PIPL 等正反例。
- Node `24.15.0` / npm `11.12.1`：离线同步、深链验签、RTC 信令、Electron IPC 安全等 TypeScript/JavaScript 样例实际运行通过。
- JDK `17.0.20.1`：Android Camera Java 门禁样例实际编译运行，输出 `runs=10 frames=3000 dropped=0 maxDrift=20ms alive=0`。
- Android Build-Tools `34.0.0`：AIDL 两条命令退出码均为 `0`，生成 8 个 C++ 绑定文件。
- Android NDK `29.0.14206865` / Clang 21：Camera OES、Bluetooth 帧、AUTOSAR 环形缓冲区 C++17 样例 `-fsyntax-only` 通过。
- 其余工具实测输出包括：代码评审 `review_gate=PASS`、离线同步 `pending=0`、深链 `tampered/replay/expired=true`、RTC `hmac=ok`、Prompt 注入拒绝 `1/2`、AI-ML 指标 `accuracy=0.778`、DSA `two_sum_fuzz=PASS 200`、Transformer `future_masked=True`、PIPL `leftover=0`。

### 未实机编译或未连接真实服务

- Kotlin/Gradle、Android 真机。
- Go 工具链。
- Rust/Cargo/Tauri 桌面打包。
- Dart/Flutter 构建与设备运行。
- Icarus Verilog、Verilator、EDA 时序与综合工具；FPGA/芯片逻辑仅完成代码、命令与 API 人工核对，Lv2 SVA 明确要求支持完整并发 SVA 的仿真器。
- Docker、Kubernetes、Helm、kind、kubeconform、Argo CD 集群；GitOps 样例未连接真实集群。
- SVN/svnadmin、PostgreSQL `psql`、MongoDB `mongosh`。
- Foundry/Solidity、GDB/binutils、YARA、tshark。
- GLFW/OpenGL GPU、Android DHU、QNX SDK、AOSP 与授权车机。
- Firebase、APNs、Maestro 及任何真实云端凭据。

上述项目仅报告静态核对、可用语法检查或明确的未实机边界，未冒充真机/集群通过。

## 七、最终命令与原样输出

### 执行顺序

```text
python -B E:\ZeroToJobHub\scripts\inject_origins.py
python -B E:\ZeroToJobHub\scripts\build_catalog.py
python -B E:\ZeroToJobHub\scripts\release_check.py --check-only
python -B E:\ZeroToJobHub\scripts\verify_hub.py
```

同步 `index.html` 后，再次执行 `release_check.py --check-only` 与 `verify_hub.py`，结果仍为 PASS。

### 收口输出

```text
[OK] inject_origins: updated=0 / 353, missing=0
[OK] courses=353 (IT=216, hobby=137), lessons=11432, total_size=100.53MB, catalog.js=580.8KB, course-details.js=562.6KB, search-index.js=1604.3KB (17138 headings)
[OK] CSS brace balance verified (4 files)
[OK] JS syntax verified (5 files)
[OK] release_check --check-only passed
```

### `verify_hub.py` 末 5 行原文

```text
Courses: 353 (IT=216, hobby=137), Lessons=11432, Size=100.53MB
Unique done keys: 353 / 353
External scripts: 0, gstatic remnants: 0
Scratch source path absent on this Windows user (skipped); mirrored courses intact in courses/: 17/17
PASS: ZeroToJobHub static portal passed all checks!
```

## 八、最终资产与仓库声明

- 全站内联图解 `329`，起源卡 `353`，先修卡 `335`，`ztjh-deepdive` 展开态 `72`。
- 目标 77 门课 `cards == toc == total == 2237`，目标内联图解 `67 == 67`，目标起源卡 `77`，目标先修卡 `77`。
- `unified-theme.css?v=20` 与 `reader-chrome.js?v=13` 在 353 门原生 HTML 中均保留；外链脚本 `0`；正式口径 HTML 注释泄漏 `0`。
- `data/catalog.js` 的 SHA-256 前 8 位为 `9cefc073`，与 `index.html` 中 `data/catalog.js?v=9cefc073` 一致。
- 未开浏览器，未新建测试文件，未执行 `git add`、`git commit`、`git push` 或 `git reset --hard`。

结论：`R11-T1 ~ R11-T10` 已完成并完成三次独立自检，等待 PM 终审。
