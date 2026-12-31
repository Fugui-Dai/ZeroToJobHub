# 计算机视觉（OpenCV/YOLO）与具身智能仿真入门（20 课 + 3 附录）


> **合规与安全红线**：视觉采集与目标识别严禁用于非法偷拍、侵犯他人隐私或危险攻击用途；开源权重优先选择 `.safetensors` 或经核验的官方发布源，拒绝加载陌生 `.pkl`/`.pt` Pickle 文件；真机机械臂与移动机器人调试阶段必须具备独立硬件物理急停（E-stop）开关、软硬限位与安全围栏。

> **前置知识与本课定位**：请先掌握 [《Python 基础》](../python-zero-to-job/Python_零基础到后端自动化与AI教程.html) 与 [《数理逻辑桥接课》](../cs-math-logic-foundation/程序员与AI零基础数理逻辑桥接课.html)，后续衔接 [《PyTorch 与 AI 工程化》](../pytorch-ai-engineering-course/PyTorch_RAG工程化_测评与本地推理部署教程.html) 与 [《机器人 ROS 2》](../robotics-ros2-course/机器人与ROS2_具身智能实战教程.html)。

## 阶段一：图像本质与 OpenCV 实战（第 1–6 课）

### 第 1 课 `【核心必学】` 计算机眼里的图片只是“数字矩阵”

- **大白话定义与类比**：图像在内存中是一个三维整数表格（类似三张叠在一起的 Excel 表）。一张 `1080P` 彩色图在 NumPy 中是形状为 `(1080, 1920, 3)`、`dtype=uint8` 的数组——依次对应 `(高度 H, 宽度 W, 通道数 C)`，每个元素取值范围 `0~255`。灰度图则是二维矩阵 `(H, W)`。
- **典型内存占用估算公式**：`单帧原始字节数 = H × W × C × 字节宽(uint8=1, float32=4)`。

| 分辨率 | 格式 | 张量形状 `(H, W, C)` | 单帧内存 (`uint8`) | 单帧内存 (`float32` 推理输入) | 30 FPS 原始带宽 |
| :--- | :--- | :--- | ---: | ---: | ---: |
| `640×640` | YOLO 常用输入 | `(640, 640, 3)` | 1.17 MB | 4.69 MB | 35.2 MB/s |
| `1280×720` | 720P 监控 | `(720, 1280, 3)` | 2.64 MB | 10.55 MB | 79.1 MB/s |
| `1920×1080` | 1080P 工业相机 | `(1080, 1920, 3)` | 5.93 MB | 23.73 MB | 178.0 MB/s |
| `3840×2160` | 4K 检测画面 | `(2160, 3840, 3)` | 23.73 MB | 94.92 MB | 711.9 MB/s |

- **全链路张量流与系统架构图**：

```text
工业相机/视频帧 (H×W×3, uint8, BGR)
        │  cv2.cvtColor(BGR→RGB) + letterbox/resize + /255.0
        ▼
神经网络输入张量 (B×3×640×640, float32/fp16, NCHW)
        │  Backbone → Neck → Head (ONNX Runtime / TensorRT)
        ▼
原始预测框 (B×N×(4+1+num_classes)) → 置信度过滤 → NMS 去重
        │  结合内参 K + 深度 Z + 手眼外参 T_cam2base
        ▼
机器人基座 3D 位姿 (x, y, z, roll, pitch, yaw) → MoveIt 2 / 急停限幅层
```

- **标准工程目录与主流工具**：
  - 目录骨架：`datasets/`（`images/{train,val,test}`、`labels/{train,val,test}`、`data.yaml`）、`configs/`（超参与相机内参 YAML）、`scripts/`（标注质检、训练、导出与评估脚本）、`weights/`（仅放经 SHA256 核验的 `.safetensors` / `.onnx` / `.engine`）。
  - **IDE 与可观测工具**：推荐使用 **PyCharm** 或 **VS Code（Python / Jupyter 扩展）** 编写与调试代码（勿用系统记事本）；配合 **Jupyter Notebook** 做单帧图像交互验证，训练阶段用 **`nvtop` / `nvidia-smi dmon`** 监控 GPU 显存与利用率，用 **TensorBoard / Weights & Biases** 追踪 loss、`mAP@0.5` 与学习率曲线；可视化模型结构使用 **Netron**。
- **典型错误 vs 正确写法（BGR 与 RGB、NHWC 与 NCHW）**：

| 维度 | 错误写法 | 正确写法 |
| :--- | :--- | :--- |
| **通道顺序** | `img = cv2.imread("a.jpg"); plt.imshow(img)`（OpenCV 读入为 `BGR`，直接显示/送入 PyTorch 会偏蓝掉点） | `rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` |
| **维度排布** | 直接把 OpenCV `(H, W, C)` `uint8` 喂给 PyTorch | `tensor = torch.from_numpy(rgb).permute(2, 0, 1).float().div_(255.0).unsqueeze(0)` |
| **中文路径** | `cv2.imread("D:/测试/图.jpg")`（Windows 下静默返回 `None`） | `cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)` |

- **最小可运行验证（安装依赖以官方最新文档为准）**：

```python
import cv2
import numpy as np

bgr = cv2.imread("sample.jpg")
if bgr is None:
    raise FileNotFoundError("读取失败：检查文件路径或中文路径兼容")
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
chw_f32 = np.transpose(rgb, (2, 0, 1)).astype(np.float32) / 255.0
print("OpenCV HWC uint8:", bgr.shape, bgr.dtype, "| 模型 CHW float32:", chw_f32.shape, chw_f32.dtype)
```

- **高频术语速查**：`HWC/CHW`（高宽通道/通道高宽排列）、`stride`（步长）、`ROI`（感兴趣区域）、`letterbox`（保持宽高比补灰边缩放，防目标被拉扁变形）、`VRAM`（显卡显存）。

### 第 2 课 `【核心必学】` 灰度化、缩放、裁剪与色彩空间（HSV）

- **核心问题**：RGB 三个通道同时耦合颜色与亮度。环境光变暗 30% 时，同一红色果子的 `R/G/B` 数值会整体漂移，写死 RGB 阈值会立刻失效。
- **`HSV` 解耦原理**：
  - `H`（Hue 色调）：OpenCV 中 `uint8` 范围为 **`0~179`**（并非 `0~360`，因单字节上限 255），其中红色跨两端（`0~10` 与 `170~179`）。
  - `S`（Saturation 饱和度）：`0~255`，过滤发白反光或灰暗背景。
  - `V`（Value 明度）：`0~255`，控制允许的光照强弱区间。
- **缩放插值与切片规则**：缩小图像优先用 `cv2.INTER_AREA`（抗锯齿），放大图像用 `cv2.INTER_LINEAR` 或 `cv2.INTER_CUBIC`；分割掩码（Mask）缩放必须用 **`cv2.INTER_NEAREST`**，否则插值会造出不存在的类别 ID。切片顺序固定为 `img[y1:y2, x1:x2]`（行/高 `y` 在前，列/宽 `x` 在后）。

