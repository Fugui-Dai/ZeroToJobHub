# ZeroToJobHub 全站 175 门课程配图体检与豆包生图计划（2026-12-27）

> **配套机器可读全量表**：[`docs/all-courses-doubao-images-manifest-2026-12-27.csv`](all-courses-doubao-images-manifest-2026-12-27.csv)（175 行 × 10 列，覆盖全部课程）  
> **推荐图片落盘目录**：`E:\ZeroToJobHub\assets\illustrations\<slug>\<nn>-<topic>.webp`（建议先生成 PNG，验收后批量转 WebP 压至 80–180 KB/张，保持 100% 离线轻体积）

---

## 一、先优化你的提示词（可复用标准版）

你的原话：「所有的课程你都阅读下，然后有些课程需要图片摆放的，如果没有图片，可能形容的不方便，不容易理解，可以让豆包生成图片。写个计划文档，然后交给豆包生成图片。我不太会描述，请你优化提示词，然后按照提示词去执行。」

### 优化后的执行提示词

```text
请通读 E:\ZeroToJobHub 的全部 175 门课程，结合当前真实的本地图片 / <img> / book.md 图片 / 大型 <svg> 分布，产出一份可交给「豆包」批量生图的配图规划文档与配套 CSV：

1. 实事求是判定“哪些该用豆包画、哪些绝不该用豆包画”：
   - 优先挑选文字极难形容的实物结构、剖面、人体动作姿态、摄影构图/光影/调色对比、3D/渲染材质、空间布局与概念隐喻（P0/P1）；
   - 严格标出 AI 生图极易翻车的红线场景（强电接线原理图/引脚号、G 代码、代码/终端截图、精确公式、字牌/麻将汉字牌面），一律改用 HTML/CSS、代码高亮或内联 SVG，绝不让 AI 瞎画误导学习者。
2. 检查工程接入缺口：确认构建器 scripts/hobby_book_builder.py 是否已支持 Markdown ![alt](src) 图片与夜间模式护眼渲染，写清落地改造要点。
3. 制定统一的豆包视觉风格、少字防乱码原则、命名路径规范（assets/illustrations/<slug>/...）与 100% 离线压缩预算。
4. 列出全部 175 门课程分级清单（P0/P1/P2/P3），无一遗漏；为最高优先 P0 课程直接写出可直接复制给豆包的精编中文生图提示词库（含目标路径、比例、无乱码提示、对应 HTML 图注与验收清单）。
5. 本轮只输出计划文档与 CSV，不擅自改动课程 HTML、不生成假占位图、不自动提交 Git。
```

---

## 二、全站 175 门配图现状实测（零图片真空！）

扫描 `E:\ZeroToJobHub\courses\` 全部 **175 门**课程目录、主 HTML 与 `book.md` 后，真实盘点如下：

| 指标 | 现状 |
|---|---:|
| 课程目录内本地图片文件（`.png/.jpg/.webp/.svg`） | **0 / 175** |
| 主 HTML 内含 `<img>` 标签的课程 | **0 / 175** |
| `book.md` 内含 `![...]` 图片语法的课程 | **0 / 175** |
| 含大型内联 `<svg>`（≥350 字符）的课程 | **19 / 175**（仅 8 门 ≥2 张，如 `cpp-zero-to-job` 10 张、`cocos-creator-38` 10 张） |
| **零图片 且 零大图 `<svg>` 的课程** | **156 / 175（89.1%）** |

> **关键工程缺口发现**：`scripts/hobby_book_builder.py` 的 `inline_format()`（约 L146）目前执行 `html.escape(text, quote=False)`，**尚未实现 Markdown `![alt](src)` 图片语法解析**！把豆包图片放进 `book.md` 重建前，必须先给 `hobby_book_builder.py` 增加约 15 行 `![alt](src)` → `<figure><img src="..." alt="..." loading="lazy"><figcaption>...</figcaption></figure>` 渲染支持与暗色模式柔光样式。

---

## 三、全站 175 门豆包配图分级总览（严格相加 = 175）

| 分级 | 门数 | 建议豆包图 | 定位与策略 |
|---|---:|---:|---|
| **`P0_豆包必配图`** | **38** | **150** | 实物/剖面/动作/体态/摄影/调色/3D 材质——**纯文字最难讲清，豆包收益最高** |
| **`P1_建议概念插画`** | **51** | **107** | 棋牌桌面（不含易画错的字牌面）、UI-UX、电商、硬件接口、芯片、量子、概念比喻等 |
| **`P2_少量概念图+SVG为主`** | **49** | **49** | 每门最多 1 张总览概念插画；主干架构/时序/流程主力用内联 SVG / Mermaid |
| **`P3_纯代码或SVG优先(无需豆包)`** | **37** | **0** | 纯语言、SQL、编译器、构建、API 协议、密码学等——**代码高亮 + 内联 SVG 远优于 AI 图** |
| **合计** | **175** | **306** | 先落地 Batch D1–D3（60 张核心样板），即可覆盖最直观的痛点课程 |

---

## 四、豆包生图统一规范与「防幻觉/防翻车」铁律

### 4.1 统一视觉基调（保证全站像同一套精装教材）
- **风格**：现代工业/医学/设计教材级插画（扁平矢量或干净 3D 等轴测剖面），**拒绝**赛博霓虹、过度油腻的科幻光污染、廉价卡通感。
- **底色**：统一优先 **`#F7F5F0` 温暖米白纯色背景**（少数光影/调色/暗部噪点对比图例外），方便与日系纸感阅读器无缝融合。
- **统一尺寸**：教学对比/全景统一 **`16:9`**（推荐 `1280×720`）；若后期转 **WebP（质量 82–86）**，单张约 `80–160 KB`，150 张总增量约 **`18–24 MB`**，保持离线轻快。

### 4.2 三条防翻车铁律（极其重要）
1. **图内尽量“零文字”**：AI 生图写中文极易出现鬼画符、错别字或数字乱码。**所有提示词已统一要求“无文字无数字无水印”**；精确中文说明全部放进 HTML `<figcaption>`，必要时再用后期标注工具统一加干净矢量字。
2. **绝不让豆包画“错一个字就出事”的图**：
   - 强电/电子**电路原理图、端子编号、继电器触点号** → 必须用标准 CAD/SVG 绘制，豆包只画 LOTO、劳保、钳形表握持与配电箱外观分区；
   - **字牌（跑胡子）/ 麻将万筒条 / 扑克具体牌面** → 汉字和点数极易错，豆包只画桌面座位方向与出牌箭头，具体牌例用本地 HTML/CSS 卡片渲染；
   - **代码、终端输出、G 代码、数学公式、真实软件菜单、金融历史曲线** → 绝对不用豆包。
3. **人体解剖与安全核验**：涉及手指（吉他/钢琴/CPR/海姆立克）、工具握持（禁止戴手套操作旋转机床）、安全护具（护目镜/安全帽）的出图，**必须人工逐张肉眼核验无多指/反关节/违规操作后再入库！**

### 4.3 通用负面约束（豆包若支持“不希望出现”栏，可直接粘贴）
```text
文字，中文字，英文字母，数字，乱码，水印，Logo，签名，多余手指，畸形手，反关节，血腥伤口，模糊低清，杂乱背景，过饱和霓虹色，卡通幼稚风，强电火花触电错误示范，旋转机床戴手套
```

---

## 五、全站 175 门课程配图清单（一门不漏）

### 5.1 `P0_豆包必配图`（38 门 · 共 150 张）