```python
import cv2
import numpy as np

bgr = cv2.imread("apple.jpg")
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
# 红色在 OpenCV HSV 中跨越 0 与 179 两端，需要双区间合并
mask_low = cv2.inRange(hsv, np.array([0, 120, 70]), np.array([10, 255, 255]))
mask_high = cv2.inRange(hsv, np.array([170, 120, 70]), np.array([179, 255, 255]))
red_mask = cv2.bitwise_or(mask_low, mask_high)

# 裁剪右上角 ROI 并防越界
h, w = bgr.shape[:2]
roi = bgr[0:h // 2, w // 2:w].copy()  # .copy() 避免切片视图连带改写原图
```

- **常见错误 vs 正确做法**：
  - 错误：`cv2.inRange(hsv, [0, 120, 70], [10, 255, 255])` 只取一侧，漏掉一半偏紫红像素；直接写 `mask` 放大用 `INTER_LINEAR` 导致标签值从 `{0, 1}` 变成 `{0, 0.4, 1}`。
  - 正确：红色合并双区间；Mask 缩放强制 `INTER_NEAREST`；裁剪后如需修改像素先 `.copy()`。

### 第 3 课 `【核心必学】` 滤波降噪、二值化与边缘检测（Canny）

- **标准传统视觉流水线**：`灰度化 → 高斯/中值滤波去噪 → 自适应阈值二值化 → 形态学开闭运算 → Canny 边缘 / findContours 轮廓分析 → 几何过滤与亚像素测量`。
- **算子选型对照表**：

| 算子 | 适用场景 | 关键参数与坑 |
| :--- | :--- | :--- |
| `GaussianBlur` | 高斯随机传感器噪点 | 核大小 `(k, k)` 必须为奇数（如 `(5, 5)`） |
| `medianBlur` | 椒盐噪点（孤立黑白坏点） | 核大小为奇数整数，保留边缘锐度优于均值滤波 |
| `bilateralFilter` | 保边去噪（金属拉丝/皮肤） | 耗时较高，实时流慎开大 `d` |
| `adaptiveThreshold` | 光照不均匀的文档/工业件 | `blockSize` 为奇数且 `>=3`；全局 `threshold` 在阴影处会整片丢失 |
| `MORPH_OPEN / CLOSE` | 开运算去孤立白点；闭运算填黑孔 | 核大小按目标最小缺陷尺寸设定 |

```python
import cv2

gray = cv2.imread("part.png", cv2.IMREAD_GRAYSCALE)
blur = cv2.GaussianBlur(gray, (5, 5), 0)
binary = cv2.adaptiveThreshold(
    blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 15, 3
)
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
clean = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
clean = cv2.morphologyEx(clean, cv2.MORPH_CLOSE, kernel)

edges = cv2.Canny(clean, threshold1=50, threshold2=150)
cnts, _ = cv2.findContours(clean, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
valid = [c for c in cnts if cv2.contourArea(c) > 200]
print(f"检出有效零件轮廓数: {len(valid)}")
```

- **工程边界**：背景干净、打光固定的工厂尺寸测量与有无检测，传统 OpenCV 在普通 CPU 上单帧耗时 `< 2 ms`、零标注成本、可解释性强，不要盲目替换为大模型。注意 OpenCV 4.x 中 `findContours` 返回 2 元组 `(contours, hierarchy)`，老教程的 3 元组解包会直接报 `ValueError`。

### 第 4 课 `【核心必学】` 相机标定与畸变矫正（内参/外参）

- **问题定义**：广角与工业镜头存在径向畸变（桶形/枕形弯曲）与切向畸变，直线边缘会弯曲；且单张像素图缺少“1 像素等于多少毫米”的物理比例尺。
- **针孔相机模型与参数口径**：
  - **内参矩阵 `K`**（3×3）：焦距 `(fx, fy)`（像素单位）、主点光心 `(cx, cy)`。
  - **畸变系数 `dist`**：`(k1, k2, p1, p2, k3)`（鱼眼镜头需改用 `cv2.fisheye` 模块）。
  - **外参 `(R, t)`**：相机相对世界坐标系（或机器人基座/标定板）的旋转矩阵 `R` 与平移向量 `t`。
  - **投影公式**：`u = fx * (X / Z) + cx`，`v = fy * (Y / Z) + cy`（`X, Y, Z` 与 `t` 必须统一为米 `m` 或毫米 `mm`）。
- **标定执行流程**：打印高平整度棋盘格（测量实际方格边长，精度 0.1 mm）→ 固定焦距与光圈，覆盖画面四角与不同倾角拍 15–20 张 → `findChessboardCorners` + `cornerSubPix` 亚像素精化 → `calibrateCamera` → 验收 **重投影误差 RMS `< 0.5 px`**。

```python
import cv2
import numpy as np

# 以内角点 9x6、单格边长 0.025m 为例
pattern = (9, 6)
objp = np.zeros((pattern[0] * pattern[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:pattern[0], 0:pattern[1]].T.reshape(-1, 2) * 0.025

# objpoints / imgpoints 需从 15~20 张不同姿态棋盘格图提取
# ret, K, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, img_size, None, None)
# 实时视频流先算映射表再 remap，比逐帧 undistort 快 3~5 倍
# map1, map2 = cv2.initUndistortRectifyMap(K, dist, None, K, img_size, cv2.CV_16SC2)
# rectified = cv2.remap(frame, map1, map2, cv2.INTER_LINEAR)
```

- **常见坑点**：误用棋盘格“黑白方块总数”代替“内角点行列数”（10×7 方格的内角点是 `9×6`）；标定过程中触碰镜头对焦环导致焦距改变（内参立刻作废）；实时流里循环调 `cv2.undistort()` 拖慢帧率，未缓存 `initUndistortRectifyMap`。

### 第 5 课 `【核心必学】` 几何透视变换（鸟瞰图 IPM 与文档扫描）

- **单应性（Homography）直觉**：斜拍平面（桌面发票、路面车道线）会产生近大远小的透视变形。确定平面上 4 个非共线角点与目标标准矩形的 4 个对应点，即可求出 3×3 单应性矩阵 `M`，完成正投影拉直或俯视鸟瞰图（IPM）生成。
- **角点排序防扭曲**：手动或轮廓提取的 4 个点顺序可能错乱，导致输出画面折成“蝴蝶结”。标准排序法：`x+y` 最小为左上、最大为右下；`y-x` 最小为右上、最大为左下。

```python
import cv2
import numpy as np

def order_quad_points(pts: np.ndarray) -> np.ndarray:
    pts = pts.reshape(4, 2).astype(np.float32)
    s = pts.sum(axis=1)
    diff = np.diff(pts, axis=1).reshape(-1)
    return np.array([pts[np.argmin(s)], pts[np.argmin(diff)], pts[np.argmax(s)], pts[np.argmax(diff)]], dtype=np.float32)

src = order_quad_points(np.array([[120, 80], [520, 60], [590, 420], [50, 400]]))
dst_w, dst_h = 600, 800
dst = np.array([[0, 0], [dst_w - 1, 0], [dst_w - 1, dst_h - 1], [0, dst_h - 1]], dtype=np.float32)
M = cv2.getPerspectiveTransform(src, dst)
warped = cv2.warpPerspective(cv2.imread("doc.jpg"), M, (dst_w, dst_h))
```

- **适用边界**：透视变换严格依赖“**目标落在同一平面**”假设。对有高度起伏的立体物体强做 IPM，物体顶部会沿射线方向严重拉长变形；此时必须引入深度图或 3D 标定。

### 第 6 课 `【核心必学】` 视频流读取与帧率控制

- **实时延迟预算**：目标 `30 FPS` 时，每帧总耗时（解码 + 预处理 + 推理 + 后处理 + 渲染）必须 `< 33.3 ms`；`60 FPS` 必须 `< 16.6 ms`。
- **单线程读流积压坑**：`cv2.VideoCapture`（尤其 RTSP 网络摄像头）内部有帧缓冲队列。若推理单帧耗时 `80 ms` 而相机按 `30 FPS` 推流，单线程循环会持续读到几秒前的历史积压帧，造成“画面越来越滞后”。
- **双线程最新帧覆盖架构**：

```text
[相机解码线程] ──连续 cap.read()──► [共享单槽位 LatestFrame + Lock]
  ──取最新覆盖旧帧──► [推理/显示线程]
```

```python
import threading
import time
import cv2

class LatestFrameReader:
    def __init__(self, src):
        self.cap = cv2.VideoCapture(src)
        self.lock = threading.Lock()
        self.frame = None
        self.running = True
        self.t = threading.Thread(target=self._loop, daemon=True)
        self.t.start()

    def _loop(self):
        while self.running:
            ok, f = self.cap.read()
            if ok:
                with self.lock:
                    self.frame = f
            else:
                time.sleep(0.01)

    def read_latest(self):
        with self.lock:
            return None if self.frame is None else self.frame.copy()

    def stop(self):
        self.running = False
        self.t.join(timeout=1.0)
        self.cap.release()
```

- **排查要点**：Linux/Docker 下拉流 RTSP 卡死常见原因为默认 UDP 丢包，可在打开前设置环境变量 `OPENCV_FFMPEG_CAPTURE_OPTIONS="rtsp_transport;tcp"`；显式设置 `cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)`，并在退出时 `release()` 防止设备文件句柄泄漏。

## 阶段二：现代深度学习视觉与 YOLO（第 7–12 课）

### 第 7 课 `【核心必学】` 四大任务分清：分类、检测、分割、姿态估计

| 任务类型 | 典型输出张量/结构 | 标注成本（相对） | 算力开销（相对） | 典型落地场景 |
| :--- | :--- | :--- | :--- | :--- |
| **图像分类** | `[num_classes]` 整图概率 | 低（整图打 1 个标签） | 低 | 产线有无/良品粗筛 |
| **目标检测** | `[N, 6]`（`x1,y1,x2,y2,conf,cls`） | 中（矩形框） | 中 | 安全帽、车流统计、货架盘点 |
| **实例分割** | 框 + `[N, H, W]` 像素级掩码 | 高（多边形轮廓） | 较高 | 机械臂不规则工件抓取、缺陷面积计算 |
| **姿态估计** | 框 + `[N, K, 3]`（`x,y,vis` 关键点） | 高（逐关节标点） | 中偏高 | 动作规范分析、跌倒检测、工业表盘指针读数 |

- **选型原则**：能用低维输出解决的业务绝不上高维任务。例如只判断零件是否缺失用分类即可；需要抓取扁平纸箱中心可用检测，需要避让异形管件边缘才上实例分割。

### 第 8 课 `【核心必学】` `YOLO` 目标检测为什么这么火？

- **单阶段 vs 两阶段核心差异**：两阶段检测器（如 Faster R-CNN）先通过 RPN 生成候选框，再逐框 RoI Pooling 分类回归，计算冗余；YOLO 将检测统一为网格级回归/分类，单次前向即可并行输出多尺度（`P3/8`, `P4/16`, `P5/32`）全部目标框，兼顾高吞吐与高精度。
- **典型推理张量维度拆解（以 640×640、80 类为例）**：
  - `P3` 特征图 `80×80`（负责小目标）= 6400 锚点
  - `P4` 特征图 `40×40`（负责中目标）= 1600 锚点
  - `P5` 特征图 `20×20`（负责大目标）= 400 锚点
  - 合计 `8400` 个候选预测，经置信度阈值初筛 + **NMS（非极大值抑制）** 去重得到最终目标（部分端到端架构如 RT-DETR / 新一代无 NMS 头可省去后处理 NMS）。
- **商用开源许可证红线**：Ultralytics YOLO 等生态中部分版本与模型采用 **`AGPL-3.0`** 强传染许可，若企业闭源商用分发或提供网络服务须核实是否需购买商业许可或改用 **`Apache-2.0 / MIT`** 协议替代（如 RT-DETR 官方实现、PP-YOLOE、YOLOX 等，具体以仓库最新 `LICENSE` 文件为准）。
- **最小推理示例（API 以 Ultralytics 官方最新文档为准）**：

```python
from ultralytics import YOLO

# 确认权重来源可信与业务许可合规；首次测试用轻量 n/s 模型建立基线
model = YOLO("yolo11n.pt")  # 示例名称，请核验官方最新版本与协议
results = model.predict(source="street.jpg", imgsz=640, conf=0.25, iou=0.5, device=0)
for box in results[0].boxes:
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    print(f"cls={int(box.cls[0])} conf={float(box.conf[0]):.2f} box=({x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f})")
```

### 第 9 课 `【核心必学】` 数据标注与划分防作弊铁律

- **YOLO TXT 标签格式规范**：每张图同名 `.txt` 文件，每行 5 个浮点数（空格分隔）：`class_id x_center y_center width height`，坐标全部除以原图宽高归一化到 `[0, 1]`。`class_id` 从 `0` 开始连续编号，必须与 `data.yaml` 中 `names` 严格对齐。
- **典型数据泄漏事故**：把一段 30 FPS 监控视频抽成 3,000 张图再随机 `8:2` 切分，相邻帧几乎完全一致，训练集与验证集共享同一背景、同一行人、同一光照，离线 `mAP` 虚高至 `99%`，现场切换摄像头即崩溃。
- **正确分组划分规范**：按 **视频片段 / 机位 / 日期 / 批次** 为最小原子组切分（Group Split）；确保训练、验证、测试三集分布独立，并且类别长尾样本在每组有合理覆盖。
- **开训前必做 20 张标签反画质检脚本**：

```python
import cv2
from pathlib import Path

def visualize_yolo_label(img_path: str, label_path: str, out_path: str):
    img = cv2.imread(img_path)
    h, w = img.shape[:2]
    for line in Path(label_path).read_text(encoding="utf-8").splitlines():
        cid, xc, yc, bw, bh = map(float, line.split())
        x1, y1 = int((xc - bw / 2) * w), int((yc - bh / 2) * h)
        x2, y2 = int((xc + bw / 2) * w), int((yc + bh / 2) * h)
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(img, str(int(cid)), (x1, max(15, y1 - 4)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.imwrite(out_path, img)
```

- **标注口径一致性检查**：明确“遮挡超过 50% 是否标注”“截断目标是否标满可见部分”“密集粘连物体框紧还是框松”。80% 的检测精度问题来自脏标、漏标与难例缺失，而非骨干网络参数不足。