| # | Slug | 课程标题 | 域 | 课数 | 现图/大SVG | 建议豆包图 | 配图核心场景 | 防幻觉/替代策略 |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | `ai-video-consistency-course` | AI 视频角色一致性、换装与动作复刻实战 | `ai` | 22 | 0/0 | **4** | 多角度角色三视图参考图/换装前后光影一致性对比/姿态骨架驱动对照/首尾帧过渡示意 | 文字标签优先放HTML caption，图内少字防乱码 |
| 2 | `diffusion-image-ai-course` | 扩散模型与 AI 图像生成工程：Diffusion / Flux / ControlNet | `ai` | 20 | 0/0 | **3** | 前向加噪与反向去噪渐进序列/ControlNet线稿-深度-姿态控制对照/CFG过低合适过高效果对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 3 | `comfyui-workflow-mastery` | ComfyUI 零基础到商业节点工作流与 API 自动化实战 | `ai` | 24 | 0/0 | **2** | 节点式图像工作流概念比喻(水管工流水线)/图生图重绘幅度Denoise效果渐进对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 4 | `photo-video-editing-course` | 摄影构图、曝光参数、调色与视频剪辑教程 | `biz` | 22 | 0/0 | **6** | 构图六法(三分/引导线/框式/对称)/光圈景深虚化对比/快门动态拖影vs凝固/ISO噪点对比/黄金时刻vs正午光影/三点布光俯视 | 文字标签优先放HTML caption，图内少字防乱码 |
| 5 | `adobe-photoshop-course` | Adobe Photoshop（PS）零基础到商业修图与海报精通 | `biz` | 26 | 0/0 | **5** | 图层蒙版黑透白不透效果/分辨率像素模糊vs高清对比/RGB发光混色vsCMYK印刷减色/钢笔抠图曲线示意/电商主图视觉层次构图 | 文字标签优先放HTML caption，图内少字防乱码 |
| 6 | `davinci-lightroom-color-course` | DaVinci Resolve 达芬奇与 Lightroom Classic 专业调色实战 | `biz` | 24 | 0/0 | **5** | 色轮互补色与电影级青橙调色对比/高光阴影S曲线效果对比/过曝欠曝直方图与画面对照/肤色矢量位置示意/色温冷暖氛围对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 7 | `adobe-illustrator-course` | Adobe Illustrator（AI）零基础到矢量插画、Logo 与印刷排版精通 | `biz` | 24 | 0/1 | **4** | 矢量无损放大vs位图马赛克对比/贝塞尔曲线锚点手柄示意/布尔运算(联集减去交集)结果图/Logo辅助线网格规范 | 文字标签优先放HTML caption，图内少字防乱码 |
| 8 | `ai-video-generation-course` | AI 生成视频零基础到商业工作流与合规教程 | `biz` | 22 | 0/0 | **4** | 镜头运镜运动轨迹示意(推拉摇移环绕)/景别与构图一致性对比/提示词景深光影风格对照/生成伪影常见翻车图 | 文字标签优先放HTML caption，图内少字防乱码 |
| 9 | `livestreaming-zero-to-pro` | 直播实操、OBS 推流与合规运营教程 | `biz` | 22 | 0/0 | **4** | 带货直播间三点布光与机位俯视图/不同景别出镜构图/人货场背景色温与杂乱对比/领夹麦与补光灯摆放 | 文字标签优先放HTML caption，图内少字防乱码 |
| 10 | `adobe-after-effects-course` | Adobe After Effects（AE）零基础到动效包装、跟踪抠像与表达式精通 | `biz` | 24 | 0/0 | **3** | 缓入缓出运动曲线球体间距对比/父子层级绑定运动示意/绿幕抠像前后对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 11 | `adobe-premiere-pro-course` | Adobe Premiere Pro（PR）零基础到专业视频剪辑、调色与母版导出 | `biz` | 26 | 0/0 | **3** | 镜头景别五级(大远/全/中/近/特写)/180度轴线越轴防穿帮示意/J-cut与L-cut声音画面错位概念 | 文字标签优先放HTML caption，图内少字防乱码 |
| 12 | `jianying-capcut-course` | 剪映（手机端 + PC 专业版 / CapCut）零基础到爆款短视频剪辑精通 | `biz` | 24 | 0/0 | **3** | 竖屏9:16安全区遮挡示意图/短视频前3秒吸睛构图对比/花字字幕配色与视觉层级对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 13 | `spatial-3d-blender-xr` | 空间计算、Blender 3D 建模与数字孪生 / OpenXR 入门 | `client` | 20 | 0/0 | **5** | 良好四边面拓扑vs三角面崩坏/UV展开橘子皮类比/PBR材质球对比(Albedo/Roughness/Metallic/Normal)/三点光照球体/VR-AR-MR透视对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 14 | `graphics-shader-webgl-course` | 实时图形渲染与 Shader 编程入门：WebGL / GLSL / Vulkan | `client` | 20 | 0/0 | **4** | 漫反射Lambert-高光BlinnPhong-菲涅尔球体对比/法线贴图凹凸欺骗视觉/顶点到片元渲染管线立体示意/Mipmap锯齿对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 15 | `opengl-es-graphics-course` | OpenGL 与 OpenGL ES 跨平台图形开发实战 | `client` | 22 | 0/0 | **3** | 3D坐标空间变换(模型-观察-投影-NDC)/视锥体裁剪示意/纹理环绕与过滤(Repeat/Clamp/Linear)效果对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 16 | `mold-injection-stamping-course` | 模具设计与制造实战：注塑模 / 冲压模 / 压铸模 / 模具钢与试模排障 | `hw` | 24 | 0/0 | **6** | 注塑模剖面结构/滑块斜顶/飞边缩水熔接痕缺陷对比/冲压与压铸工艺示意 | 强电电路/参数表/尺寸公差数值仍用SVG或HTML表格 |
| 17 | `cnc-machining-cad-cam-course` | CNC 数控加工、CAD/CAM 与现代智造工艺：铣/车/线切割/EDM/3D 打印与五轴 | `hw` | 24 | 0/0 | **5** | 三轴vs五轴加工示意/车铣线切割EDM分工/典型刀具与内圆角DFM对比/3D打印FDM-SLA-SLS实物纹理/劳保防护(禁手套护目镜) | 强电电路/参数表/尺寸公差数值仍用SVG或HTML表格 |
| 18 | `hardware-fasteners-metal-course` | 五金、机械制图与表面处理实战：标准件 / 公差 / 钣金机加工与电镀 | `hw` | 24 | 0/0 | **5** | 螺丝头型与防松实物/金属材料质感/钣金折弯展开示意/表面处理效果对比(阳极氧化vs电镀vs喷粉) | 强电电路/参数表/尺寸公差数值仍用SVG或HTML表格 |
| 19 | `autocad-solidworks-course` | AutoCAD 2D 与 SolidWorks 3D 机械绘图零基础到出图实战 | `hw` | 24 | 0/0 | **4** | 第一角vs第三角投影立体展开/草图约束与拉伸旋转扫描放样/装配体爆炸图/工程图剖视图概念 | 文字标签优先放HTML caption，图内少字防乱码 |
| 20 | `electrician-strong-current-course` | 实用强电电工与工业电气控制：220V/380V 安全 / 配电 / 电机控制与持证备考 | `hw` | 26 | 0/0 | **4** | 仅画安全场景与实物外观：LOTO挂牌上锁操作/劳保绝缘工具识别/配电箱外观分区/万用表与钳形表握持姿态(电路接线图禁AI画!) | 强电电路/参数表/尺寸公差数值仍用SVG或HTML表格 |
| 21 | `electronics-circuits-foundation` | 低压电子电路基础：芯片/单片机/物联网/无人机必修 | `hw` | 24 | 0/0 | **4** | 电子元器件实物识别全家福(电阻电容二极管三极管MOS电感)/面包板插接俯视/万用表测电压电流档位/焊点好坏微距对比 | 强电电路/参数表/尺寸公差数值仍用SVG或HTML表格 |
| 22 | `automotive-electronics-adas` | 智能驾驶与汽车电子基础：CAN/LIN、AAOS 与功能安全认知 | `hw` | 22 | 0/0 | **3** | 智驾传感器布局俯视(毫米波/激光/摄像头/超声波盲区)/车灯与座舱中控拓扑外观/线束与域控制器概念 | 文字标签优先放HTML caption，图内少字防乱码 |
| 23 | `drone-uav-course` | 无人机原理、合规飞行、航拍与开源飞控教程 | `hw` | 22 | 0/0 | **3** | 四轴飞行器受力与旋翼转向俯视(禁文字错乱)/室内调试拆桨安全示意/航拍构图运镜视角 | 文字标签优先放HTML caption，图内少字防乱码 |
| 24 | `industrial-plc-newenergy` | 工业自动化 PLC 与新能源（光伏/储能/BMS/充电桩）全景 | `hw` | 22 | 0/0 | **3** | 光伏-储能-PCS-充电桩能量流实物全景/电控柜PLC与继电器外观识别/电池模组结构剖面 | 文字标签优先放HTML caption，图内少字防乱码 |
| 25 | `robotics-ros2-course` | 机器人与 ROS 2 具身智能零基础到实战教程 | `hw` | 22 | 0/0 | **3** | 机器人自由度与关节坐标系概念/激光雷达与相机传感器视野/SLAM建图环境示意 | 文字标签优先放HTML caption，图内少字防乱码 |
| 26 | `first-aid-cpr-sleep-health` | 急救常识科普（CPR/海姆立克）与科学睡眠健康 | `life` | 20 | 0/0 | **5** | CPR按压位置与身体垂直姿势/AED贴片位置示意(标注非诊疗科普)/海姆立克急救站位与手势/复苏体位/睡眠环境光线节律 | 文字标签优先放HTML caption，图内少字防乱码 |
| 27 | `fitness-zero-to-coach` | 健身与力量训练零基础到职业私教完整教程 | `life` | 44 | 0/1 | **5** | 深蹲髋膝踝发力与膝内扣纠错/硬拉脊柱中立位对比/卧推沉肩收肩胛与握距/划船肩胛后缩/渐进超负荷阶梯图 | 文字标签优先放HTML caption，图内少字防乱码 |
| 28 | `posture-presence-course` | 体态优化与社交仪态零基础教程 | `life` | 22 | 0/0 | **5** | 圆肩驼背头前倾vs中立位侧面对比/骨盆前倾后倾侧面示意/正确坐姿与电脑高度/站姿重心分布/走姿摆臂与仪态 | 文字标签优先放HTML caption，图内少字防乱码 |
| 29 | `wardrobe-style-course` | 个人穿搭与胶囊衣橱零基础教程 | `life` | 22 | 0/1 | **5** | 冷暖肤色调色盘对比/三明治配色与主辅点缀比例/高腰线黄金比例前后对比/五大身材轮廓穿搭平衡/胶囊衣橱基础款陈列 | 文字标签优先放HTML caption，图内少字防乱码 |
| 30 | `abs-core-fatloss-course` | 核心肌群训练、腹肌与科学减脂教程 | `life` | 22 | 0/0 | **4** | 腹直肌-腹斜肌-腹横肌分层解剖插画/平板支撑塌腰撅臀vs正确对比/死虫式与卷腹动作要点/体脂率视觉体型参考 | 文字标签优先放HTML caption，图内少字防乱码 |
| 31 | `guitar-zero-to-pro` | 吉他弹唱、指弹与教学完整教程 | `life` | 42 | 0/2 | **4** | 木吉他各部位名称实物剖解/右手拨弦与左手按弦正确手型微距/大拇指后置vs扣颈对比/持琴角度身体姿势 | 文字标签优先放HTML caption，图内少字防乱码 |
| 32 | `piano-zero-to-pro` | 钢琴零基础到即兴伴奏、编曲与教学完整教程 | `life` | 42 | 0/1 | **4** | 钢琴自然手型(握球弧度)vs折指塌腕对比/坐姿距离肘部高度侧面/踏板脚部放置示意/键盘八度分组全景(纯黑白键无错字) | 文字标签优先放HTML caption，图内少字防乱码 |
| 33 | `running-zero-to-pro` | 跑步零基础到马拉松与职业跑步教练完整教程 | `life` | 40 | 0/1 | **4** | 脚掌落地位置对比(跨步刹车vs重心正下方)/正确跑姿侧面链条/热身动态拉伸4动作/跑鞋缓震与足弓受力概念 | 文字标签优先放HTML caption，图内少字防乱码 |
| 34 | `sports-science-rehab` | 运动科学、解剖防伤与饮食营养基础教程 | `life` | 36 | 0/1 | **4** | 人体主要肌群前后面解剖插画/肩颈腰膝常见易伤力线示意/关节活动度方向示意/均衡餐盘营养比例 | 文字标签优先放HTML caption，图内少字防乱码 |
| 35 | `dance-zero-to-instructor` | 零基础舞蹈与团课教学完整教程 | `life` | 38 | 0/2 | **3** | 身体隔离Isolation头部胸腔胯部位置/核心重心转移与屈膝弹性/队形变化俯视点阵 | 文字标签优先放HTML caption，图内少字防乱码 |
| 36 | `jump-rope-zero-to-pro` | 跳绳零基础到花样竞技与考级教练完整教程 | `life` | 36 | 0/1 | **3** | 正确甩绳手腕摇动与肘部位置/双脚离地高度与前脚掌着地/单摇交叉摇动作连拍分解 | 文字标签优先放HTML caption，图内少字防乱码 |
| 37 | `vocal-singing-zero-to-pro` | 声乐与流行演唱零基础到系统教学教程 | `life` | 40 | 0/1 | **3** | 横膈膜腹式呼吸肺部扩张剖面/口腔软腭抬高共鸣腔示意/错误耸肩憋气vs放松下沉对比 | 文字标签优先放HTML caption，图内少字防乱码 |
| 38 | `practical-english-course` | 实用英语：从 26 字母零基础到日常/软件/外贸 | `start` | 30 | 0/0 | **3** | 常见易混元音/辅音口型与舌位侧面剖面(如th咬舌/r卷舌/长短i)/自然拼读氛围场景插图 | 文字标签优先放HTML caption，图内少字防乱码 |

### 5.2 `P1_建议概念插画`（51 门 · 共 107 张）