### 第 10 课 `【核心必学】` 核心评估指标：`IoU`、`mAP@0.5`、`Precision / Recall`

- **公式与口径**：
  - `IoU = 交集面积 / 并集面积`：范围 `[0, 1]`，常用匹配门槛 `0.5`。
  - `Precision（精确率） = TP / (TP + FP)`：所有报警中真正命中的比例（误报越少越高）。
  - `Recall（召回率） = TP / (TP + FN)`：所有真实目标中被抓出的比例（漏检越少越高）。
  - `AP`：PR 曲线下面积；`mAP@0.5` 为所有类别在 `IoU=0.5` 下的平均 AP；`mAP@0.5:0.95` 对 `0.50, 0.55, ..., 0.95` 十个阈值取平均，更能惩罚“框画歪”。
- **置信度阈值业务权衡表**：

| 业务场景 | 优先级 | 置信度阈值策略 | 典型后果防范 |
| :--- | :--- | :--- | :--- |
| 危化品/安全帽/医学筛查 | 保 **Recall**（低漏检） | 调低 `conf`（如 `0.20–0.30`）+ 人工复核 | 避免漏放致命隐患 |
| 产线自动剔除/门禁放行 | 兼顾 **Precision**（低误报） | 调高 `conf`（如 `0.55–0.75`）+ 多帧投票 | 避免频繁误停机/误拦截 |
| 离线统计/热力图分析 | 均衡 **F1 最大点** | 依据验证集 PR 曲线拐点选定 | 避免系统性计数偏差 |

- **误诊清单**：`mAP@0.5` 高但 `mAP@0.5:0.95` 低，说明分类正确但边框偏移大（排查标注贴合度与回归损失权重）；若混淆矩阵显示某类大量被判为 `background`，优先补采该类低光照/小尺度/遮挡样本。

### 第 11 课 `【进阶精通】` 导出部署：`ONNX` 与边缘端加速（TensorRT / NCNN）

- **标准部署链路与硬件选型**：

```text
PyTorch (.pt / .safetensors)
    │  export (固定/动态 batch, imgsz=640, opset=17+)
    ▼
ONNX 中间表示 (.onnx) ──► Netron 核验输入输出 shape 与算子支持
    │
    ├──► NVIDIA GPU / Jetson  ──► TensorRT (.engine, FP16 / INT8 校准)
    ├──► Intel x86 CPU / iGPU ──► OpenVINO (FP16 / INT8)
    ├──► 国产 NPU (RK3588 等) ──► RKNN Toolkit2 (INT8)
    └──► 手机端 ARM / 嵌入式   ──► NCNN / CoreML / MNN / ExecuTorch
```

- **导出与 TensorRT 构建 CLI 示例（版本参数以官方最新文档为准）**：

```bash
# 1. 导出简化后的 ONNX（静态 batch 推理速度最稳）
yolo export model=best.pt format=onnx imgsz=640 simplify=True opset=17

# 2. 使用 TensorRT 官方工具 trtexec 编译 FP16 引擎
trtexec --onnx=best.onnx --saveEngine=best_fp16.engine --fp16 --workspace=2048
```

- **量化精度验收与常见坑**：
  - `FP16` 通常几乎无损，可直接上线；`INT8` 后训练量化（PTQ）必须使用 **300–1000 张来自真实业务分布（含夜景/反光）的校准集**，否则检测框与置信度会严重崩塌。
  - 导出后必做 **一致性对齐校验**：用同一张测试图对比 PyTorch 与 ONNX/TensorRT 输出，确认框坐标误差 `< 1–2 px`、置信度误差 `< 0.01`。
  - **显存估算**：边缘端 `640×640` YOLO 模型权重 `FP16` 约 `5–100 MB`，但 TensorRT 运行期 workspace 与多路视频解码缓冲通常需额外预留 `0.5–2 GB` 显存/内存。

### 第 12 课 `【进阶精通】` 3D 视觉与深度相机直觉（RGB-D / 双目 / LiDAR）

- **传感器选型对照表**：

| 传感器类型 | 测距原理 | 典型有效距离 | 强项 | 短板 |
| :--- | :--- | :--- | :--- | :--- |
| **结构光 / ToF RGB-D** | 红外散斑畸变或飞行时间 | `0.2–5 m` | 室内无纹理平面也可出稠密深度 | 室外强阳光、玻璃/镜面反光失效 |
| **双目视觉（Stereo）** | 左右像差三角测距 | `0.5–30 m` | 室外可用、成本可控 | 纯白墙无纹理处匹配困难、算力开销大 |
| **LiDAR 激光雷达** | 激光脉冲飞行时间 | `1–200 m` | 精度高、不受昼夜光照影响 | 成本高、雨雾灰尘散射噪点 |

- **像素坐标 + 深度反投影到相机 3D 坐标**：

```python
import numpy as np

def pixel_depth_to_3d(u: float, v: float, depth_m: float, K: np.ndarray) -> np.ndarray:
    fx, fy = K[0, 0], K[1, 1]
    cx, cy = K[0, 2], K[1, 2]
    X = (u - cx) * depth_m / fx
    Y = (v - cy) * depth_m / fy
    Z = depth_m
    return np.array([X, Y, Z], dtype=np.float64)

# 坑点：深度图常为 uint16 毫米值，必须先乘 depth_scale (通常 0.001) 转为米
```

- **手眼标定两种构型**：`Eye-in-Hand`（相机装在末端夹爪上，随臂运动，需标定 `T_cam2ee`）与 `Eye-to-Hand`（相机固定在支架看全局，需标定 `T_cam2base`）。抓取时不要取目标框正中心单个像素的深度（可能落空洞或穿透背景），应取目标 Mask 或中心小邻域有效深度的 **中位数**。

## 阶段三：具身智能去泡沫与仿真入门（第 13–20 课）

### 第 13 课 `【核心必学】` 什么是“具身智能（Embodied AI）”？

- **核心定义**：具身智能指拥有物理或仿真本体，通过“感知（视觉/力觉/本体状态）→ 规划（高层语义/任务分解）→ 执行（轨迹/关节控制）→ 物理环境反馈纠偏”闭环完成任务的智能系统。
- **控制频率分层架构**：

```text
[高层推理 / VLM 规划]     0.5–2 Hz   （理解指令：“把红杯子移到左边托盘”）
         │  子任务 / 语义目标
         ▼
[中层策略 / VLA / 规划器] 10–50 Hz   （MoveIt 2 / Diffusion Policy / VLA 动作块）
         │  目标末端位姿 / 关节角轨迹
         ▼
[底层伺服 / 力控 / 急停]  200–1000 Hz（PID/阻抗控制 + 力矩/速度/软硬限位 + 硬件 E-stop）
```

- **关键区分**：纯 LLM 仅处理离散符号；具身系统必须处理 **连续物理量（毫秒级时延、接触摩擦力、刚度形变、传感器漂移）**，任何高层幻觉都可能转化为物理碰撞。

### 第 14 课 `【核心必学】` `VLM` 与 `VLA`（视觉-语言-动作）直觉

- **`VLM` vs `VLA` 边界**：
  - `VLM`（Visual-Language Model）：输入图像+文本，输出文本（场景描述、故障诊断、任务步骤 JSON），本身不直接发关节指令。
  - `VLA`（Vision-Language-Action）：输入多视角图像 + 机器人本体状态（关节角/夹爪开合）+ 语言指令，端到端输出连续动作序列（Action Chunking，如未来 16 步增量末端位姿/关节角）。
- **理性评估边界**：行业演示视频通常经过筛选或遥操作加速；真实量产落地目前仍受制于 **长尾场景成功率（工业要求 99.5%–99.99%）、高频触觉/力控灵巧手硬件成熟度、以及真机高质量遥操作数据采集成本**。

### 第 15 课 `【进阶精通】` 为什么要先在仿真中训练？（Sim2Real）

- **主流物理仿真引擎选型对照**：

| 仿真器 | 核心定位 | 优势 | 局限 |
| :--- | :--- | :--- | :--- |
| **MuJoCo** | 接触力学、灵巧手、RL 研究 | 物理接触解算精准、轻量、开源生态强 | 光线追踪视觉逼真度一般 |
| **Gazebo** | ROS 2 移动底盘与工业臂联调 | 与 ROS 2 话题/Nav2/MoveIt 2 无缝衔接 | 大规模 GPU 并行效率不如 Isaac |
| **NVIDIA Isaac Sim / Isaac Lab** | GPU 大规模并行 RL + 逼真渲染 | 单卡可并行数千虚拟环境、RTX 光追合成数据 | 硬件门槛高（需强 RTX 显卡与较大显存，以官方文档为准） |

- **效率差距**：真机机械臂单台一天有效抓取试错上限通常仅几百至上千次，且存在碰撞损坏风险；GPU 并行仿真可将策略探索吞吐放大 3 个数量级，待策略收敛与碰撞边界验证通过后再迁移真机。

### 第 16 课 `【进阶精通】` `Sim2Real` 鸿沟：为什么仿真达标真机却失效？

- **四大典型差距来源**：
  1. **视觉域差**：渲染材质缺少真实金属高光、运动模糊、白平衡漂移与传感器噪声。
  2. **动力学域差**：齿轮回程间隙、电机扭矩饱和、连杆柔性、桌面摩擦系数与实际载荷偏差。
  3. **时序域差**：真实相机传输 + 推理 + 总线通信存在 `15–80 ms` 抖动延迟，而理想仿真默认零延迟。
  4. **标定域差**：相机内参误差、手眼外参漂移及夹爪指尖磨损。
- **域随机化（Domain Randomization）工程清单**：

```python
# 仿真训练 reset 阶段注入随机扰动（伪代码/配置思路）
dr_cfg = {
    "light_intensity_range": (0.4, 1.8),     # 光照强度变化
    "friction_range": (0.3, 1.2),            # 接触摩擦系数
    "object_mass_scale": (0.7, 1.4),         # 物体质量偏差
    "action_delay_steps": (1, 3),            # 模拟通信与推理延迟
    "camera_pose_noise_m": 0.005,            # 模拟外参标定微偏 (±5mm)
}
```

- **真机上电安全五步铁律**：低速（≤ 10% 额定速度）空载点动 → 软限位与力矩上限校验 → 独立硬件 E-stop 拍停实测 → 单步遥操作对齐坐标系 → 再逐步放开闭环策略并保留现场急停监护人。

### 第 17 课 `【核心必学】` 视觉 + ROS 2 对接全景

- **ROS 2 节点通信解耦拓扑**：

```text
[camera_driver] ── /camera/color/image_raw (sensor_msgs/Image) ──┐
── /camera/depth/image_raw (sensor_msgs/Image) ──┼──► [vision_node (
  TensorRT)]
── /camera/camera_info (CameraInfo) ──┘ │
/target_pose (PoseStamped, base_link)
▼
[hardware_estop] ══硬件回路直连驱动器══► [motor_driver] ◄── [MoveIt
  2 / Nav2 控制节点]
```

- **工程排查要点**：
  - 使用 `ros2 topic hz /camera/color/image_raw` 确认实际帧率，用 `ros2 topic echo --once /camera/camera_info` 确认内参与 `frame_id`。
  - **QoS 不匹配静默无数据**：相机驱动常以 `BEST_EFFORT` 发布图像，订阅端若默认 `RELIABLE` 会出现话题存在但收不到任何回调；两头必须对齐 QoS。
  - **坐标变换统一走 `tf2`**：明确区分 OpenCV 相机系（`x右, y下, z前`）与 ROS `base_link` 机器人系（通常 `x前, y左, z上`），禁止硬编码加减偏移量。

### 第 18 课 `【核心必学】` 工业传统视觉 vs AI 视觉怎么选？

| 对比维度 | 传统 OpenCV / 卤素光源规则 | 深度学习（YOLO / 分割 / 异常检测） |
| :--- | :--- | :--- |
| **打光与背景** | 可控封闭工位、高对比度 | 户外/半开放、多变光照与反光 |
| **目标形态** | 刚体、几何边界清晰（螺丝/PCB/尺寸） | 柔性变形、形态多变（果蔬/纺织/快递） |
| **数据成本** | 几乎零标注，调参即可 | 需百~数千张高质量标注及难例持续回流 |
| **算力与延迟** | CPU 单帧 `< 2 ms` | 需 GPU/NPU（TensorRT/RKNN 约 `5–25 ms`） |
| **工业最佳组合** | **传统粗定位/标定 + 深度学习分类/缺陷识别 + 传统几何复核精度** | 互补而非对立 |

### 第 19 课 `【求职考证】` 岗位分工（算法 / 部署优化 / 仿真 / 机器人集成）

| 岗位方向 | 核心技术栈 | 交付物/简历作品集硬指标 | 门槛与需求特征 |
| :--- | :--- | :--- | :--- |
| **视觉算法工程师** | PyTorch、检测/分割/3D 感知、数据闭环 | 特定场景 mAP 提升 + 错例消融表 | 岗位竞争最激烈，偏重论文与数据经验 |
| **部署优化工程师** | C++、ONNX、TensorRT/NCNN/RKNN、量化 | 同硬件 FPS 提升倍数、P95 延迟与精度对齐表 | 产业界稀缺，工程回报高 |
| **仿真与测试工程师** | Gazebo / Isaac Sim / MuJoCo、Python/ROS 2 | 自动化回归测试集、域随机化验证报告 | 具身智能与自动驾驶核心刚需 |
| **机器视觉/集成工程师** | 光学打光选型、相机标定、手眼标定、PLC/ROS 2 | 完整工位 CT 节拍、误报/漏检率与稳定性报告 | 重视现场交付与跨硬件排障 |

### 第 20 课 `【进阶精通】` 20 行 OpenCV 完成“色块识别 + 坐标输出”

使用手机拍摄桌上蓝色水杯/便签保存为 `desk.jpg`（CPU 即可运行，无 GPU 依赖）：