| # | Slug | 课程标题 | 域 | 课数 | 现图/大SVG | 建议豆包图 | 配图核心场景 | 防幻觉/替代策略 |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | `cv-embodied-ai-course` | 计算机视觉（OpenCV/YOLO）与具身智能仿真入门 | `ai` | 20 | 0/0 | **3** | 目标检测框-语义分割掩码-关键点姿态三图对比/具身智能机械臂视觉抓取场景/摄像头畸变校正对比 | 牌面/精确架构/数据图表用HTML或SVG |
| 2 | `ai-ml-zero-foundation` | 人工智能与机器学习零基础通俗启蒙：告别数学恐惧（22 课 + 2 附录） | `ai` | 22 | 0/0 | **2** | 过拟合-欠拟合-恰好拟合概念场景/监督vs无监督vs强化学习生活化漫画插图 | 牌面/精确架构/数据图表用HTML或SVG |
| 3 | `gpu-cuda-triton-infra` | GPU 并行计算、CUDA / Triton 与分布式训练 AI Infra | `ai` | 20 | 0/0 | **2** | CPU少量大核vs GPU海量小核工厂比喻插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 4 | `rl-llm-alignment-course` | 强化学习（RL）与大模型后训练对齐：SFT / RLHF / DPO / GRPO | `ai` | 20 | 0/0 | **2** | 智能体与环境奖励反馈循环生活化插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 5 | `speech-ai-asr-tts-course` | 语音 AI 工程：ASR 识别、TTS 合成与实时语音对话 | `ai` | 20 | 0/0 | **2** | 声波波形vs梅尔频谱图质感对比/麦克风近讲喷麦与防喷罩示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 6 | `transformer-huggingface-course` | Transformer 架构深解与 Hugging Face transformers 实战 | `ai` | 24 | 0/0 | **2** | 注意力机制词语高亮连线概念图(具体矩阵计算用SVG/代码) | 牌面/精确架构/数据图表用HTML或SVG |
| 7 | `classic-ml-xgboost-course` | 经典机器学习实战：Scikit-learn / XGBoost / LightGBM | `ai` | 22 | 0/0 | **1** | 决策树分裂森林投票概念插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 8 | `ui-ux-design-course` | UI / UX 与平面视觉设计零基础到求职完整教程 | `biz` | 24 | 0/0 | **4** | 留白呼吸感坏例vs好例/视觉层级对比/栅格与卡片圆角统一/色彩60-30-10法则对比 | 牌面/精确架构/数据图表用HTML或SVG |
| 9 | `cross-border-ecommerce-course` | 跨境电商零基础到全球出海实战：Amazon / TikTok Shop / Shopee / Temu 与独立站 | `biz` | 26 | 0/0 | **3** | 跨境出海履约全景(国内集货-海运空运-海外仓-FBA尾程)/不同文化审美视觉对比 | 牌面/精确架构/数据图表用HTML或SVG |
| 10 | `domestic-ecommerce-course` | 国内电商零基础到全平台精通：淘系 / 拼多多 / 京东 / 抖音 / 小红书与私域实战 | `biz` | 26 | 0/0 | **3** | 电商主图卖点构成对比/详情页五屏逻辑氛围图/仓储打包与直播动线全景 | 牌面/精确架构/数据图表用HTML或SVG |
| 11 | `ai-livestreaming-course` | AI 直播与数字人实战：合规选型 / 实时互动 / OBS 推流与风控 | `biz` | 22 | 0/0 | **2** | 数字人直播间画面构图与AI标识合规提示位置/绿幕+采集卡+OBS硬件连接实物外观 | 牌面/精确架构/数据图表用HTML或SVG |
| 12 | `ecommerce-zero-to-pro` | 电商全链路实战教程：选品、算账、运营、投放与跨境 | `biz` | 24 | 0/0 | **2** | 选品-货源-店铺-流量-转化-复购全链路场景插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 13 | `product-manager-course` | 互联网产品经理零基础到求职完整教程 | `biz` | 24 | 0/0 | **2** | 用户旅程地图氛围图/好体验vs糟体验对比插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 14 | `supply-chain-lean-qa` | 供应链管理、精益制造与质量管理基础 | `biz` | 20 | 0/0 | **2** | 现代智能仓库动线全景/5S整理整顿前后车间对比 | 牌面/精确架构/数据图表用HTML或SVG |
| 15 | `pmp-agile-presales-course` | 项目管理（敏捷/PMP 思维）与 B2B 技术售前实战 | `biz` | 22 | 0/0 | **1** | 敏捷迭代Sprint冲刺板生活场景插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 16 | `writing-ip-indie-global` | 深度写作、内容选题与独立开发出海 IP 增长 | `biz` | 20 | 0/0 | **1** | 内容漏斗与创作者工作台氛围插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 17 | `unity-3d-course` | Unity 3D 零基础到求职实战完整教程手册 | `client` | 52 | 0/0 | **3** | 3D场景Gizmo坐标轴/光照烘焙与阴影贴图对比/刚体碰撞器线框示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 18 | `android-app-zero-to-pro` | Android 应用开发零基础到精通与 Jetpack Compose 实战（34 课 + 4 附录） | `client` | 34 | 0/0 | **2** | Android手机导航结构(BottomBar/Drawer)与Compose状态重组概念插画(可配合已有模拟器小工具) | 牌面/精确架构/数据图表用HTML或SVG |
| 19 | `android-custom-view-course` | Android 自定义 View 精通：三大流程 / 事件分发 / Canvas / Compose | `client` | 26 | 0/0 | **2** | Android屏幕坐标系与Measure/Layout/Draw画布叠层立体示意(精确文字用HTML标注) | 牌面/精确架构/数据图表用HTML或SVG |
| 20 | `apple-dev-course` | Apple / iOS 开发 66 课离线完整教程 | `client` | 66 | 0/0 | **2** | iOS人机交互安全区刘海灵动岛示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 21 | `av-ffmpeg-webrtc-course` | 音视频工程基础：FFmpeg、流媒体与 WebRTC | `client` | 24 | 0/0 | **2** | 音视频色度抽样4:4:4 vs 4:2:0模糊对比/视频帧I-P-B压缩概念图 | 牌面/精确架构/数据图表用HTML或SVG |
| 22 | `bluetooth-wifi-wireless-course` | 蓝牙（Classic / BLE）与 Wi-Fi 无线互联开发实战（含 Android 专题） | `client` | 24 | 0/0 | **2** | 2.4GHz vs 5GHz穿墙衰减与速率对比场景/BLE广播连接生活场景(手表耳机) | 牌面/精确架构/数据图表用HTML或SVG |
| 23 | `car-projection-dev-course` | 车载互联投屏开发：Android Auto / CarPlay / CarLife+ / HiCar | `client` | 22 | 0/0 | **2** | 手机→车载中控投屏交互俯视与驾驶员视线安全区示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 24 | `cocos-creator-38` | Cocos Creator 3.8 零基础到精通完整教程 | `client` | 38 | 0/10 | **2** | 2D精灵锚点与9宫格拉伸效果对比/视差滚动多层背景示意(已有10张大SVG可互补) | 牌面/精确架构/数据图表用HTML或SVG |
| 25 | `harmonyos-arkts-course` | HarmonyOS 鸿蒙 ArkTS 零基础到原生应用实战（24 课 + 2 附录） | `client` | 24 | 0/0 | **2** | 鸿蒙一次开发多端部署(手机/平板/车机/手表)生态场景图 | 牌面/精确架构/数据图表用HTML或SVG |
| 26 | `harmonyos-flutter-course` | HarmonyOS NEXT（ArkTS / ArkUI）原生开发实战 | `client` | 24 | 0/0 | **2** | 多端设备自适应布局场景插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 27 | `ios-custom-view-course` | iOS 自定义 View 精通：UIKit / Core Graphics / CALayer / SwiftUI Canvas | `client` | 26 | 0/0 | **2** | iOS CALayer图层树与圆角阴影裁剪立体示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 28 | `flutter-dart-course` | Flutter 与 Dart 3 跨平台应用开发实战 | `client` | 22 | 0/0 | **1** | Widget树叠层概念立体插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 29 | `css-modern-layout-course` | CSS 现代布局零基础到 Flex / Grid 响应式与动效精通（24 课 + 2 附录） | `dev` | 24 | 0/0 | **2** | Flex主轴交叉轴与Grid二维网格立体概念图(主要配合真实CSS实时预览) | 牌面/精确架构/数据图表用HTML或SVG |
| 30 | `mobile-h5-course` | 移动端 H5 页面与微信 H5 开发实战教程 | `dev` | 20 | 0/0 | **1** | 移动端视口与刘海屏safe-area示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 31 | `asset-allocation-investing-basics` | 资产配置与金融工具科普：存款、国债、ETF、股票估值、保险与防骗 | `finance` | 24 | 0/0 | **2** | 资产配置金字塔稳健到进取概念插画(零荐股无具体收益率承诺) | 牌面/精确架构/数据图表用HTML或SVG |
| 32 | `finance-macro-economics-course` | 金融通识与宏观经济零基础入门：货币、利率、通胀、汇率与周期 | `finance` | 24 | 0/0 | **2** | 通胀购买力缩水比喻/经济周期四季隐喻插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 33 | `company-finance-accounting-course` | 公司财务、会计报表与创业财税合规教程 | `finance` | 24 | 0/0 | **1** | 资产负债表左右天平平衡比喻插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 34 | `personal-finance-tax-course` | 个人财务常识、五险一金个税与理财防骗教程 | `finance` | 20 | 0/0 | **1** | 家庭现金流三水池(备用金/消费/长期)比喻插画 | 牌面/精确架构/数据图表用HTML或SVG |
| 35 | `bioinfo-health-ai-carbon` | 生物信息、医疗 AI 与双碳 ESG 跨学科全景通识 | `hw` | 20 | 0/0 | **3** | DNA双螺旋到测序片段概念插画/医疗影像AI辅助阅片场景/光伏风电储能双碳生态图 | 牌面/精确架构/数据图表用HTML或SVG |
| 36 | `embedded-course` | 嵌入式开发全套教程（100 课 · 离线全集） | `hw` | 100 | 0/0 | **3** | MCU开发板周边实物生态(STM32/ESP32/传感器/杜邦线/逻辑分析仪)/面包板与供电连接示意 | 牌面/精确架构/数据图表用HTML或SVG |
| 37 | `iot-internet-of-things-course` | 物联网 IoT 全链路零基础到工程实战教程 | `hw` | 22 | 0/0 | **3** | 感-传-云-端物联网全场景立体图(智能家居/温湿度节点/网关/云端手机) | 牌面/精确架构/数据图表用HTML或SVG |
| 38 | `semiconductor-chip-dev-course` | 半导体芯片开发、FPGA 与主流开发板实战教程 | `hw` | 24 | 0/0 | **3** | 硅晶圆→光刻→切割→封装→PCB板演进图/FPGA与ASIC芯片封装外观/PCB多层板截面 | 牌面/精确架构/数据图表用HTML或SVG |
| 39 | `blockchain-web3-course` | 区块链与 Web3 零基础到开发与合规教程 | `hw` | 22 | 0/0 | **2** | 中心化账本vs分布式区块链接龙概念隐喻插画(纯科普零投机) | 牌面/精确架构/数据图表用HTML或SVG |
| 40 | `btc-eth-tron-principles-course` | 比特币（BTC）、以太坊（ETH）与波场（TRON/TRX）原理与出圈真相（纯科普版） | `hw` | 18 | 0/0 | **2** | 工作量证明算力比喻vs质押验证场景插画(纯科普防误导) | 牌面/精确架构/数据图表用HTML或SVG |
| 41 | `quantum-computing-intro` | 量子计算去泡沫通识：量子比特、电路与 Qiskit 入门 | `hw` | 20 | 0/0 | **2** | 经典比特硬币正反面vs量子比特布洛赫球隐喻插画/超导稀释制冷机外观概念 | 牌面/精确架构/数据图表用HTML或SVG |
| 42 | `mahjong-zero-to-pro` | 中国麻将零基础到上桌精通：牌理 / 算番 / 川麻 / 广东 / 长沙 / 国标（纯娱乐版） | `life` | 24 | 0/0 | **3** | 麻将桌四方东南西北座位与摸打方向/牌墙码牌外观/手牌立牌透视(具体万筒条字牌面禁AI画，用HTML/Unicode或SVG) | 牌面/精确架构/数据图表用HTML或SVG |
| 43 | `music-theory-rhythm-audio` | 通用乐理、视唱练耳、节奏与录音混音零基础教程 | `life` | 38 | 0/1 | **2** | 录音室话筒心形/全向/8字形指向性立体示意/声学吸音棉与低频陷阱摆放 | 牌面/精确架构/数据图表用HTML或SVG |
| 44 | `paodekuai-zero-to-pro` | 跑得快零基础到精通教程：15 张 / 16 张规则、顶牌防包赔与记牌控场 | `life` | 20 | 0/0 | **2** | 跑得快桌面站位与顶牌/下家单张防包赔场景插画(不画具体数字点花色) | 牌面/精确架构/数据图表用HTML或SVG |
| 45 | `poker-cards-zero-to-pro` | 扑克打牌零基础到精通：斗地主 / 掼蛋 / 跑得快 / 升级 / 五十K（纯娱乐版） | `life` | 22 | 0/0 | **2** | 纯娱乐牌桌座位方向俯视+出牌顺序箭头(牌面文字易画错，具体牌型用HTML/CSS渲染) | 牌面/精确架构/数据图表用HTML或SVG |
| 46 | `zipai-paohuzi-zero-to-pro` | 字牌（跑胡子 / 扯胡子 / 长牌 / 大贰）零基础到上桌教程（纯娱乐版） | `life` | 22 | 0/0 | **2** | 字牌(跑胡子)桌面发牌布局与摸牌顺时针方向(汉字大小写壹/一极易AI画错，字牌明细一律用HTML/CSS卡片) | 牌面/精确架构/数据图表用HTML或SVG |
| 47 | `computer-basics-first-mile` | 零基础电脑与数字素养先导课：第一公里必修 | `start` | 20 | 0/0 | **4** | 台式机/笔记本接口实物全家福(USB-A/Type-C/HDMI/DP/RJ45)/主机箱内部核心件识别/显示器线材插法/机械硬盘vsSSD外观 | 牌面/精确架构/数据图表用HTML或SVG |
| 48 | `cybersecurity-privacy-course` | 个人网络安全、隐私保护与防骗常识教程 | `start` | 20 | 0/0 | **2** | 钓鱼链接/社工诈骗常见场景漫画插画(无真实黑客界面) | 牌面/精确架构/数据图表用HTML或SVG |
| 49 | `learning-pkm-course` | 科学学习法、费曼输出与个人知识管理教程 | `start` | 20 | 0/0 | **2** | 费曼学习法输出闭环生活插画/记忆遗忘曲线氛围图 | 牌面/精确架构/数据图表用HTML或SVG |
| 50 | `workplace-comm-ppt-course` | 职场表达、PPT 逻辑排版与商业写作协作教程 | `start` | 20 | 0/0 | **2** | PPT排版密密麻麻反例vs留白聚焦好例/对齐对比 | 牌面/精确架构/数据图表用HTML或SVG |
| 51 | `negotiation-nvc-comm` | 商务谈判、非暴力沟通与反操纵识局 | `start` | 20 | 0/0 | **1** | 沟通肢体语言开放vs防御姿态对比 | 牌面/精确架构/数据图表用HTML或SVG |