```python
import cv2
import numpy as np

img = cv2.imread("desk.jpg")
if img is None:
    raise FileNotFoundError("未找到 desk.jpg，请检查工作目录")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
# 蓝色区间示例，实际光照下可通过 S/V 下限过滤反光与暗影
mask = cv2.inRange(hsv, np.array([100, 120, 70]), np.array([130, 255, 255]))
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)  # 去除背景零星噪点

cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cnts = [c for c in cnts if cv2.contourArea(c) > 500]
if cnts:
    x, y, w, h = cv2.boundingRect(max(cnts, key=cv2.contourArea))
    cx, cy = x + w // 2, y + h // 2
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)
    cv2.circle(img, (cx, cy), 5, (0, 0, 255), -1)
    print(f"目标像素中心: ({cx}, {cy}), 框尺寸: {w}x{h}")
else:
    print("未检出目标：请打印 HSV 中位值并放宽 S/V 阈值")
cv2.imwrite("result.jpg", img)
```

- **排障扩展**：若找不到色块，不要盲猜阈值，在目标区域裁剪 `patch = hsv[y1:y2, x1:x2]` 打印各通道 `np.percentile(patch, [5, 50, 95], axis=(0, 1))`，直接按 5%~95% 分位定范围。

#### 毕业最小交付（1 个能拿出手的作品）

**做什么**：生成合成交通锥画面，用颜色阈值找出目标框并把像素坐标投影成小车前进指令，低置信度时立即停车。

**最低版本**：Python 3.12+、NumPy 2.x、Pillow 10+。

##### Lv1｜零基础最小版（10 分钟跑通）

**第 1 步｜建目录与文件**

```bash
python -c "from pathlib import Path; p=Path('r11_embodied/cone_detect.py'); p.parent.mkdir(parents=True, exist_ok=True); p.touch()"
```

**第 2 步｜复制完整代码**

```python
import numpy as np
from PIL import Image, ImageDraw

def iou(box_a, box_b):
    # 坐标统一按左上/右下闭开边界理解，计算交并比时避免负交集。
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b
    x1, y1 = max(ax1, bx1), max(ay1, by1)
    x2, y2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union

image = Image.new("RGB", (96, 64), (20, 30, 40))
draw = ImageDraw.Draw(image)
draw.ellipse((30, 16, 66, 52), fill=(230, 120, 30))
draw.rectangle((4, 4, 22, 18), fill=(30, 100, 230))

pixels = np.asarray(image)
# Pillow 天然是 RGB；颜色阈值必须按明确通道解释，不能靠猜测顺序。
red, green, blue = pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]
mask = (red > 180) & (green > 70) & (green < 180) & (blue < 80)
y_values, x_values = np.where(mask)

if len(x_values) == 0:
    # 找不到目标时直接报错，比向执行器发送空框或沿用上一帧更安全。
    raise ValueError("目标颜色掩码为空，禁止继续下发运动指令")

# 最大坐标加 1 转回 PIL 的闭开框约定，避免裁掉最后一行一列。
predicted = (int(x_values.min()), int(y_values.min()),
             int(x_values.max() + 1), int(y_values.max() + 1))
truth = (30, 16, 67, 53)
print({"box": predicted, "iou": round(iou(predicted, truth), 3),
       "confidence": round(float(mask.mean()), 3)})
```

**第 3 步｜运行并核对输出**

```bash
python r11_embodied/cone_detect.py
```

预期输出：

```text
{'box': (30, 16, 67, 53), 'iou': 1.0, 'confidence': 0.175}
```

**第 4 步｜故意改错看坑（真实报错）**：把 RGB 当 BGR 读取后红色掩码为空，`np.where` 无坐标会触发 `ValueError: 目标颜色掩码为空`；修法是在读取处统一 `.convert("RGB")` 并保留通道断言。

##### Lv2｜进阶升级 + 正规大厂目录结构

大厂标准分层目录树：

```text
embodied-vision/
├─ data/{train,val,test}
├─ vision/{detect,calibrate,filter}
├─ policies/{rules,planner}
├─ sim/{launch,replay}
└─ evals/{metrics,safety}
```

**关键增量代码（像素到地面坐标与停车门禁）**

```python
CAMERA_HEIGHT_M = 1.20
CX, CY, FOCAL = 96.0, 48.0, 160.0

def ground_point(pixel_x, pixel_y):
    """假设相机水平向下看地面，用针孔模型把像素投到地平面。"""
    normalized_x = (pixel_x - CX) / FOCAL
    normalized_y = (pixel_y - CY) / FOCAL
    # 地平线以上没有与地面交点，继续算会得到负距离或无穷远。
    if normalized_y <= 0:
        raise ValueError("像素位于地平线之上，无法投影到地面")
    forward = CAMERA_HEIGHT_M / normalized_y
    return {"forward_m": round(forward, 3),
            "right_m": round(normalized_x * forward, 3)}

cases = [
    {"pixel": (96, 64), "confidence": 0.96, "reprojection_px": 1.1},
    {"pixel": (96, 68), "confidence": 0.42, "reprojection_px": 1.4},
    {"pixel": (120, 64), "confidence": 0.92, "reprojection_px": 2.8},
]
decisions = []
for case in cases:
    # 置信度和重投影误差是并联门禁，任一项越界都只能停车。
    safe = case["confidence"] >= 0.80 and case["reprojection_px"] <= 2.0
    decisions.append({
        "point": ground_point(*case["pixel"]),
        "action": "slow_forward" if safe else "stop",
        "reason": "ok" if safe else "confidence_or_projection_gate",
    })
print(decisions)
```

预期输出：

```text
[{'point': {'forward_m': 12.0, 'right_m': 0.0}, 'action': 'slow_forward', 'reason': 'ok'}, {'point': {'forward_m': 9.6, 'right_m': 0.0}, 'action': 'stop', 'reason': 'confidence_or_projection_gate'}, {'point': {'forward_m': 12.0, 'right_m': 1.8}, 'action': 'stop', 'reason': 'confidence_or_projection_gate'}]
```

##### Lv3｜准上线加固清单

- 配置与密钥：相机内参、标定版本、置信度阈值与限速值版本化；凭据不进入固件仓库。
- 可观测：记录帧号、目标框、置信度、投影误差、动作和停车原因；原始视频按授权保存并脱敏。
- 稳定性：相机丢帧、空掩码、投影误差 >2 px 或超时都进入 `stop` 状态，禁止沿用上一帧盲走。
- 安全：速度上限独立于模型输出；急停回路不可由软件绕过，测试只用低压仿真小车或离线录像。
- 交付与回滚：CI 跑合成集 Precision/Recall、标定误差和故障门禁；模型/阈值异常可回滚上一配置。
- 可测验收：Precision ≥0.98、Recall ≥0.95、投影误差 ≤2 px；简历可写“示例目标：完成 200 帧视觉检测与标定投影，mAP 0.85，故障停车命中率 100%。”

## 附录

### 附录：速查表与自查清单（合并）

#### 附录 A 视觉与具身智能核心缩写速查

| 缩写 | 全称 / 准确释义 |
| :--- | :--- |
| `BGR / RGB / HSV` | 蓝绿红（OpenCV 默认）/ 红绿蓝 / 色调-饱和度-明度色彩空间 |
| `IoU / NMS` | 交并比（框重合度）/ 非极大值抑制（去除同目标重复框） |
| `mAP@0.5` | IoU 阈值 0.5 下各类别平均精度均值 |
| `ONNX / TensorRT` | 跨框架模型中间格式 / NVIDIA GPU 推理加速引擎 |
| `IPM` | 逆透视变换（鸟瞰图映射） |
| `VLM / VLA` | 视觉-语言模型 / 视觉-语言-动作端到端控制模型 |
| `Sim2Real` | 仿真训练到真机物理环境迁移 |
| `E-stop` | 独立于软件之外的硬件急停安全回路 |

#### 附录 B 常见 Bug / 事故对比与排障速查表

| 常见坑点 / 典型症状 | 错误做法 / 根因 | 正确写法 / 修复方案 |
| :--- | :--- | :--- |
| 检测掉点严重、画面人物发蓝 | OpenCV `BGR` 图直接喂给 PyTorch/PIL | 读取后立即执行 `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` |
| 验证集 `mAP` 99%，现场上线瞎眼 | 相邻视频帧随机打乱进训练与验证集 | 按视频片段/日期/机位做 Group Split |
| YOLO 训练 loss 不降或全漏检 | 归一化坐标错位、类别 ID 与 `data.yaml` 错位 | 开训前反画 20 张标签框叠原图人工逐张核验 |
| 视频推理画面越来越滞后 | 单线程读 RTSP 流引发内部缓冲区积压 | 双线程最新帧单槽覆盖 + `CAP_PROP_BUFFERSIZE=1` |
| ONNX/TRT 推理速度不如预期 | 直接跑 `.pt` 或使用动态大 batch + CPU 后处理 | 静态导出 ONNX → FP16/INT8（配校准集）编译引擎 |
| 商用部署存在合规隐患 | 未检查部分 YOLO 版本的 `AGPL-3.0` 协议 | 核查 `LICENSE` 或改用 Apache-2.0/MIT 替代架构 |
| 加载权重存在安全风险 | 直接加载来源不明的 `.pt`/`.pkl`（Pickle 执行风险） | 优先 `.safetensors` 或官方源校验 SHA256 |
| 真机动作失控/撞击 | 跳过力矩/速度限位与独立硬件急停直接上 AI 策略 | 硬件 E-stop + 软硬限位 + watchdog + 低速空载起测 |

### 附录 C：可运行阶梯实验与验收指南（含失败路径）

#### C1 诚实证据边界声明

- 本附录的 **IoU/NMS、3×3 卷积、针孔投影** 数值实验仅使用 Python 标准库，可在本机 Python 3 直接运行验证。
- 若本机未安装 OpenCV / PyTorch / ROS 2 且无 GPU / 相机 / 机械臂硬件，本附录用于手算核对核心公式与坐标系约定，**不等同于 YOLO 真实精度评测或真机闭环测试**。API 细节以 OpenCV / ROS 2 / Ultralytics 官方最新文档为准。
- 具身智能硬件安全红线见实验 4：**仿真通过不等于真机安全**。

#### C2 阶梯实验（4 个递进：IoU/NMS → 卷积核 → 针孔投影 → 具身安全）

**实验 1：IoU（交并比）与 NMS（非极大值抑制）——阈值过低的失败路径**

```python
# cv_lab.py — 仅依赖 Python 标准库
def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union else 0.0

print("IoU:", round(iou([0, 0, 10, 10], [5, 5, 15, 15]), 4))  # 交25/并175 = 0.1429

boxes = [([0, 0, 10, 10], 0.95, "A目标"), ([6, 0, 16, 10], 0.90, "B紧邻目标"), ([20, 20, 30, 30], 0.80, "C远目标")]

def nms(boxes, thr):
    out = []
    for b, s, name in sorted(boxes, key=lambda t: -t[1]):
        if all(iou(b, k[0]) <= thr for k in out):
            out.append((b, s, name))
    return out

print("NMS thr=0.5 ->", [x[2] for x in nms(boxes, 0.5)])
print("NMS thr=0.1 ->", [x[2] for x in nms(boxes, 0.1)])
```

- **预期输出**：`IoU: 0.1429`；`NMS thr=0.5 -> ['A目标', 'B紧邻目标', 'C远目标']`；`NMS thr=0.1 -> ['A目标', 'C远目标']`。
- **失败路径**：阈值 `0.1` 过低，导致与 A 重合度仅 `0.25` 的紧邻真目标 B 被误删（漏检）；阈值 `0.9` 过高则会残留大量重复框。注意：不同类别不能跨类互相 NMS（须按类别执行 class-aware NMS），且框坐标必须统一尺度。

**实验 2：3×3 卷积核手算验证（边缘检测 vs 模糊）**

```python
img = [[10, 10, 0, 0], [10, 10, 0, 0], [10, 10, 0, 0], [10, 10, 0, 0]]  # 左亮右暗竖边
K_edge = [[1, 0, -1], [1, 0, -1], [1, 0, -1]]                          # 竖直边缘核

def conv2d(img, K):
    out = []
    kh, kw = len(K), len(K[0])
    for i in range(len(img) - kh + 1):
        row = []
        for j in range(len(img[0]) - kw + 1):
            row.append(sum(img[i + di][j + dj] * K[di][dj] for di in range(kh) for dj in range(kw)))
        out.append(row)
    return out

print("边缘卷积输出:", conv2d(img, K_edge))
K_blur = [[1 / 9] * 3 for _ in range(3)]
print("模糊核输出:", [[round(v, 1) for v in row] for row in conv2d(img, K_blur)])
```

- **预期输出**：`[[30, 30], [30, 30]]`；模糊 `[[6.7, 3.3], [6.7, 3.3]]`。
- **失败路径**：无 padding 时输出尺寸为 `(H - k + 1, W - k + 1)`；均值模糊核若忘记除以 `k*k` 会导致像素饱和溢出；深度学习框架里的 `Conv2d` 严格意义上是互相关（不翻转核），与信号处理数学卷积定义不同。

**实验 3：针孔相机投影与坐标系对齐核对**

```python
fx = fy = 1000.0
cx, cy = 320.0, 240.0

def proj(X, Y, Z):
    return (round(fx * X / Z + cx, 1), round(fy * Y / Z + cy, 1))

print("3D点(1,0.5,2)m -> u,v =", proj(1, 0.5, 2))
print("错误示例(X/Y用mm, Z误写200):", proj(1000, 500, 200))
print("Z=2m 时 1像素误差对应横向误差 = %.4f m" % (2 / 1000))
```

- **预期输出**：`(820.0, 490.0)`；错误示例 `(5320.0, 2740.0)`；`0.0020 m`。
- **坐标系链条**：图像 `(u, v)`（左上原点，u 向右，v 向下，像素）→ 相机系（OpenCV：x 右、y 下、z 向前，米）→ 机器人基座（右手系，通常 x 前、y 左、z 上，米）。常见事故为 `mm` 与 `m` 混算（差 1000 倍）、忘记除 `Z` 或未做手眼矩阵变换直接将图像坐标发送给机械臂。

**实验 4：具身智能安全红线（Sim2Real 硬约束清单）**