### 5.3 `P2_少量概念图+SVG为主`（49 门 · 共 49 张）

| # | Slug | 课程标题 | 域 | 课数 | 现图/大SVG | 建议豆包图 | 配图核心场景 | 防幻觉/替代策略 |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | `ai-agent-course` | AI Agent 开发：零基础到就业精通全套教程 | `ai` | 72 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 2 | `ai-agent-usage-guide` | AI Agent 与 AI 编程工具使用实战教程 | `ai` | 36 | 0/1 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 3 | `data-analysis-excel-bi` | 数据分析与办公自动化：Excel / SQL / Pandas / BI 实战 | `ai` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 4 | `data-engineering-warehouse` | 数据工程与数据仓库：Spark / Flink / Airflow / ClickHouse | `ai` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 5 | `local-llm-vllm-sglang-course` | 本地大模型部署与高并发推理服务：Ollama / vLLM / SGLang / 量化与压测 | `ai` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 6 | `mcp-a2a-agent-evals-course` | MCP / A2A 协议与 AI Agent 测评工程：Evals / Tracing / Guardrails | `ai` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 7 | `n8n-dify-coze-workflow-course` | n8n / Dify / Coze 零代码与 AI 自动化工作流实战 | `ai` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 8 | `vibe-coding-course` | Vibe Coding 氛围编程实战：从零做出真产品到安全上线 | `ai` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 9 | `android-framework-course` | Android 基础与 Framework 完整教程（90 课） | `client` | 90 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 10 | `game-client-platforms-course` | 游戏客户端跨平台开发（手游 / Web / PC 端游） | `client` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 11 | `android-reverse-engineering-lab` | Android App 逆向实战实验课：从 APK 解剖到 Frida 动态分析 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 12 | `auth-security-iam-course` | 服务端认证授权与身份安全：Session / JWT / OAuth 2.1 / OIDC / RBAC / Passkey | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 13 | `backend-business-patterns-course` | 业务后端核心实战：支付对账 / 异步任务 / Webhook / 导入导出 / 时区与多租户 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 14 | `backend-perf-troubleshooting-course` | 服务端性能调优、可观测性与线上排障实战：Profiling / GC / 慢 SQL / eBPF / 故障复盘 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 15 | `backend-zero-to-first-api` | 服务端开发零基础入门导论：从点击按钮到上线第一个 API | `dev` | 23 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 16 | `career-interview-ai-portfolio` | 求职通关、简历重构与 AI 时代作品集实战教程 | `dev` | 20 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 17 | `cloud-arch-iac-finops-course` | 云架构、网络基础设施与容灾实战：DNS / CDN / LB / VPC / Terraform / 灾备 / FinOps | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 18 | `design-patterns-ddd-course` | 设计模式、代码重构与领域驱动设计 DDD 实战 | `dev` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 19 | `desktop-binary-analysis-defense-course` | 电脑端软件二进制分析、崩溃排障与恶意样本取证（Windows / Linux / macOS） | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 20 | `desktop-reverse-engineering-lab` | Windows 桌面软件逆向实战实验课：PE → x64dbg → Ghidra → 授权逻辑 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 21 | `distributed-systems-consensus-course` | 分布式系统深入：CAP / Raft / 分布式锁 / 分布式事务 / 幂等与容错 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 22 | `docker-devops-course` | 从零基础到云原生运维与 Docker 全能实战教程 | `dev` | 85 | 0/1 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 23 | `dsa-algorithms-course` | 数据结构与算法思维：AI 时代笔试与性能判断力 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 24 | `enterprise-secops-course` | 企业级安全工程与合法防守：SecOps / 云安全 / 合规 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 25 | `git-maven-gradle-course` | Git 版本控制与团队协作实战（全语言通用） | `dev` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 26 | `git-zero-to-pro` | Git 版本控制零基础到团队协作与急救精通（24 课 + 2 附录） | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 27 | `github-tools-mastery` | GitHub 开源效率工具实战（CC Switch / Magpie / Orca 等） | `dev` | 20 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 28 | `high-concurrency-net-io-course` | 高并发网络编程与服务端 IO 深入：TCP / TLS / HTTP/2・3 / epoll / Netty / io_uring | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 29 | `html-css-js-foundation` | HTML5 与 CSS3 现代网页排版教程（含 JS 入门过渡） | `dev` | 26 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 30 | `kubernetes-sre-course` | Kubernetes、CI/CD 与 SRE 可观测性实战 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 31 | `linux-ubuntu-course` | Linux 与 Ubuntu 零基础到求职完整教程 | `dev` | 68 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 32 | `mobile-app-analysis-hardening-course` | 移动 App 结构分析、合规审计与安全加固实战（Android / iOS） | `dev` | 26 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 33 | `modern-re-ecosystem-rea-course` | 现代多形态软件分析、固件审计与 AI 辅助逆向工作流（含 REA / Electron / .NET / Wasm） | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 34 | `network-os-sysdesign-course` | 计算机网络、操作系统、消息队列与系统设计深入教程 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 35 | `nginx-zero-to-job` | Nginx + Linux 运维从零基础到求职完整教程 | `dev` | 48 | 0/6 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 36 | `qt-cpp-gui-course` | Qt 6 跨平台桌面 GUI（C++ / QML）零基础到求职教程 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 37 | `react-core-course` | React 19 核心编程零基础到精通 | `dev` | 26 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 38 | `react-nextjs-echarts-course` | React 19 + Next.js 全栈与 ECharts 数据可视化教程 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 39 | `reverse-engineering-zero-foundation` | 逆向工程与二进制原理零基础启蒙：核心名词、编译透视与合法安全边界 | `dev` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 40 | `typescript-vue3-course` | Vue 3 工程化与求职实战（配合独立 TypeScript 课） | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 41 | `wasm-edge-computing-course` | WebAssembly（Wasm）与边缘计算工程入门 | `dev` | 20 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 42 | `web-security-owasp-lab-course` | Web 安全防护与 OWASP Top 10 合法靶场实战 | `dev` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 43 | `wechat-miniprogram-cloud` | 微信小程序与微信云开发零基础到上线教程 | `dev` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 44 | `windows-internals-dfir-course` | Windows 系统底层机制、安全日志与应急取证实战 | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 45 | `wireshark-network-forensics-course` | 网络抓包与流量取证实战：Wireshark / TCP-IP / HTTP / TLS / PCAP | `dev` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 46 | `audit-zero-to-pro` | 审计零基础到精通：财务报表审计、内控与 IT 审计实战教程 | `finance` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 47 | `business-law-ip-compliance` | 商业合同、知识产权与数据/劳动合规通识 | `finance` | 22 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 48 | `cli-terminal-shell-foundation` | 命令行终端与开发环境通用基础：Win / macOS / Linux | `start` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |
| 49 | `cs-math-logic-foundation` | 程序员与 AI 零基础数理逻辑桥接课 | `start` | 24 | 0/0 | **1** | 可选 1 张总览隐喻/生态全景图；主干流程优先用内联 SVG / Mermaid / 真实终端输出 | 主力用 SVG / Mermaid / 真实截图 |

### 5.4 `P3_纯代码或SVG优先(无需豆包)`（37 门 · 建议豆包 0 张）