- 实机控制必须包含独立于 AI 推理软件之外的 **物理急停 E-stop 硬件回路**、力矩限位、速度限位、关节软硬限位、光幕/安全围栏及通信超时 `watchdog`（超时自动停机锁刹）。
- 禁止仅靠 RL 奖励函数中的惩罚项替代物理安全约束。
- 每次拆装相机或夹爪后，必须重新执行手眼标定并在低速下验证 3 个已知标定点位置误差（误差超阈值立即阻断任务）。

#### C3 常见故障排查表

| 症状 | 根因 | 排查方法 | 正确修复 |
| :--- | :--- | :--- | :--- |
| 相邻两物体只检出 1 个 | NMS 阈值过低或跨类抑制 | 打印候选框置信度与两两 IoU | 阈值从 `0.5` 起调；按类别执行 NMS |
| 卷积输出尺寸不对/全黑 | 忘 `H - k + 1` 或核和未归一 | 3×3 单格手算 | 核对 padding/stride；检查 `uint8` 截断 |
| 3D 投影坐标偏离数米 | `mm/m` 混用、除 `Z` 缺失 | 带入 `(1, 0.5, 2)` 核对 `(820, 490)` | 全链路统一单位为米并检查 `frame_id` |
| 仿真正常而真机抖动失控 | Sim2Real 动力学与延迟域差 | 对比真机与仿真通信耗时/摩擦 | 加域随机化 + 降增益 + 限幅与急停 |
| 机械臂存在撞机/伤人风险 | 缺软硬限位、无独立急停 | 检查急停回路是否串联驱动器使能 | 硬件 E-stop 独立断电 + watchdog |
| 离线指标 95%+ 上线大幅下降 | 视频相邻帧泄漏或难例缺失 | 核查分组切分脚本与现场误检图 | 按视频/日期重划数据集并补采难例 |

#### C4 验收检查题（4 题）

<details>
<summary>1. IoU=0.1429 怎么算？NMS thr=0.1 为什么会误删 B？</summary>
交集 `[5..10]×[5..10]=25`，并集 `100+100-25=175`，`25/175=0.1429`。A 与 B 交集 `4×10=40`，并集 `160`，IoU=`0.25 > 0.1`，故 B 被错误抑制导致漏检；常规起点应为 `0.5`。
</details>

<details>
<summary>2. 3×3 边缘核输出 `[[30,30],[30,30]]` 说明什么？</summary>
输入为左 10 右 0 的竖直阶跃边，`[1,0,-1]` 逐行差分并累加 3 行得 `30`，准确响应边缘位置。均值核 `1/9` 则输出平滑后的 `6.7/3.3`。
</details>

<details>
<summary>3. 针孔投影 `(820,490)` 如何得出？常见坐标事故有哪些？</summary>
`u = 1000×1/2 + 320 = 820`，`v = 1000×0.5/2 + 240 = 490`。常见事故：`mm` 与 `m` 混算、忘除深度 `Z`、直接把 `u,v` 当机械臂基座坐标、未区分左上原点与右手向上坐标系。
</details>

<details>
<summary>4. 具身智能 Sim2Real 的硬安全红线有哪些？</summary>
独立硬件物理急停 E-stop、力矩/速度/关节软硬限位、光幕围栏、通信 `watchdog`、低增益低速首测。AI 策略奖励函数不能替代硬件安全回路。
</details>

#### R3 定向补强 · cv-embodied-ai-course

##### 反适用边界：什么时候不要用
只在固定桌面演示成功的视觉抓取，不能直接用于开放家庭或生产线；光照、遮挡、滑移、物体变形和标定误差会让识别置信度失去意义。高仿真分数不是现实保证，仿真资产与物理引擎有偏差，应改用受控小场景真机安全验证并保留人监督/急停。不要在没有力限制、防夹和旁观者隔离时测试机械臂；相机输出也不可直接作为执行器命令，要经过坐标变换、可达性、碰撞和速度约束。只看静态图像不建地图/状态估计却让机器人长时间自主，会把累积误差放大。

##### 官方工具清单
- **ROS 2 官方文档与 RViz/rqt**：观察 TF 坐标树、话题时间戳、QoS 与执行状态；隔离 bag 回放先于真机。
- **OpenCV 官方文档**：标定、去畸变与基本几何；版本与 contrib 模块许可需核对，测试用自有图像。
- **PyTorch/所选检测框架官方文档**：核对预训练数据许可、数据增强与推理设备，不用未经授权的陌生人脸数据微调。
- **Gazebo/Isaac/等仿真平台官方文档（按实际环境）**：配置传感器与物理限制，记录 sim-to-real 差距；平台支持以官方最新说明为准。
- **机器人厂商安全手册与日志**：限速、急停、工作空间与维护责任高于算法指标。

先做固定相机坐标和静态目标，再移动相机/目标，逐层保存预测、真实测量与失败；任何自动动作都先在急停可达、低速限力状态，无安全台架只做离线回放与仿真。

## 实战要点与随身工具箱

### 一、核心实战 3 条关键要点

1. 目标检测调优顺序固定为 **数据质检 → 阈值/NMS 校准 → 难例回流 → 最后才改模型结构**；重点补采真实机位的低光照、反光、运动模糊与遮挡负样本。
2. 全链路守住两个变换：**OpenCV `BGR` 转 `RGB`** 与 **归一化坐标转像素坐标反画验真**。
3. 边缘端上线禁止直接裸跑 `.pt`：优先导出 **`ONNX`** 后经 **`TensorRT / OpenVINO / RKNN / NCNN`** 编译 FP16/INT8 引擎并做对齐验收。

### 二、常见事故复盘与排查顺序

> 典型事故：YOLO 类别 ID 错位训练数小时全漏检；Sim2Real 未加域随机化与延迟建模导致真机抖动撞击。排查顺序：① 反画 20 张训练标注图肉眼确认框与 ID；② 检查视频流线程积压与 `BGR/RGB`；③ 真机上电前测急停、限位并从 10% 速度起步。

### 三、随身工具箱与组合用法

- **标注与数据质检**：CVAT / Label Studio
- **模型结构与算子检查**：Netron（查看 `.onnx` / `.engine` 输入输出张量形状与动态轴）
- **开发调试与监控**：PyCharm / VS Code + Jupyter + `nvtop` + TensorBoard / Weights & Biases
- **训练与部署基线**：PyTorch / ONNX Runtime / TensorRT（商用注意核查许可证）

> **组合口诀**：先反画标注验数据 → 盯 `mAP@0.5:0.95` 与混淆矩阵补难例 → 导出引擎必做精度对齐 → 仿真到真机必加域随机化与硬件急停。


### 精通级毕业验收项目与交付标准（计算机视觉（OpenCV/YOLO）与具身智能仿真入门）

- **综合实战任务**：完成一次从数据切分、基线模型、训练/对齐/量化到离线评测与显存吞吐记录的实验闭环。要求用大白话准确解释本课核心概念并能独立演示。
- **安全与边界红线**：优先 `.safetensors` 权重，拒跑来源不明 `.pkl/.ckpt`。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 给出可复现随机种子、基线对比与误差分析（不只是刷单一高分） | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 数据泄漏导致指标虚高，或忽略上线推理显存/P99 延迟约束 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