| # | Slug | 课程标题 | 域 | 课数 | 现图/大SVG | 建议豆包图 | 配图核心场景 | 防幻觉/替代策略 |
|---:|---|---|---|---:|---:|---:|---|---|
| 1 | `pytorch-ai-engineering-course` | PyTorch、RAG 工程化、测评与本地推理部署 | `ai` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 2 | `jni-ndk-course` | JNI 与 Android NDK 跨语言原生开发：Java/Kotlin ↔ C/C++ | `client` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 3 | `api-grpc-graphql-course` | 现代 API 架构与跨语言通信：REST / gRPC / GraphQL / WebSocket | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 4 | `applied-cryptography-encoding-course` | 实用密码学工程与常见编码/算法识别实战 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 5 | `c-zero-to-job` | C 语言零基础到就业完整课程教程 | `dev` | 113 | 0/5 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 6 | `cicd-github-actions-ansible-course` | CI/CD 自动化流水线与 Ansible 配置管理：GitHub Actions / GitLab CI / 安全发布 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 7 | `cpp-zero-to-job` | 零基础 C++ 从入门到精通及求职完整教程 | `dev` | 108 | 0/10 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 8 | `csharp-dotnet-course` | C# 与 .NET 零基础到求职完整教程 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 9 | `elasticsearch-opensearch-course` | Elasticsearch / OpenSearch 搜索与日志分析深入：倒排索引 / 分词 / BM25 / 向量混合 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 10 | `go-backend-course` | Go 语言与高并发云原生后端零基础到求职教程 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 11 | `java-core-se-course` | Java SE 核心语言零基础到进阶（JDK 21 LTS） | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 12 | `java-mybatis-handbook` | Java 与 MyBatis 经典 100 课合集（新人建议先看独立拆分课） | `dev` | 100 | 0/6 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 13 | `java-web-servlet-course` | JavaWeb 原生底层教程（Tomcat / Servlet / MVC） | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 14 | `javascript-core-course` | 现代 JavaScript 核心编程：ES6+ / 异步 / DOM / 事件循环 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 15 | `kafka-deep-dive-course` | Apache Kafka 分布式消息队列深度实战：KRaft / 分区 / 零拷贝 / 积压治理 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 16 | `kotlin-zero-to-job` | Kotlin 零基础到精通：Android / 后端 / 协程与跨平台 | `dev` | 26 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 17 | `maven-gradle-build-course` | Maven 与 Gradle 构建工具实战（Java / Kotlin 专属） | `dev` | 20 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 18 | `mq-search-distributed` | 消息队列与搜索引擎全景速览（深入建议看 Kafka / ES 专精课） | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 19 | `mybatis-plus-orm-course` | MyBatis 与 MyBatis-Plus 实战精通 | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 20 | `mysql-zero-to-job` | MySQL 零基础到精通・完整求职教程 | `dev` | 42 | 0/4 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 21 | `nodejs-fullstack-handbook` | Node.js 零基础到全栈就业完整教程手册 | `dev` | 74 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 22 | `nosql-storage-sharding-course` | NoSQL、对象存储与海量数据架构：MongoDB / S3・MinIO / 时序库 / 向量库 / 分库分表 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 23 | `oracle-database-course` | Oracle 数据库零基础到企业级实战：23ai / 19c 与 PL/SQL | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 24 | `postgresql-course` | PostgreSQL 零基础到精通 · 全栈就业 70 课 | `dev` | 70 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 25 | `python-sec-automation-course` | 安全分析与合规审计自动化工程：Python / 二进制解析 / YARA / CI 流水线 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 26 | `python-zero-to-job` | Python 零基础到后端/自动化/AI 完整教程 | `dev` | 26 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 27 | `redis-zero-to-job` | Redis 与后端开发零基础到精通完整教程 | `dev` | 68 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 28 | `regex-compiler-ast-course` | 正则表达式与编译原理入门：Lexer / Parser / AST 实战 | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 29 | `rust-systems-course` | Rust 与内存安全系统开发实战 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 30 | `software-testing-automation-course` | 软件测试、接口/UI 自动化与性能压测实战教程 | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 31 | `spring-cloud-alibaba-course` | Spring Cloud Alibaba 微服务与中间件实战教程 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 32 | `springboot-zero-to-job` | Spring Boot 从零项目经验到求职完整教程 | `dev` | 49 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 33 | `sql-zero-to-pro` | SQL 数据库查询零基础到复杂报表与窗口函数精通（24 课 + 2 附录） | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 34 | `sqlite-local-first-course` | SQLite 嵌入式数据库与 Local-First 应用实战：WAL / FTS5 / 备份与 Web Wasm | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 35 | `typescript-language-course` | TypeScript 零基础到类型体操与工程实战 | `dev` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 36 | `webpack-build-course` | Webpack 5 前端工程化构建零基础到精通 | `dev` | 24 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |
| 37 | `programming-zero-primer` | 编程零基础启蒙：从大白话到程序思维与第一个小程序（22 课 + 2 附录） | `start` | 22 | 0/0 | **0** | 代码、命令行、SQL、构建配置、类型系统或协议报文——AI 生图反而易错字误导，直接用高亮代码块+内联 SVG | 100% 代码高亮 + 内联 SVG |

---

## 六、直接复制给豆包的精编生图提示词库（首批 60 张 · 覆盖 16 门最核心 P0 课）

> **使用方法**：在豆包「图像生成」中把比例调成 `16:9`（每张单独复制代码块发送），挑选最清晰无错的一张保存至对应 `assets/illustrations/<slug>/...` 路径；每批生成完先过第七节验收清单。

### Batch D1 · 制造/安全/急救（25 张）

#### 1. `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/01-injection-mold-cutaway.webp`（16:9 · 注塑模具三维剖面结构）
- **推荐图注 `<figcaption>`**：注塑模具剖面示意图：定动模、浇注系统、顶出机构、导柱导套与冷却水路布局
```text
现代工业教材级三维等轴测剖面插画，展示一套完整的两板式注塑模具打开状态：定模、动模、型腔、主流道、分流道、浇口、顶针板、导柱导套、蓝色冷却水路管道清晰分色；干净暖米白纯色背景 #F7F5F0，柔和摄影棚级全局光照，金属钢材质真实细腻，高清晰度，无文字无字母无数字无水印无Logo，方便后期配图注
```

#### 2. `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/02-slider-lifter-undercut.webp`（16:9 · 滑块与斜顶倒扣脱模对比）
- **推荐图注 `<figcaption>`**：倒扣脱模二件套对比：左为侧向滑块（外倒扣），右为斜顶（内倒扣）
```text
左右双分屏工业教学插画，纯干净浅米白背景 #F7F5F0。左侧展示塑料外壳外侧倒扣卡位由斜导柱带动金属滑块向外侧退出的机械动作与箭头；右侧展示内部倒扣卡钩由倾斜顶出的斜顶杆向内侧斜退的机械动作与箭头；金属银灰与塑料浅蓝强对比，线条锐利，教材级3D渲染，画面内无任何文字无数字无乱码
```

#### 3. `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/03-injection-defects-grid.webp`（16:9 · 注塑 6 大常见缺陷微距对照）
- **推荐图注 `<figcaption>`**：注塑 6 大外观缺陷微距识别（从左到右、从上到下）：缩水、飞边、熔接痕、烧焦、银纹、缺胶
```text
3列2行整齐排列的微距摄影风教学对比图，浅灰干净背景，6个相同的哑光浅灰注塑塑料平板样件分别清晰展示6种典型外观缺陷：左上表面凹陷缩水、中上边缘薄溢料飞边、右上两股料流交汇处细微熔接痕、左下末端边缘轻微发黑烧焦、中下表面放射状银白色气泡纹银纹、右下角落未填满缺胶短射；极高细节微距光影，无文字无标签无水印
```

#### 4. `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/04-stamping-die-sheetmetal.webp`（16:9 · 冲压模具冲裁过程示意）
- **推荐图注 `<figcaption>`**：冲压模冲裁三步过程：压料 → 剪切分离 → 成品/废料排出
```text
干净工业教学3D剖面插画，浅米白纯色背景 #F7F5F0，从左到右三连帧展示金属薄板冲压落料过程：接触压料、上模冲头下压剪切并产生轻微塌角与光亮带、穿透分离掉落成品片与废料边；清晰标注颜色区分上模凸模、下模凹模、压料板、铜色金属板带，无文字无数字无水印
```

#### 5. `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/05-diecasting-process.webp`（16:9 · 压铸模具与铝合金压铸件）
- **推荐图注 `<figcaption>`**：压铸成型过程示意及脱模后的典型铝合金散热壳毛坯（含料柄与渣包）
```text
干净现代工业科普3D插画，暖白背景 #F7F5F0，左侧展示冷室压铸机压射室将银亮液态金属高速推入精密钢模腔的剖面示意，右侧展示脱模后带浇口与溢流渣包的精密铝合金电机散热壳压铸件，真实金属反光质感，无文字无数字无Logo
```

#### 6. `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/01-screw-heads-catalog.webp`（16:9 · 常见螺丝头型实物全家福）
- **推荐图注 `<figcaption>`**：常用紧固件头型识别：外六角、内六角圆柱、盘头、沉头、法兰防松、紧定与自攻丝
```text
干净电商工业百科微距静物排版，浅灰白纯色背景，整齐2行4列摆放8种不锈钢金属螺丝特写并带统一柔和阴影：内六角圆柱头、外六角螺栓、盘头十字、沉头十字、圆头内六角、法兰面带齿六角、紧定无头机米螺丝、自攻燕尾丝；金属螺纹锐利真实，俯斜45度视角，无文字无数字无水印
```

#### 7. `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/02-locking-methods-compare.webp`（16:9 · 五金防松 4 种方案对比）
- **推荐图注 `<figcaption>`**：4 种典型螺纹防松方案：弹簧垫圈、尼龙防松螺母、双螺母对顶、开口销槽螺母
```text
2行2列干净工业教学3D特写图，浅米白背景 #F7F5F0，分别展示4种螺栓螺母防松结构局部剖面：左上开口弹簧垫圈弹性顶紧、右上尼龙嵌件锁紧螺母蓝色尼龙圈咬合螺纹、左下双螺母对顶锁定、右下开口销穿过带槽螺母与螺栓孔；金属材质细腻，高对比，无文字无标签
```

#### 8. `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/03-surface-finish-swatches.webp`（16:9 · 金属表面处理质感对比板）
- **推荐图注 `<figcaption>`**：8 种金属表面处理实物色板：拉丝、本色阳极、黑硬质氧化、镀锌、镀镍、发黑、达克罗、喷粉
```text
整齐2行4列排列的8块相同圆角方形金属样板微距静物摄影，浅暖白背景，分别展现真实表面处理光泽与色彩差异：本色拉丝不锈钢、哑光银色喷砂阳极氧化铝、深黑硬质阳极氧化、亮蓝白镀锌、镜面亮镍、发黑发蓝钢、灰色磨砂达克罗、橙色哑光静电喷粉；光影一致清晰，无文字无水印
```

#### 9. `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/04-sheetmetal-bending-kfactor.webp`（16:9 · 钣金折弯展开与内圆角示意）
- **推荐图注 `<figcaption>`**：钣金折弯原理示意：平板展开 → 90°折弯（放大处标示内压外拉与中性层概念）
```text
干净工业教学3D插画，纯浅米白背景 #F7F5F0，左侧展示一块平整展开的铝合金钣金平板带浅色折弯参考虚线，中间绿色箭头过渡，右侧展示折成90度L型后的钣金件，局部放大圆圈显示内侧受压、外侧受拉以及中间中性层虚线，几何精准清爽，无文字无数字无水印
```

#### 10. `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/01-cnc-3axis-vs-5axis.webp`（16:9 · 三轴 vs 五轴 CNC 加工对比）
- **推荐图注 `<figcaption>`**：三轴 CNC 与五轴联动 CNC 对比：左为直线三轴，右为带双旋转轴复杂曲面叶轮加工
```text
左右双分屏工业3D教学插画，暖白纯色背景 #F7F5F0。左侧展示立式三轴CNC主轴垂直向下铣削简单铝块模具（箭头示X/Y/Z直线方向）；右侧展示摇篮式五轴联动CNC工作台多角度倾斜摆动、球头刀垂直加工复杂叶轮曲面（加弧形旋转箭头）；现代银白机床质感，干净无文字无数字
```

#### 11. `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/02-dfm-internal-corner.webp`（16:9 · DFM 常见设计坑：直角内腔 vs 圆角避让）
- **推荐图注 `<figcaption>`**：CNC 必懂 DFM 避坑：左为尖内角铣刀够不到（需线切割/EDM或清角），右为合理内圆角
```text
左右对比工业教学3D俯斜插画，浅米白背景 #F7F5F0。左侧红色细边框表示错误设计：圆柱形铣刀铣削铝块矩形深腔，刀具无法到达尖锐90度内直角导致红色阴影残留报错；右侧绿色细边框表示正确设计：矩形内腔四个内角留有平滑圆角R且刀径与圆角匹配，一次流畅切削干净；清晰直观，无文字无数字
```

#### 12. `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/03-3dprint-fdm-sla-sls.webp`（16:9 · 3D 打印 FDM/SLA/SLS 表面纹理对比）
- **推荐图注 `<figcaption>`**：三大增材制造表面质感对比（左到右）：FDM 明显层纹、SLA 光滑高精树脂、SLS 尼龙细磨砂
```text
3列横排干净微距对比摄影，浅灰白纯色背景，3个完全相同的几何齿轮模型并排特写展示真实增材工艺表面质感差异：左为FDM熔融沉积有明显水平层纹的黑色塑料件、中为SLA光固化极其光滑半透树脂件、右为SLS尼龙粉烧结均匀细磨砂灰白件；光影锐利细节逼真，无文字无水印
```

#### 13. `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/04-cnc-ppe-safety-compare.webp`（16:9 · 旋转机床劳保红线对比）
- **推荐图注 `<figcaption>`**：旋转机床生命安全红线：严禁戴手套/散长发操作；必须戴护目镜、扎紧袖口与头发
```text
左右双分屏扁平矢量安全教育插画，干净纯白背景。左侧柔和红色警示底框：工人错误戴着棉纱手套伸手靠近正在旋转的钻床/车床卡盘，长发松散未束起，明显红叉符号；右侧柔和绿色安全底框：工人规范佩戴透明防飞溅护目镜、袖口扣紧、短发/长发盘入工作帽、**赤手不戴手套**安全站立操作；无文字无乱码
```

#### 14. `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/01-loto-lockout-tagout.webp`（16:9 · LOTO 挂牌上锁实操场景）
- **推荐图注 `<figcaption>`**：强电作业保命铁律：断电后执行 LOTO（上锁挂牌），钥匙随身保管严禁他人误合闸
```text
现代安全教育写实插画，明亮整洁工业车间背景，特写电工规范断电后在配电箱主断路器手柄上安装红色塑料断路器锁扣、扣上黄色安全挂锁并悬挂醒目红白警示吊牌（牌面留白不写乱码文字），电工佩戴绝缘安全帽与防护眼镜；光线干净专业，无文字无乱码无水印
```

#### 15. `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/02-insulated-tools-ppe.webp`（16:9 · 强电绝缘工具与劳保识别）
- **推荐图注 `<figcaption>`**：常用强电绝缘工具与个人防护装备（PPE）识别清单（无特种作业操作证严禁带电作业）
```text
干净工业教材级静物俯拍插画，暖白纯色背景 #F7F5F0，整齐摆放标准红黄双色VDE绝缘电工工具套装：绝缘斜口钳、绝缘尖嘴钳、绝缘螺丝刀组、高压验电笔、黄色绝缘手套、绝缘安全帽与电工绝缘鞋；每件清晰独立柔和阴影，绝对不要生成模糊文字数字，无水印
```

#### 16. `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/03-multimeter-clamp-holding.webp`（16:9 · 万用表与钳形表安全握持对比）
- **推荐图注 `<figcaption>`**：钳形电流表正确用法：只夹单根导线测电流（夹多根线磁场抵消读数不准）
```text
左右双分屏写实教学插画，干净浅灰白背景。左侧展示正确佩戴护具使用钳形电流表张开钳口仅夹住**单根**彩色绝缘火线测量交流电流（其余线分开）；右侧展示错误把整束多根线一起夹进钳口并打醒目红色叉号；清晰直观，绝对不要画出具体错误电压数字或复杂电路图，无文字无水印
```

#### 17. `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/04-distribution-box-appearance.webp`（16:9 · 标准工业配电柜外观分区）
- **推荐图注 `<figcaption>`**：整洁工业控制柜分区外观认知：上层空开保护、中层控制接触器、下层端子排与规范走线槽
```text
现代工业教学插画，干净浅米白背景 #F7F5F0，展示一只规整打开柜门的现代电气控制柜外观（概念分区而非接线图）：上方整齐成排白色小型断路器、中间蓝色/灰色交流接触器与热继电器、下方整齐排列带颜色区分的铜排与接线端子排、左右规整灰色线槽束线，整体整洁安全；无文字无具体端子号无乱码
```

#### 18. `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/01-components-lineup.webp`（16:9 · 低压电子常用元器件实物全家福）
- **推荐图注 `<figcaption>`**：电子电路基础元器件识别全家福（具体型号参数请以丝印与官方 Datasheet 为准）
```text
干净科普微距静物摄影风，纯白背景，2行5列整齐排列10种经典电子直插与贴片元器件实物特写：色环电阻、电解电容、瓷片电容、发光二极管LED、整流二极管、三极管TO-92、MOS管TO-220、色环电感、石英晶振、轻触按键开关；色彩还原真实清晰，无文字无水印
```

#### 19. `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/02-breadboard-layout-concept.webp`（16:9 · 面包板插接实物概念俯视图）
- **推荐图注 `<figcaption>`**：面包板内部连通规律示意：两侧供电轨横向通，中间每列 5 孔竖向通（隔开中间凹槽）
```text
干净教学3D俯斜插画，浅米白纯色背景 #F7F5F0，展示一块标准白色实验面包板，上方插有一颗黑色MCU开发小板、几颗彩色LED和色环电阻、红黑蓝黄规范弯折的跳线连接电源轨，用半透明浅绿发光高亮条直观表示上下电源轨横向连通、中间插孔竖向5孔连通；无文字无数字无水印
```

#### 20. `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/03-solder-joints-compare.webp`（16:9 · 焊点好坏微距对比图）
- **推荐图注 `<figcaption>`**：PCB 焊接质量微距识别：饱满凹面火山锥为佳，警惕堆锡成球、灰暗虚焊与相邻连锡
```text
2行2列高倍微距摄影风教学对比，浅灰干净背景，展示PCB电路板焊盘与金属引脚的4种典型焊接质量：左上饱满光亮呈火山锥形的完美焊点（柔和绿色勾号）；右上焊锡过多鼓成圆球状的球形焊点（红叉）；左下灰暗粗糙有裂缝的冷焊虚焊（红叉）；右下两个相邻焊盘连锡短路桥接（红叉）；极高写实微距细节，无文字无水印
```

#### 21. `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/04-soldering-safe-posture.webp`（16:9 · 桌面电烙铁安全焊接姿势）
- **推荐图注 `<figcaption>`**：低压电子焊接安全规范：防静电垫、抽烟通风、握隔热手柄、戴护目镜防炸锡
```text
明亮干净扁平写实教学插画，纯浅米白背景 #F7F5F0，工作台上放着防静电绿垫、恒温焊台、海绵支架、桌面抽烟风扇，手握黑色隔热防烫手柄呈握笔姿势焊接PCB，佩戴透明护目镜，鼻口远离上升的淡淡白色助焊烟雾；整洁安全，无文字无水印
```

#### 22. `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/01-cpr-posture-side.webp`（16:9 · CPR 胸外按压姿势侧面示意）
- **推荐图注 `<figcaption>`**：CPR 胸外按压姿势科普示意（非医疗诊断/请参加红十字会或医院持证线下实操培训）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，侧面视角展示模拟人平躺在坚硬地面上，施救者双膝跪在胸廓一侧、双臂完全伸直垂直地面、肩膀正对双手掌根位于两乳头连线中点胸骨下半段，垂直向下按压方向配简洁蓝箭头；专业温和卫生教育风，无文字无数字无血腥
```

#### 23. `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/02-aed-pad-placement.webp`（16:9 · AED 电极片粘贴位置示意）
- **推荐图注 `<figcaption>`**：成人 AED 电极片标准粘贴位置科普（请按设备语音提示与现场持证人员指导操作）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，正面平视展示简洁中性人体上半身轮廓与两片浅色AED电极片标准粘贴位置：一片在右侧锁骨下方右胸上部、另一片在左侧乳头外下方腋中线处，连接线连向旁侧绿色简约AED设备外壳；清晰温和无暴露无血腥无文字无乱码
```

#### 24. `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/03-heimlich-standing.webp`（16:9 · 成人海姆立克站位与手势）
- **推荐图注 `<figcaption>`**：清醒成人海姆立克急救法站位与冲击方向科普（若出现急性危症立即拨打 120）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，侧面视角展示施救者站在清醒气道梗阻患者身后呈弓步站稳、双臂环抱腰部，一手握拳拇指侧朝内顶在肚脐上方两横指与胸骨下端之间，另一手包住拳头向上向内快速冲击（简洁弧形箭头）；温和清晰，无文字无水印
```

#### 25. `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/04-sleep-environment.webp`（16:9 · 科学睡眠环境要素插画）
- **推荐图注 `<figcaption>`**：科学睡眠环境要素：黑暗、安静、凉爽通风、减少睡前蓝光并维持颈椎自然中立
```text
温馨现代扁平科普插画，柔和低饱和浅蓝夜间色调，展现理想卧室睡眠环境：遮光窗帘隔绝外光、手机充电远离床头放在桌面、柔和暖色低亮度夜灯、通风适度、人体侧卧脊柱自然中立贴合枕头曲线；干净治愈系，无文字无水印
```

### Batch D2 · 摄影/调色/设计/3D（15 张）

#### 1. `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/01-composition-grid-4in1.webp`（16:9 · 构图四法实景对比图）
- **推荐图注 `<figcaption>`**：摄影四大基础构图实景对比：三分法、引导线、框式构图、对称构图
```text
2行2列高清自然风光摄影教学拼图，4幅不同风景画面各自呈现经典构图法并叠加极细淡白色几何辅助线（无文字）：左上三分法日落海边人物落在右下交叉点、右上引导线笔直木栈道通向远山、左下框式构图拱门框住古建塔楼、右下对称倒影湖面平静山峰；光线通透高级，无文字无水印
```

#### 2. `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/02-aperture-bokeh-compare.webp`（16:9 · 大光圈虚化 vs 小光圈全景深）
- **推荐图注 `<figcaption>`**：光圈景深直观对比：左为大光圈（如 f/1.8）虚化背景，右为小光圈（如 f/11）前后皆清
```text
左右双分屏实拍风摄影教学对比，同一场景同一位拿咖啡杯的模特站在城市霓虹小巷前：左侧大光圈浅景深，人物清晰锐利、背景灯光化作柔和奶油圆形光斑虚化；右侧小光圈大景深，从前景咖啡杯到远处街道建筑全部清晰可见；曝光色彩完全一致，无文字无数字无水印
```

#### 3. `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/03-shutter-speed-compare.webp`（16:9 · 高速快门凝固 vs 慢速快门丝绸水流）
- **推荐图注 `<figcaption>`**：快门速度视觉对比：左为高速快门凝固水滴，右为慢门长曝光拍出丝绸水流
```text
左右双分屏高清风光摄影教学对比，同一个森林山涧瀑布：左侧高速快门，飞溅的每一颗透明水珠都被锐利凝固在空中；右侧慢速快门长曝光，瀑布水流化作柔滑如丝绸般的白色雾带，周围岩石树木保持清晰不变；真实相机质感，无文字无数字无水印
```

#### 4. `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/04-iso-noise-compare.webp`（16:9 · 低 ISO 纯净 vs 高 ISO 彩色噪点）
- **推荐图注 `<figcaption>`**：ISO 感光度画质代价对比：左侧低 ISO 纯净细腻，右侧高 ISO 出现颗粒与彩噪
```text
左右双分屏暗光静物微距摄影放大对比：同一只深色陶瓷茶杯放在昏暗木桌上。左侧画面纯净顺滑、阴影过渡干净细腻；右侧画面明显放大呈现粗糙颗粒感与红绿彩色噪点，暗部细节发脏模糊；真实直观，无文字无数字无水印
```

#### 5. `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/05-three-point-lighting.webp`（16:9 · 三点布光俯视机位示意图）
- **推荐图注 `<figcaption>`**：经典三点布光俯视布局：主光塑造立体感、辅光提亮暗部、轮廓光分离人物与背景
```text
现代影棚教学级3D俯斜等轴测插画，干净柔和深灰米白 studio 地面，中间坐着一位模特模型，前方一台架在三脚架上的相机，四周合理摆放3盏摄影灯并带柔光光线锥体：左前方45度明亮主光灯（最大柔和光束）、右前方较弱冷调辅光灯、后上方勾勒肩发边缘高光的轮廓背光灯；高级专业，无文字无字母无水印
```

#### 6. `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/01-teal-orange-compare.webp`（16:9 · 原片灰片 vs 电影青橙调色对比）
- **推荐图注 `<figcaption>`**：电影级青橙互补色调色前后对比：左为 Log 灰片，右为暗部偏青、肤色/高光偏暖橙
```text
左右双分屏电影剧照摄影对比，同一幅黄昏都市街头人像画面：左侧为低饱和低对比发灰的Log原片质感；右侧完成经典青橙互补色电影调色，天空与暗部阴影偏深邃青蓝、皮肤与路灯高光温润金橙，层次通透高级；绝无文字水印
```

#### 7. `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/02-s-curve-contrast.webp`（16:9 · 平淡对比 vs 胶片 S 曲线对比）
- **推荐图注 `<figcaption>`**：S 曲线明暗反差直观效果：提升画面层次与质感，注意高光与暗部不死白死黑
```text
左右双分屏写实静物摄影对比，同一幅阳光洒在咖啡馆木桌与复古相机的画面：左侧画面灰蒙平淡缺乏黑白层次；右侧增强柔和S曲线反差并微抬暗部保留胶片质感，黑位扎实但不死黑、高光柔和有立体感；无文字无水印
```

#### 8. `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/03-exposure-3in1.webp`（16:9 · 欠曝 / 正常 / 过曝三连对照）
- **推荐图注 `<figcaption>`**：曝光三档对照：左欠曝死黑、中均衡、右过曝死白（直方图分别挤左、居中、挤右）
```text
横排3列高清风景摄影教学对比，同一片海边日落礁石天空：左侧明显欠曝暗沉黑成一片丢失礁石细节；中间正常曝光天空云彩与礁石暗部层次均衡丰富；右侧明显过曝发白天空云层惨白一片死白溢出细节丢失；无文字无数字无水印
```

#### 9. `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/04-white-balance-kelvin.webp`（16:9 · 冷暖色温氛围三连对比）
- **推荐图注 `<figcaption>`**：色温白平衡氛围对比：冷青调、标准中性白、暖黄调
```text
横排3列同一间现代客厅室内摄影对比：左侧明显偏冷青蓝冰冷清晨感；中间准确中性白平衡白墙自然还原真实色彩；右侧明显偏暖金黄温馨黄昏感；家具构图完全一致仅色温不同，无文字无水印
```

#### 10. `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/01-layer-mask-concept.webp`（16:9 · 图层蒙版黑透白不透立体拆解）
- **推荐图注 `<figcaption>`**：图层蒙版非破坏性原理立体拆解：白色显示当前层，黑色透明露出底层
```text
干净现代UI设计教学3D等轴测插画，浅米白背景 #F7F5F0，立体叠放三层半透明悬浮卡片：底层是一片蓝天草地风景图、中层是一只橘猫主体、上方是一张黑底带清晰白色猫剪影轮廓的蒙版片，用柔和投影与虚线表示白色区域显示橘猫、黑色区域隐藏背景露出草地；通透精致，无文字无水印
```

#### 11. `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/02-pixel-vs-vector-zoom.webp`（16:9 · 位图放大马赛克 vs 矢量无限清晰）
- **推荐图注 `<figcaption>`**：位图（PS 像素）与矢量（AI 数学路径）放大细节差异对比
```text
左右双分屏干净设计教育插画，纯浅灰白背景，各自配一个放大镜特写圆弧图形：左侧位图图像放大后边缘变成明显彩色方格锯齿马赛克；右侧矢量图形放大后弧线边缘依然像刀切一样锐利平滑无任何锯齿；红蓝对比高级，无文字无水印
```

#### 12. `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/03-rgb-vs-cmyk.webp`（16:9 · RGB 屏幕发光混色 vs CMYK 印刷油墨减色）
- **推荐图注 `<figcaption>`**：色彩模式核心区别：左为 RGB 发光加色（屏幕/网页），右为 CMYK 油墨减色（印刷）
```text
左右双分屏经典科学设计教育插画，左侧深黑纯底上红绿蓝三个柔和发光圆形叠加中心变纯白（屏幕加色法）；右侧暖白纸张纯底上青品红黄三个印刷水彩感圆形叠加中心变深黑（印刷减色法）；几何精准美观极简，无文字无字母无水印
```

#### 13. `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/04-bezier-pen-tool.webp`（16:9 · 钢笔工具贝塞尔曲线与锚点手柄示意）
- **推荐图注 `<figcaption>`**：钢笔工具核心：锚点定位置，切线手柄长度与角度决定弧线曲率
```text
极简设计教材级扁平矢量插画，干净纯白网格背景，展示一条优雅流畅的深蓝波浪曲线，线上标有3个清晰方形蓝色锚点与对称伸出的灰色切线控制手柄及圆形端点，展现曲线曲率如何由手柄长度和方向控制；干净专业，无文字无水印
```

#### 14. `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/01-pbr-material-spheres.webp`（16:9 · PBR 材质球四要素对比）
- **推荐图注 `<figcaption>`**：PBR 材质球直观对比：粗糙漫反射、镜面金属、拉丝金属与法线贴图凹凸效果
```text
干净3D图形学教学展示，浅灰摄影棚弧形背景，横排4颗完全相同的光滑材质球体：第1颗哑光粗糙灰白石膏（高粗糙度漫反射）、第2颗光滑镜面金属铬球（高金属度低粗糙度）、第3颗拉丝香槟金金属球、第4颗凹凸不平带砖石立体光照阴影的法线贴图石球；写实光线追踪渲染，无文字无水印
```

#### 15. `graphics-shader-webgl-course` → `assets/illustrations/graphics-shader-webgl-course/01-shading-models-spheres.webp`（16:9 · 漫反射/高光/菲涅尔着色对比）
- **推荐图注 `<figcaption>`**：Shader 常用光照分量：漫反射（Lambert）、镜面高光（Blinn-Phong）与菲涅尔边缘光
```text
干净3D渲染教材插画，中性深灰柔光摄影棚背景，横排3颗同光照方向蓝色球体：左球仅柔和明暗过渡的哑光漫反射质感、中球叠加一颗明亮小圆形镜面高光斑点、右球边缘泛起一圈明显冰蓝色菲涅尔轮廓微光；极清晰科技教育风，无文字无水印
```

### Batch D3 · 体态/健身/穿搭/乐器（20 张）

#### 1. `posture-presence-course` → `assets/illustrations/posture-presence-course/01-forward-head-vs-neutral.webp`（16:9 · 圆肩驼背头前倾 vs 正确中立位）
- **推荐图注 `<figcaption>`**：侧身理想体态自检：耳垂-肩峰-股骨大转子-膝中-外踝尽量对齐垂线
```text
医学体态科普级干净扁平矢量插画，浅米白背景 #F7F5F0，左右两位中性成年人简洁剪影侧面像。左侧标柔和淡红竖虚线：明显头部前伸、上背弓起驼背圆肩；右侧标柔和淡绿垂直参考线：耳垂、肩峰、髋关节、膝、踝几乎落在一根垂直铅垂线上，挺拔自然；专业温和无文字无水印
```

#### 2. `posture-presence-course` → `assets/illustrations/posture-presence-course/02-pelvic-tilt-compare.webp`（16:9 · 骨盆前倾 vs 骨盆中立侧面示意）
- **推荐图注 `<figcaption>`**：骨盆前倾与中立位对比（长期久坐/核心弱常见；如有腰痛持续请咨询专业康复医师）
```text
运动康复科普级干净扁平矢量插画，浅米白背景 #F7F5F0，侧面半身对比：左侧明显腰椎过度前凸塌腰、小腹前挺翘臀的骨盆前倾（虚线标前倾角度）；右侧腹部微收、腰背自然生理曲线、骨盆水平中立位置；清晰优雅无暴露无文字无水印
```

#### 3. `posture-presence-course` → `assets/illustrations/posture-presence-course/03-ergonomic-desk-sitting.webp`（16:9 · 正确办公坐姿与屏幕高度）
- **推荐图注 `<figcaption>`**：健康办公坐姿关键点：屏幕上沿齐眼或略低、双肩下沉、肘膝均呈约 90°
```text
现代健康科普扁平插画，浅暖白背景 #F7F5F0，侧面展现一名成年人坐在人体工学椅上标准办公姿势：显示器上沿略低于双眼视线平视微俯、双肩放松不耸肩、手肘90度放扶手、腰背有椅背支撑、膝盖90度双脚平放地面；简洁绿色角标指示合理角度，无文字无水印
```

#### 4. `posture-presence-course` → `assets/illustrations/posture-presence-course/04-walking-stride-posture.webp`（16:9 · 挺拔走姿与仪态摆臂示意）
- **推荐图注 `<figcaption>`**：日常仪态走姿要点：头正目平、放松摆臂、重心平滑前移
```text
优雅简约矢量插画，暖白纯色背景 #F7F5F0，侧面连续3步人体轮廓展示轻盈挺拔的正确行走姿态：目光平视前方、胸腔自然打开、双臂前后放松摆动、后脚蹬地推进、足跟自然过渡到前脚掌；清爽线条，无文字无水印
```

#### 5. `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/01-squat-correct-vs-valgus.webp`（16:9 · 深蹲正面膝内扣 vs 正确发力）
- **推荐图注 `<figcaption>`**：深蹲核心防伤纠错：膝盖顺着脚尖方向外展，避免向内塌陷（膝内扣）
```text
运动解剖科普干净矢量插画，浅米白背景 #F7F5F0，正面双人深蹲底部对比：左侧错误示范双膝明显向内夹拢呈X型（红色虚线警示箭）；右侧正确示范膝盖朝向与脚尖方向一致、臀部稳定坐低、脊柱挺直（绿色平行参考线）；健康专业运动服，无文字无水印
```

#### 6. `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/02-deadlift-spine-neutral.webp`（16:9 · 硬拉弓背风险 vs 脊柱中立位）
- **推荐图注 `<figcaption>`**：硬拉安全红线：杠铃贴腿上行，全程维持脊柱中立严禁弓背硬拉
```text
运动科学科普干净扁平矢量插画，浅米白背景 #F7F5F0，侧面双人杠铃硬拉起始位对比：左侧腰背明显圆弧驼起弓背拉起杠铃且杠铃远离小腿（红虚线）；右侧从后脑勺到骶骨呈一条直线保持脊柱中立、杠铃紧贴小腿、屈髋挺胸（绿直线）；健康阳光风格，无文字无水印
```

#### 7. `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/03-bench-press-scapula.webp`（16:9 · 卧推沉肩收肩胛侧面示意）
- **推荐图注 `<figcaption>`**：卧推保护肩关节：沉肩夹紧肩胛，手肘与躯干保持约 45°–60° 自然夹角
```text
运动科学科普干净插画，浅米白背景 #F7F5F0，斜上方视角展示卧推躺姿：肩膀下沉远离耳朵、两侧肩胛骨主动向脊柱方向夹紧贴牢凳面、手肘与躯干夹角约45至60度微内收而非完全90度外展，脚掌踩实地面；干净健康专业，无文字无水印
```

#### 8. `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/04-barbell-row-posture.webp`（16:9 · 俯身划船肩胛后缩发力示意）
- **推荐图注 `<figcaption>`**：划船动作要点：挺直核心稳住躯干，靠背部带动肩胛后缩而不是甩腰借力
```text
干净运动科普扁平矢量插画，浅米白背景 #F7F5F0，斜侧面展示俯身杠铃划船动作终点：背部平直俯身约45度、手肘沿身体两侧向后上方牵引将杆拉向腹部下沿、肩胛骨充分收紧（淡淡蓝色箭头指示后缩方向）；无文字无水印
```

#### 9. `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/01-core-muscles-anatomy.webp`（16:9 · 核心四大肌群分层解剖插画）
- **推荐图注 `<figcaption>`**：腹部核心肌群分层认知：腹直肌（前侧）、腹斜肌（两侧）、深层天然护腰腹横肌
```text
医学科普级温和干净半透明矢量解剖插画，暖白纯色背景 #F7F5F0，简洁人体躯干正面与侧面用柔和三色区分腹部核心肌层：浅橘红色腹直肌（前侧纵向）、浅蓝绿色腹外斜肌与内斜肌（两侧斜向）、柔和暖黄色深层腹横肌（像天然宽腰带环抱腰腹）；优雅清晰无血腥，无文字无水印
```

#### 10. `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/02-plank-compare.webp`（16:9 · 平板支撑塌腰/撅臀 vs 标准直线）
- **推荐图注 `<figcaption>`**：平板支撑三连自查：避免塌腰与撅臀，头-背-臀-脚跟维持一条稳定直线
```text
运动科普干净矢量插画，浅米白背景 #F7F5F0，上中下3排侧面平板支撑姿势对比：上排错误明显塌腰肚子下垂（红叉）、中排错误屁股高高撅起呈三角形（红叉）、下排标准从头顶到脚跟拉一条平直绿色参考线且手肘正位于肩正下方（绿勾）；无文字无水印
```

#### 11. `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/03-deadbug-exercise.webp`（16:9 · 死虫式核心稳定动作分解）
- **推荐图注 `<figcaption>`**：护腰核心王牌动作「死虫式」：下背紧贴地面，对侧手脚慢放慢收
```text
运动康复科普干净插画，浅米白背景 #F7F5F0，仰卧瑜伽垫上做死虫式动作：下背部紧贴地面不留空隙，对侧右手向头顶后上方伸直、同时对侧左腿缓慢向前下方伸展悬空，另一组手脚保持90度屈曲垂直稳定，简洁箭头示缓慢控制方向；无文字无水印
```

#### 12. `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/01-high-waist-proportion.webp`（16:9 · 高腰线视觉黄金比例前后对比）
- **推荐图注 `<figcaption>`**：显高黄金法则：提升腰线位置（三七分/四六分）比盲目堆叠配饰更有效
```text
高级时尚手绘插画风，干净暖白纯色背景 #F7F5F0，左右站立同一身材比例成年人对比：左侧穿宽松长款上衣盖过臀部显得五五分比例略矮；右侧将简洁合身上衣扎进高腰直筒裤并系细腰带、露出一点脚踝，清晰虚线标示腿长视觉提升效果；高级莫兰迪低饱和配色，无文字无水印
```

#### 13. `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/02-capsule-wardrobe-flatlay.webp`（16:9 · 基础款胶囊衣橱色盘平铺）
- **推荐图注 `<figcaption>`**：胶囊衣橱基础配色思路：80% 中性低饱和基础色保证任意两件都能搭
```text
高级极简杂志风衣物平铺摄影插画，浅暖米白背景，整齐摆放一套可相互百搭的黑白灰藏青米驼大地色系基础款胶囊衣橱：白衬衫、黑针织衫、浅灰卫衣、卡其风衣、藏青西装外套、深蓝直筒牛仔裤、米白阔腿裤、白板鞋与棕色乐福鞋；柔和自然影棚光，无文字无水印
```

#### 14. `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/03-warm-cool-undertone.webp`（16:9 · 冷暖肤色配色盘对比）
- **推荐图注 `<figcaption>`**：四季冷暖配色参考：暖调配米驼棕金更柔和，冷调配白灰蓝银更显利落
```text
时尚美学科普干净扁平插画，浅灰白背景，左右对比两组色卡圆盘搭配简约人像色块：左侧暖肤色搭配柔和米白、驼色、焦糖棕、橄榄绿与金色饰品显得温暖和谐；右侧冷肤色搭配纯净雪白、雾霾蓝、冷灰、酒红与银色饰品显得干净通透；高级简约，无文字无水印
```

#### 15. `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/01-guitar-anatomy.webp`（16:9 · 民谣木吉他结构部位实物插画）
- **推荐图注 `<figcaption>`**：民谣木吉他主要结构认知：琴头、弦钮、品丝、音孔、琴码与琴箱
```text
乐器百科级写实3D插画，干净暖白纯色背景 #F7F5F0，完整斜立展示一把原木色D型民谣木吉他全景，琴头、弦钮、琴枕、指板、品丝、音孔、玫瑰木面板护板、琴码、固弦锥细节清晰锐利无多余琴弦，方便后期标注部位；高端温暖光影，无文字无数字无水印
```

#### 16. `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/02-guitar-thumb-posture.webp`（16:9 · 吉他左手大拇指后置 vs 扣颈对比）
- **推荐图注 `<figcaption>`**：吉他左手按弦要点：指尖垂直立起靠近品丝，掌心留空避免闷住相邻琴弦
```text
清晰教学特写插画，暖白纯色背景 #F7F5F0，左右双分屏特写左手握吉他琴颈按弦手型：左侧正确古典/标准手型，指尖垂直立起按弦、掌心留出空隙、大拇指自然抵在琴颈背面正中；右侧错误手型手指躺平倒指触碰邻弦、虎口紧死贴住琴颈；清晰写实手指结构准确（严格五指正常），无文字无水印
```

#### 17. `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/03-guitar-sitting-angle.webp`（16:9 · 坐姿抱琴角度侧面示意）
- **推荐图注 `<figcaption>`**：坐姿抱琴基础姿势：琴颈微抬不低垂、双肩放松不耸起
```text
温和简约音乐教学扁平插画，浅米白背景 #F7F5F0，正面微侧展示成年人坐姿自然抱持民谣吉他：琴箱凹腰稳定架在右大腿、琴颈略微向上倾斜约15至20度、右小臂自然搭在琴箱棱边放松垂下、双肩水平不歪斜耸肩；干净美观，无文字无水印
```

#### 18. `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/01-piano-hand-shape.webp`（16:9 · 钢琴自然弧形手型 vs 折指塌腕）
- **推荐图注 `<figcaption>`**：钢琴正确手型：像轻握一颗小球，掌关节支起、手腕放松平稳不塌陷不折指
```text
精致音乐教育写实侧面特写插画，浅暖白背景 #F7F5F0，左右对比一只右手放在干净黑白钢琴键盘上：左侧标准自然握球弧形手型，手腕与前臂基本平齐、掌关节稳固隆起、五指圆润自然触键（旁边虚线半透明小圆球辅助理解）；右侧错误手腕大幅塌下低过键盘、第一指节向内折陷扁平；手指解剖准确五指正常，无文字无水印
```

#### 19. `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/02-piano-bench-posture.webp`（16:9 · 钢琴坐姿距离与肘部高度侧面）
- **推荐图注 `<figcaption>`**：钢琴坐姿基准：坐凳前半 1/3、肘部约与白键齐平、重心稳落双脚
```text
优雅现代音乐教学扁平插画，浅米白背景 #F7F5F0，侧面展现钢琴演奏者坐在琴凳前半部分三分之一处：挺直腰背微前倾、上臂自然垂落、前臂与琴键基本处于同一水平面、双脚稳稳平踩地面（或右脚轻置延音踏板旁）；简洁绿色水平参考虚线，无文字无水印
```

#### 20. `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/03-piano-keys-octave.webp`（16:9 · 钢琴标准黑白键循环分组俯视）
- **推荐图注 `<figcaption>`**：钢琴键盘排列口诀：「两黑三黑」循环往复（两黑左边第一个白键就是 Do/C）
```text
极简高精准平面插画，纯白背景，俯视视角横向完整展示两个八度的现代钢琴黑白键：严格按照2个黑键一组、3个黑键一组的正确钢琴键盘规律循环排列（绝不错排黑键数量），白键整齐光洁带轻微自然立体投影，极简高端，无文字无字母无水印
```


---

## 七、分批交付与入库验收清单

### 7.1 建议执行批次
- **Batch D1（优先第 1 周）**：制造/安全/急救 25 张（模具 5 + 五金 4 + CNC 4 + 强电安全 4 + 电子 4 + 急救 4）——**最难用文字形容且价值最高**；
- **Batch D2（优先第 2 周）**：摄影/调色/PS/3D 15 张（摄影 5 + 达芬奇 4 + PS 4 + Blender/Shader 2）；
- **Batch D3（优先第 3 周）**：体态/健身/腹肌/穿搭/吉他/钢琴 20 张；
- **Batch D4**：其余 P0 课程剩余 90 张（`autocad-solidworks`、`drone-uav`、`robotics`、`plc`、`adas`、`ai-illustrator/pr/ae/jianying`、`livestreaming`、`ai-video`/`consistency`/`diffusion`/`comfyui`、`opengl-es`、`sports-science`/`running`/`jump-rope`/`dance`/`vocal`/`practical-english`）；
- **Batch D5**：P1 精选概念图（重点先做 `computer-basics-first-mile` 接口全家福、`ui-ux-design`、`domestic/cross-border-ecommerce`、`embedded`/`iot`/`semiconductor`、4 门棋牌无字桌面方位图）。

### 7.2 工程接入步骤（等你把图片放好后，由我或 DeepSeek 执行）
1. 为 `scripts/hobby_book_builder.py` 新增 `![alt](src)` → `<figure class="lesson-fig"><img src="..." alt="..." loading="lazy" decoding="async"><figcaption>alt</figcaption></figure>` 解析逻辑（注意放进 `stash(...)` 保护不被后续 `html.escape` 转义，并只放行相对路径/白名单扩展名，保持零外链！）；
2. 在模板 CSS 新增护眼夜间适配：
   ```css
   .lesson-fig { margin: 18px 0; text-align: center; }
   .lesson-fig img { max-width: 100%; height: auto; border-radius: 10px; border: 1px solid var(--border); }
   .lesson-fig figcaption { font-size: 13px; color: var(--muted); margin-top: 6px; }
   html[data-theme="dark"] .lesson-fig img { filter: brightness(0.86) contrast(1.04); border-color: rgba(255,255,255,0.12); }
   ```
3. 将已验收的豆包图批量转 WebP（可选，建议压至 ≤180 KB/张），按相对路径 `../../assets/illustrations/<slug>/<file>.webp` 插入对应 `book.md` 课程段落；
4. 重建对应课程 HTML 与 `build_catalog.py`，确认离线打开无裂图、无外链、暗色不刺眼。

### 7.3 每张图肉眼验收 5 项硬指标
1. **零乱码**：无鬼画符汉字、无错拼英文、无无意义数字与水印；
2. **结构/解剖正确**：手部严格五指无多指融合；钢琴「两黑三黑」排列正确；吉他无多余琴弦；
3. **安全合规正确**：旋转机床必须**不戴手套 + 戴护目镜**；强电无裸手碰裸线/火花炸裂错示范；急救姿态温和准确且配非诊疗图注；
4. **无误导权威性**：未拿豆包图冒充精确强电接线图、精确电路图、精确字牌/麻将文字牌面或真实软件截图；
5. **风格与体积**：浅色干净不花哨、暗色模式下降低亮度仍清晰、`≤ 180 KB`（WebP）/ `≤ 500 KB`（PNG）。


<!-- ZTJH_D4_APPENDED -->
### Batch D4 全部 90 张已补齐（150/150 达成 100%）

剩余 **90 张** 精编提示词已完整写入独立可复制文件：[`docs/doubao-prompts-batch-d4-all90.md`](doubao-prompts-batch-d4-all90.md)，覆盖全部 36 门仍有余量的 P0 课程（`electrician-strong-current-course` 与 `electronics-circuits-foundation` 已在 Batch D1 满额）：
- **Batch D4-A · 制造/硬件/CAD/机器人**：19 张
- **Batch D4-B · AI图像视频/Adobe/剪映/直播**：33 张
- **Batch D4-C · 3D/Shader/OpenGL**：10 张
- **Batch D4-D · 急救/运动/艺术/英语**：28 张
