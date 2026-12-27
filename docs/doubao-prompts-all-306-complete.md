# ZeroToJobHub 全站豆包生图提示词总全集（306 / 306 张 · 100% 一次性覆盖）

> **覆盖总账**（与 [`docs/all-courses-doubao-images-manifest-2026-12-27.csv`](all-courses-doubao-images-manifest-2026-12-27.csv) 逐门校验 **0 误差、0 重复**）：
> - **`P0_豆包必配图`**：38 门 / **150 张**（编号 `#001–#150`，对应 Batch D1–D4）
> - **`P1_建议概念插画`**：51 门 / **107 张**（编号 `#151–#257`）
> - **`P2_少量概念图+SVG为主`**：49 门 / **49 张**（编号 `#258–#306`）
> - **`P3_纯代码或SVG优先`**：37 门 / **0 张**（纯代码/SQL/编译器/API/协议，用高亮代码与内联 SVG 更准确，不浪费生图额度）
> - **全站总计**：**177 门课程**（原 306 张 `#001–#306` 保持不变；新增 **普拉提 + 爬山徒步** 10 张 `#307–#316` 见 [`docs/doubao-prompts-pilates-hiking-10.md`](doubao-prompts-pilates-hiking-10.md)，合计 **316 张**）。

---

## 复制给豆包的总控开场指令（上传本文件后粘贴发送）

```text
我已上传 ZeroToJobHub 全站豆包生图总清单 doubao-prompts-all-306-complete.md，共 306 张编号 #001 到 #306。
请你严格按编号顺序执行生成，并遵守以下全局铁律：
1. 比例统一 16:9（横版高清）；
2. 风格统一为现代工业/医学/设计/科技教材级插画，干净暖米白纯色背景 #F7F5F0（暗光/夜景对比图例外）；
3. 图内严禁出现任何中文、英文字母、数字、乱码、水印、Logo 或签名（中文说明我会放在网页 HTML 图注里）；
4. 安全与准确红线：人体手部严格五指正常无畸形；钢琴严格「两黑三黑」循环；旋转机床严禁戴手套；强电不画危险带电火花；无人机室内调试必须拆桨；麻将/字牌/扑克严禁画易错文字和点数，只画纯色牌背；金融不画保本暴富符号；医疗不画血腥创伤。
5. 鉴于单轮最多出图数量有限，请你每次连续生成你单轮上限张数（如 4–6 张），每张上方标出对应编号与目标路径（例如 #001 -> assets/illustrations/...）；本轮结束时汇报「已完成至 #XXX，下一轮从 #XXX 开始」，我回复「继续」后你就无缝接着往下画，直到 #306 全部完成。
现在请从 #001 开始生成第一批！
```

**通用负面词（豆包「不希望出现」栏粘贴）**：
```text
文字，中文字，英文字母，数字，乱码，水印，Logo，签名，多余手指，畸形手，反关节，血腥伤口，模糊低清，杂乱背景，过饱和霓虹色，卡通幼稚风，强电火花触电错误示范，旋转机床戴手套，赌博筹码，钞票，币圈暴富符号
```

---

## Batch D1 · 制造/安全/急救（25 张）

#### #001 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/01-injection-mold-cutaway.webp`（16:9 · 注塑模具三维剖面结构）
- **HTML 图注 `<figcaption>`**：注塑模具剖面示意图：定动模、浇注系统、顶出机构、导柱导套与冷却水路布局
```text
现代工业教材级三维等轴测剖面插画，展示一套完整的两板式注塑模具打开状态：定模、动模、型腔、主流道、分流道、浇口、顶针板、导柱导套、蓝色冷却水路管道清晰分色；干净暖米白纯色背景 #F7F5F0，柔和摄影棚级全局光照，金属钢材质真实细腻，高清晰度，无文字无字母无数字无水印无Logo，方便后期配图注
```

#### #002 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/02-slider-lifter-undercut.webp`（16:9 · 滑块与斜顶倒扣脱模对比）
- **HTML 图注 `<figcaption>`**：倒扣脱模二件套对比：左为侧向滑块（外倒扣），右为斜顶（内倒扣）
```text
左右双分屏工业教学插画，纯干净浅米白背景 #F7F5F0。左侧展示塑料外壳外侧倒扣卡位由斜导柱带动金属滑块向外侧退出的机械动作与箭头；右侧展示内部倒扣卡钩由倾斜顶出的斜顶杆向内侧斜退的机械动作与箭头；金属银灰与塑料浅蓝强对比，线条锐利，教材级3D渲染，画面内无任何文字无数字无乱码
```

#### #003 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/03-injection-defects-grid.webp`（16:9 · 注塑 6 大常见缺陷微距对照）
- **HTML 图注 `<figcaption>`**：注塑 6 大外观缺陷微距识别（从左到右、从上到下）：缩水、飞边、熔接痕、烧焦、银纹、缺胶
```text
3列2行整齐排列的微距摄影风教学对比图，浅灰干净背景，6个相同的哑光浅灰注塑塑料平板样件分别清晰展示6种典型外观缺陷：左上表面凹陷缩水、中上边缘薄溢料飞边、右上两股料流交汇处细微熔接痕、左下末端边缘轻微发黑烧焦、中下表面放射状银白色气泡纹银纹、右下角落未填满缺胶短射；极高细节微距光影，无文字无标签无水印
```

#### #004 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/04-stamping-die-sheetmetal.webp`（16:9 · 冲压模具冲裁过程示意）
- **HTML 图注 `<figcaption>`**：冲压模冲裁三步过程：压料 → 剪切分离 → 成品/废料排出
```text
干净工业教学3D剖面插画，浅米白纯色背景 #F7F5F0，从左到右三连帧展示金属薄板冲压落料过程：接触压料、上模冲头下压剪切并产生轻微塌角与光亮带、穿透分离掉落成品片与废料边；清晰标注颜色区分上模凸模、下模凹模、压料板、铜色金属板带，无文字无数字无水印
```

#### #005 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/05-diecasting-process.webp`（16:9 · 压铸模具与铝合金压铸件）
- **HTML 图注 `<figcaption>`**：压铸成型过程示意及脱模后的典型铝合金散热壳毛坯（含料柄与渣包）
```text
干净现代工业科普3D插画，暖白背景 #F7F5F0，左侧展示冷室压铸机压射室将银亮液态金属高速推入精密钢模腔的剖面示意，右侧展示脱模后带浇口与溢流渣包的精密铝合金电机散热壳压铸件，真实金属反光质感，无文字无数字无Logo
```

#### #006 · `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/01-screw-heads-catalog.webp`（16:9 · 常见螺丝头型实物全家福）
- **HTML 图注 `<figcaption>`**：常用紧固件头型识别：外六角、内六角圆柱、盘头、沉头、法兰防松、紧定与自攻丝
```text
干净电商工业百科微距静物排版，浅灰白纯色背景，整齐2行4列摆放8种不锈钢金属螺丝特写并带统一柔和阴影：内六角圆柱头、外六角螺栓、盘头十字、沉头十字、圆头内六角、法兰面带齿六角、紧定无头机米螺丝、自攻燕尾丝；金属螺纹锐利真实，俯斜45度视角，无文字无数字无水印
```

#### #007 · `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/02-locking-methods-compare.webp`（16:9 · 五金防松 4 种方案对比）
- **HTML 图注 `<figcaption>`**：4 种典型螺纹防松方案：弹簧垫圈、尼龙防松螺母、双螺母对顶、开口销槽螺母
```text
2行2列干净工业教学3D特写图，浅米白背景 #F7F5F0，分别展示4种螺栓螺母防松结构局部剖面：左上开口弹簧垫圈弹性顶紧、右上尼龙嵌件锁紧螺母蓝色尼龙圈咬合螺纹、左下双螺母对顶锁定、右下开口销穿过带槽螺母与螺栓孔；金属材质细腻，高对比，无文字无标签
```

#### #008 · `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/03-surface-finish-swatches.webp`（16:9 · 金属表面处理质感对比板）
- **HTML 图注 `<figcaption>`**：8 种金属表面处理实物色板：拉丝、本色阳极、黑硬质氧化、镀锌、镀镍、发黑、达克罗、喷粉
```text
整齐2行4列排列的8块相同圆角方形金属样板微距静物摄影，浅暖白背景，分别展现真实表面处理光泽与色彩差异：本色拉丝不锈钢、哑光银色喷砂阳极氧化铝、深黑硬质阳极氧化、亮蓝白镀锌、镜面亮镍、发黑发蓝钢、灰色磨砂达克罗、橙色哑光静电喷粉；光影一致清晰，无文字无水印
```

#### #009 · `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/04-sheetmetal-bending-kfactor.webp`（16:9 · 钣金折弯展开与内圆角示意）
- **HTML 图注 `<figcaption>`**：钣金折弯原理示意：平板展开 → 90°折弯（放大处标示内压外拉与中性层概念）
```text
干净工业教学3D插画，纯浅米白背景 #F7F5F0，左侧展示一块平整展开的铝合金钣金平板带浅色折弯参考虚线，中间绿色箭头过渡，右侧展示折成90度L型后的钣金件，局部放大圆圈显示内侧受压、外侧受拉以及中间中性层虚线，几何精准清爽，无文字无数字无水印
```

#### #010 · `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/01-cnc-3axis-vs-5axis.webp`（16:9 · 三轴 vs 五轴 CNC 加工对比）
- **HTML 图注 `<figcaption>`**：三轴 CNC 与五轴联动 CNC 对比：左为直线三轴，右为带双旋转轴复杂曲面叶轮加工
```text
左右双分屏工业3D教学插画，暖白纯色背景 #F7F5F0。左侧展示立式三轴CNC主轴垂直向下铣削简单铝块模具（箭头示X/Y/Z直线方向）；右侧展示摇篮式五轴联动CNC工作台多角度倾斜摆动、球头刀垂直加工复杂叶轮曲面（加弧形旋转箭头）；现代银白机床质感，干净无文字无数字
```

#### #011 · `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/02-dfm-internal-corner.webp`（16:9 · DFM 常见设计坑：直角内腔 vs 圆角避让）
- **HTML 图注 `<figcaption>`**：CNC 必懂 DFM 避坑：左为尖内角铣刀够不到（需线切割/EDM或清角），右为合理内圆角
```text
左右对比工业教学3D俯斜插画，浅米白背景 #F7F5F0。左侧红色细边框表示错误设计：圆柱形铣刀铣削铝块矩形深腔，刀具无法到达尖锐90度内直角导致红色阴影残留报错；右侧绿色细边框表示正确设计：矩形内腔四个内角留有平滑圆角R且刀径与圆角匹配，一次流畅切削干净；清晰直观，无文字无数字
```

#### #012 · `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/03-3dprint-fdm-sla-sls.webp`（16:9 · 3D 打印 FDM/SLA/SLS 表面纹理对比）
- **HTML 图注 `<figcaption>`**：三大增材制造表面质感对比（左到右）：FDM 明显层纹、SLA 光滑高精树脂、SLS 尼龙细磨砂
```text
3列横排干净微距对比摄影，浅灰白纯色背景，3个完全相同的几何齿轮模型并排特写展示真实增材工艺表面质感差异：左为FDM熔融沉积有明显水平层纹的黑色塑料件、中为SLA光固化极其光滑半透树脂件、右为SLS尼龙粉烧结均匀细磨砂灰白件；光影锐利细节逼真，无文字无水印
```

#### #013 · `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/04-cnc-ppe-safety-compare.webp`（16:9 · 旋转机床劳保红线对比）
- **HTML 图注 `<figcaption>`**：旋转机床生命安全红线：严禁戴手套/散长发操作；必须戴护目镜、扎紧袖口与头发
```text
左右双分屏扁平矢量安全教育插画，干净纯白背景。左侧柔和红色警示底框：工人错误戴着棉纱手套伸手靠近正在旋转的钻床/车床卡盘，长发松散未束起，明显红叉符号；右侧柔和绿色安全底框：工人规范佩戴透明防飞溅护目镜、袖口扣紧、短发/长发盘入工作帽、**赤手不戴手套**安全站立操作；无文字无乱码
```

#### #014 · `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/01-loto-lockout-tagout.webp`（16:9 · LOTO 挂牌上锁实操场景）
- **HTML 图注 `<figcaption>`**：强电作业保命铁律：断电后执行 LOTO（上锁挂牌），钥匙随身保管严禁他人误合闸
```text
现代安全教育写实插画，明亮整洁工业车间背景，特写电工规范断电后在配电箱主断路器手柄上安装红色塑料断路器锁扣、扣上黄色安全挂锁并悬挂醒目红白警示吊牌（牌面留白不写乱码文字），电工佩戴绝缘安全帽与防护眼镜；光线干净专业，无文字无乱码无水印
```

#### #015 · `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/02-insulated-tools-ppe.webp`（16:9 · 强电绝缘工具与劳保识别）
- **HTML 图注 `<figcaption>`**：常用强电绝缘工具与个人防护装备（PPE）识别清单（无特种作业操作证严禁带电作业）
```text
干净工业教材级静物俯拍插画，暖白纯色背景 #F7F5F0，整齐摆放标准红黄双色VDE绝缘电工工具套装：绝缘斜口钳、绝缘尖嘴钳、绝缘螺丝刀组、高压验电笔、黄色绝缘手套、绝缘安全帽与电工绝缘鞋；每件清晰独立柔和阴影，绝对不要生成模糊文字数字，无水印
```

#### #016 · `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/03-multimeter-clamp-holding.webp`（16:9 · 万用表与钳形表安全握持对比）
- **HTML 图注 `<figcaption>`**：钳形电流表正确用法：只夹单根导线测电流（夹多根线磁场抵消读数不准）
```text
左右双分屏写实教学插画，干净浅灰白背景。左侧展示正确佩戴护具使用钳形电流表张开钳口仅夹住**单根**彩色绝缘火线测量交流电流（其余线分开）；右侧展示错误把整束多根线一起夹进钳口并打醒目红色叉号；清晰直观，绝对不要画出具体错误电压数字或复杂电路图，无文字无水印
```

#### #017 · `electrician-strong-current-course` → `assets/illustrations/electrician-strong-current-course/04-distribution-box-appearance.webp`（16:9 · 标准工业配电柜外观分区）
- **HTML 图注 `<figcaption>`**：整洁工业控制柜分区外观认知：上层空开保护、中层控制接触器、下层端子排与规范走线槽
```text
现代工业教学插画，干净浅米白背景 #F7F5F0，展示一只规整打开柜门的现代电气控制柜外观（概念分区而非接线图）：上方整齐成排白色小型断路器、中间蓝色/灰色交流接触器与热继电器、下方整齐排列带颜色区分的铜排与接线端子排、左右规整灰色线槽束线，整体整洁安全；无文字无具体端子号无乱码
```

#### #018 · `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/01-components-lineup.webp`（16:9 · 低压电子常用元器件实物全家福）
- **HTML 图注 `<figcaption>`**：电子电路基础元器件识别全家福（具体型号参数请以丝印与官方 Datasheet 为准）
```text
干净科普微距静物摄影风，纯白背景，2行5列整齐排列10种经典电子直插与贴片元器件实物特写：色环电阻、电解电容、瓷片电容、发光二极管LED、整流二极管、三极管TO-92、MOS管TO-220、色环电感、石英晶振、轻触按键开关；色彩还原真实清晰，无文字无水印
```

#### #019 · `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/02-breadboard-layout-concept.webp`（16:9 · 面包板插接实物概念俯视图）
- **HTML 图注 `<figcaption>`**：面包板内部连通规律示意：两侧供电轨横向通，中间每列 5 孔竖向通（隔开中间凹槽）
```text
干净教学3D俯斜插画，浅米白纯色背景 #F7F5F0，展示一块标准白色实验面包板，上方插有一颗黑色MCU开发小板、几颗彩色LED和色环电阻、红黑蓝黄规范弯折的跳线连接电源轨，用半透明浅绿发光高亮条直观表示上下电源轨横向连通、中间插孔竖向5孔连通；无文字无数字无水印
```

#### #020 · `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/03-solder-joints-compare.webp`（16:9 · 焊点好坏微距对比图）
- **HTML 图注 `<figcaption>`**：PCB 焊接质量微距识别：饱满凹面火山锥为佳，警惕堆锡成球、灰暗虚焊与相邻连锡
```text
2行2列高倍微距摄影风教学对比，浅灰干净背景，展示PCB电路板焊盘与金属引脚的4种典型焊接质量：左上饱满光亮呈火山锥形的完美焊点（柔和绿色勾号）；右上焊锡过多鼓成圆球状的球形焊点（红叉）；左下灰暗粗糙有裂缝的冷焊虚焊（红叉）；右下两个相邻焊盘连锡短路桥接（红叉）；极高写实微距细节，无文字无水印
```

#### #021 · `electronics-circuits-foundation` → `assets/illustrations/electronics-circuits-foundation/04-soldering-safe-posture.webp`（16:9 · 桌面电烙铁安全焊接姿势）
- **HTML 图注 `<figcaption>`**：低压电子焊接安全规范：防静电垫、抽烟通风、握隔热手柄、戴护目镜防炸锡
```text
明亮干净扁平写实教学插画，纯浅米白背景 #F7F5F0，工作台上放着防静电绿垫、恒温焊台、海绵支架、桌面抽烟风扇，手握黑色隔热防烫手柄呈握笔姿势焊接PCB，佩戴透明护目镜，鼻口远离上升的淡淡白色助焊烟雾；整洁安全，无文字无水印
```

#### #022 · `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/01-cpr-posture-side.webp`（16:9 · CPR 胸外按压姿势侧面示意）
- **HTML 图注 `<figcaption>`**：CPR 胸外按压姿势科普示意（非医疗诊断/请参加红十字会或医院持证线下实操培训）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，侧面视角展示模拟人平躺在坚硬地面上，施救者双膝跪在胸廓一侧、双臂完全伸直垂直地面、肩膀正对双手掌根位于两乳头连线中点胸骨下半段，垂直向下按压方向配简洁蓝箭头；专业温和卫生教育风，无文字无数字无血腥
```

#### #023 · `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/02-aed-pad-placement.webp`（16:9 · AED 电极片粘贴位置示意）
- **HTML 图注 `<figcaption>`**：成人 AED 电极片标准粘贴位置科普（请按设备语音提示与现场持证人员指导操作）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，正面平视展示简洁中性人体上半身轮廓与两片浅色AED电极片标准粘贴位置：一片在右侧锁骨下方右胸上部、另一片在左侧乳头外下方腋中线处，连接线连向旁侧绿色简约AED设备外壳；清晰温和无暴露无血腥无文字无乱码
```

#### #024 · `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/03-heimlich-standing.webp`（16:9 · 成人海姆立克站位与手势）
- **HTML 图注 `<figcaption>`**：清醒成人海姆立克急救法站位与冲击方向科普（若出现急性危症立即拨打 120）
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，侧面视角展示施救者站在清醒气道梗阻患者身后呈弓步站稳、双臂环抱腰部，一手握拳拇指侧朝内顶在肚脐上方两横指与胸骨下端之间，另一手包住拳头向上向内快速冲击（简洁弧形箭头）；温和清晰，无文字无水印
```

#### #025 · `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/04-sleep-environment.webp`（16:9 · 科学睡眠环境要素插画）
- **HTML 图注 `<figcaption>`**：科学睡眠环境要素：黑暗、安静、凉爽通风、减少睡前蓝光并维持颈椎自然中立
```text
温馨现代扁平科普插画，柔和低饱和浅蓝夜间色调，展现理想卧室睡眠环境：遮光窗帘隔绝外光、手机充电远离床头放在桌面、柔和暖色低亮度夜灯、通风适度、人体侧卧脊柱自然中立贴合枕头曲线；干净治愈系，无文字无水印
```

## Batch D2 · 摄影/调色/设计/3D（15 张）

#### #026 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/01-composition-grid-4in1.webp`（16:9 · 构图四法实景对比图）
- **HTML 图注 `<figcaption>`**：摄影四大基础构图实景对比：三分法、引导线、框式构图、对称构图
```text
2行2列高清自然风光摄影教学拼图，4幅不同风景画面各自呈现经典构图法并叠加极细淡白色几何辅助线（无文字）：左上三分法日落海边人物落在右下交叉点、右上引导线笔直木栈道通向远山、左下框式构图拱门框住古建塔楼、右下对称倒影湖面平静山峰；光线通透高级，无文字无水印
```

#### #027 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/02-aperture-bokeh-compare.webp`（16:9 · 大光圈虚化 vs 小光圈全景深）
- **HTML 图注 `<figcaption>`**：光圈景深直观对比：左为大光圈（如 f/1.8）虚化背景，右为小光圈（如 f/11）前后皆清
```text
左右双分屏实拍风摄影教学对比，同一场景同一位拿咖啡杯的模特站在城市霓虹小巷前：左侧大光圈浅景深，人物清晰锐利、背景灯光化作柔和奶油圆形光斑虚化；右侧小光圈大景深，从前景咖啡杯到远处街道建筑全部清晰可见；曝光色彩完全一致，无文字无数字无水印
```

#### #028 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/03-shutter-speed-compare.webp`（16:9 · 高速快门凝固 vs 慢速快门丝绸水流）
- **HTML 图注 `<figcaption>`**：快门速度视觉对比：左为高速快门凝固水滴，右为慢门长曝光拍出丝绸水流
```text
左右双分屏高清风光摄影教学对比，同一个森林山涧瀑布：左侧高速快门，飞溅的每一颗透明水珠都被锐利凝固在空中；右侧慢速快门长曝光，瀑布水流化作柔滑如丝绸般的白色雾带，周围岩石树木保持清晰不变；真实相机质感，无文字无数字无水印
```

#### #029 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/04-iso-noise-compare.webp`（16:9 · 低 ISO 纯净 vs 高 ISO 彩色噪点）
- **HTML 图注 `<figcaption>`**：ISO 感光度画质代价对比：左侧低 ISO 纯净细腻，右侧高 ISO 出现颗粒与彩噪
```text
左右双分屏暗光静物微距摄影放大对比：同一只深色陶瓷茶杯放在昏暗木桌上。左侧画面纯净顺滑、阴影过渡干净细腻；右侧画面明显放大呈现粗糙颗粒感与红绿彩色噪点，暗部细节发脏模糊；真实直观，无文字无数字无水印
```

#### #030 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/05-three-point-lighting.webp`（16:9 · 三点布光俯视机位示意图）
- **HTML 图注 `<figcaption>`**：经典三点布光俯视布局：主光塑造立体感、辅光提亮暗部、轮廓光分离人物与背景
```text
现代影棚教学级3D俯斜等轴测插画，干净柔和深灰米白 studio 地面，中间坐着一位模特模型，前方一台架在三脚架上的相机，四周合理摆放3盏摄影灯并带柔光光线锥体：左前方45度明亮主光灯（最大柔和光束）、右前方较弱冷调辅光灯、后上方勾勒肩发边缘高光的轮廓背光灯；高级专业，无文字无字母无水印
```

#### #031 · `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/01-teal-orange-compare.webp`（16:9 · 原片灰片 vs 电影青橙调色对比）
- **HTML 图注 `<figcaption>`**：电影级青橙互补色调色前后对比：左为 Log 灰片，右为暗部偏青、肤色/高光偏暖橙
```text
左右双分屏电影剧照摄影对比，同一幅黄昏都市街头人像画面：左侧为低饱和低对比发灰的Log原片质感；右侧完成经典青橙互补色电影调色，天空与暗部阴影偏深邃青蓝、皮肤与路灯高光温润金橙，层次通透高级；绝无文字水印
```

#### #032 · `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/02-s-curve-contrast.webp`（16:9 · 平淡对比 vs 胶片 S 曲线对比）
- **HTML 图注 `<figcaption>`**：S 曲线明暗反差直观效果：提升画面层次与质感，注意高光与暗部不死白死黑
```text
左右双分屏写实静物摄影对比，同一幅阳光洒在咖啡馆木桌与复古相机的画面：左侧画面灰蒙平淡缺乏黑白层次；右侧增强柔和S曲线反差并微抬暗部保留胶片质感，黑位扎实但不死黑、高光柔和有立体感；无文字无水印
```

#### #033 · `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/03-exposure-3in1.webp`（16:9 · 欠曝 / 正常 / 过曝三连对照）
- **HTML 图注 `<figcaption>`**：曝光三档对照：左欠曝死黑、中均衡、右过曝死白（直方图分别挤左、居中、挤右）
```text
横排3列高清风景摄影教学对比，同一片海边日落礁石天空：左侧明显欠曝暗沉黑成一片丢失礁石细节；中间正常曝光天空云彩与礁石暗部层次均衡丰富；右侧明显过曝发白天空云层惨白一片死白溢出细节丢失；无文字无数字无水印
```

#### #034 · `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/04-white-balance-kelvin.webp`（16:9 · 冷暖色温氛围三连对比）
- **HTML 图注 `<figcaption>`**：色温白平衡氛围对比：冷青调、标准中性白、暖黄调
```text
横排3列同一间现代客厅室内摄影对比：左侧明显偏冷青蓝冰冷清晨感；中间准确中性白平衡白墙自然还原真实色彩；右侧明显偏暖金黄温馨黄昏感；家具构图完全一致仅色温不同，无文字无水印
```

#### #035 · `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/01-layer-mask-concept.webp`（16:9 · 图层蒙版黑透白不透立体拆解）
- **HTML 图注 `<figcaption>`**：图层蒙版非破坏性原理立体拆解：白色显示当前层，黑色透明露出底层
```text
干净现代UI设计教学3D等轴测插画，浅米白背景 #F7F5F0，立体叠放三层半透明悬浮卡片：底层是一片蓝天草地风景图、中层是一只橘猫主体、上方是一张黑底带清晰白色猫剪影轮廓的蒙版片，用柔和投影与虚线表示白色区域显示橘猫、黑色区域隐藏背景露出草地；通透精致，无文字无水印
```

#### #036 · `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/02-pixel-vs-vector-zoom.webp`（16:9 · 位图放大马赛克 vs 矢量无限清晰）
- **HTML 图注 `<figcaption>`**：位图（PS 像素）与矢量（AI 数学路径）放大细节差异对比
```text
左右双分屏干净设计教育插画，纯浅灰白背景，各自配一个放大镜特写圆弧图形：左侧位图图像放大后边缘变成明显彩色方格锯齿马赛克；右侧矢量图形放大后弧线边缘依然像刀切一样锐利平滑无任何锯齿；红蓝对比高级，无文字无水印
```

#### #037 · `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/03-rgb-vs-cmyk.webp`（16:9 · RGB 屏幕发光混色 vs CMYK 印刷油墨减色）
- **HTML 图注 `<figcaption>`**：色彩模式核心区别：左为 RGB 发光加色（屏幕/网页），右为 CMYK 油墨减色（印刷）
```text
左右双分屏经典科学设计教育插画，左侧深黑纯底上红绿蓝三个柔和发光圆形叠加中心变纯白（屏幕加色法）；右侧暖白纸张纯底上青品红黄三个印刷水彩感圆形叠加中心变深黑（印刷减色法）；几何精准美观极简，无文字无字母无水印
```

#### #038 · `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/04-bezier-pen-tool.webp`（16:9 · 钢笔工具贝塞尔曲线与锚点手柄示意）
- **HTML 图注 `<figcaption>`**：钢笔工具核心：锚点定位置，切线手柄长度与角度决定弧线曲率
```text
极简设计教材级扁平矢量插画，干净纯白网格背景，展示一条优雅流畅的深蓝波浪曲线，线上标有3个清晰方形蓝色锚点与对称伸出的灰色切线控制手柄及圆形端点，展现曲线曲率如何由手柄长度和方向控制；干净专业，无文字无水印
```

#### #039 · `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/01-pbr-material-spheres.webp`（16:9 · PBR 材质球四要素对比）
- **HTML 图注 `<figcaption>`**：PBR 材质球直观对比：粗糙漫反射、镜面金属、拉丝金属与法线贴图凹凸效果
```text
干净3D图形学教学展示，浅灰摄影棚弧形背景，横排4颗完全相同的光滑材质球体：第1颗哑光粗糙灰白石膏（高粗糙度漫反射）、第2颗光滑镜面金属铬球（高金属度低粗糙度）、第3颗拉丝香槟金金属球、第4颗凹凸不平带砖石立体光照阴影的法线贴图石球；写实光线追踪渲染，无文字无水印
```

#### #040 · `graphics-shader-webgl-course` → `assets/illustrations/graphics-shader-webgl-course/01-shading-models-spheres.webp`（16:9 · 漫反射/高光/菲涅尔着色对比）
- **HTML 图注 `<figcaption>`**：Shader 常用光照分量：漫反射（Lambert）、镜面高光（Blinn-Phong）与菲涅尔边缘光
```text
干净3D渲染教材插画，中性深灰柔光摄影棚背景，横排3颗同光照方向蓝色球体：左球仅柔和明暗过渡的哑光漫反射质感、中球叠加一颗明亮小圆形镜面高光斑点、右球边缘泛起一圈明显冰蓝色菲涅尔轮廓微光；极清晰科技教育风，无文字无水印
```

## Batch D3 · 体态/健身/穿搭/乐器（20 张）

#### #041 · `posture-presence-course` → `assets/illustrations/posture-presence-course/01-forward-head-vs-neutral.webp`（16:9 · 圆肩驼背头前倾 vs 正确中立位）
- **HTML 图注 `<figcaption>`**：侧身理想体态自检：耳垂-肩峰-股骨大转子-膝中-外踝尽量对齐垂线
```text
医学体态科普级干净扁平矢量插画，浅米白背景 #F7F5F0，左右两位中性成年人简洁剪影侧面像。左侧标柔和淡红竖虚线：明显头部前伸、上背弓起驼背圆肩；右侧标柔和淡绿垂直参考线：耳垂、肩峰、髋关节、膝、踝几乎落在一根垂直铅垂线上，挺拔自然；专业温和无文字无水印
```

#### #042 · `posture-presence-course` → `assets/illustrations/posture-presence-course/02-pelvic-tilt-compare.webp`（16:9 · 骨盆前倾 vs 骨盆中立侧面示意）
- **HTML 图注 `<figcaption>`**：骨盆前倾与中立位对比（长期久坐/核心弱常见；如有腰痛持续请咨询专业康复医师）
```text
运动康复科普级干净扁平矢量插画，浅米白背景 #F7F5F0，侧面半身对比：左侧明显腰椎过度前凸塌腰、小腹前挺翘臀的骨盆前倾（虚线标前倾角度）；右侧腹部微收、腰背自然生理曲线、骨盆水平中立位置；清晰优雅无暴露无文字无水印
```

#### #043 · `posture-presence-course` → `assets/illustrations/posture-presence-course/03-ergonomic-desk-sitting.webp`（16:9 · 正确办公坐姿与屏幕高度）
- **HTML 图注 `<figcaption>`**：健康办公坐姿关键点：屏幕上沿齐眼或略低、双肩下沉、肘膝均呈约 90°
```text
现代健康科普扁平插画，浅暖白背景 #F7F5F0，侧面展现一名成年人坐在人体工学椅上标准办公姿势：显示器上沿略低于双眼视线平视微俯、双肩放松不耸肩、手肘90度放扶手、腰背有椅背支撑、膝盖90度双脚平放地面；简洁绿色角标指示合理角度，无文字无水印
```

#### #044 · `posture-presence-course` → `assets/illustrations/posture-presence-course/04-walking-stride-posture.webp`（16:9 · 挺拔走姿与仪态摆臂示意）
- **HTML 图注 `<figcaption>`**：日常仪态走姿要点：头正目平、放松摆臂、重心平滑前移
```text
优雅简约矢量插画，暖白纯色背景 #F7F5F0，侧面连续3步人体轮廓展示轻盈挺拔的正确行走姿态：目光平视前方、胸腔自然打开、双臂前后放松摆动、后脚蹬地推进、足跟自然过渡到前脚掌；清爽线条，无文字无水印
```

#### #045 · `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/01-squat-correct-vs-valgus.webp`（16:9 · 深蹲正面膝内扣 vs 正确发力）
- **HTML 图注 `<figcaption>`**：深蹲核心防伤纠错：膝盖顺着脚尖方向外展，避免向内塌陷（膝内扣）
```text
运动解剖科普干净矢量插画，浅米白背景 #F7F5F0，正面双人深蹲底部对比：左侧错误示范双膝明显向内夹拢呈X型（红色虚线警示箭）；右侧正确示范膝盖朝向与脚尖方向一致、臀部稳定坐低、脊柱挺直（绿色平行参考线）；健康专业运动服，无文字无水印
```

#### #046 · `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/02-deadlift-spine-neutral.webp`（16:9 · 硬拉弓背风险 vs 脊柱中立位）
- **HTML 图注 `<figcaption>`**：硬拉安全红线：杠铃贴腿上行，全程维持脊柱中立严禁弓背硬拉
```text
运动科学科普干净扁平矢量插画，浅米白背景 #F7F5F0，侧面双人杠铃硬拉起始位对比：左侧腰背明显圆弧驼起弓背拉起杠铃且杠铃远离小腿（红虚线）；右侧从后脑勺到骶骨呈一条直线保持脊柱中立、杠铃紧贴小腿、屈髋挺胸（绿直线）；健康阳光风格，无文字无水印
```

#### #047 · `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/03-bench-press-scapula.webp`（16:9 · 卧推沉肩收肩胛侧面示意）
- **HTML 图注 `<figcaption>`**：卧推保护肩关节：沉肩夹紧肩胛，手肘与躯干保持约 45°–60° 自然夹角
```text
运动科学科普干净插画，浅米白背景 #F7F5F0，斜上方视角展示卧推躺姿：肩膀下沉远离耳朵、两侧肩胛骨主动向脊柱方向夹紧贴牢凳面、手肘与躯干夹角约45至60度微内收而非完全90度外展，脚掌踩实地面；干净健康专业，无文字无水印
```

#### #048 · `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/04-barbell-row-posture.webp`（16:9 · 俯身划船肩胛后缩发力示意）
- **HTML 图注 `<figcaption>`**：划船动作要点：挺直核心稳住躯干，靠背部带动肩胛后缩而不是甩腰借力
```text
干净运动科普扁平矢量插画，浅米白背景 #F7F5F0，斜侧面展示俯身杠铃划船动作终点：背部平直俯身约45度、手肘沿身体两侧向后上方牵引将杆拉向腹部下沿、肩胛骨充分收紧（淡淡蓝色箭头指示后缩方向）；无文字无水印
```

#### #049 · `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/01-core-muscles-anatomy.webp`（16:9 · 核心四大肌群分层解剖插画）
- **HTML 图注 `<figcaption>`**：腹部核心肌群分层认知：腹直肌（前侧）、腹斜肌（两侧）、深层天然护腰腹横肌
```text
医学科普级温和干净半透明矢量解剖插画，暖白纯色背景 #F7F5F0，简洁人体躯干正面与侧面用柔和三色区分腹部核心肌层：浅橘红色腹直肌（前侧纵向）、浅蓝绿色腹外斜肌与内斜肌（两侧斜向）、柔和暖黄色深层腹横肌（像天然宽腰带环抱腰腹）；优雅清晰无血腥，无文字无水印
```

#### #050 · `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/02-plank-compare.webp`（16:9 · 平板支撑塌腰/撅臀 vs 标准直线）
- **HTML 图注 `<figcaption>`**：平板支撑三连自查：避免塌腰与撅臀，头-背-臀-脚跟维持一条稳定直线
```text
运动科普干净矢量插画，浅米白背景 #F7F5F0，上中下3排侧面平板支撑姿势对比：上排错误明显塌腰肚子下垂（红叉）、中排错误屁股高高撅起呈三角形（红叉）、下排标准从头顶到脚跟拉一条平直绿色参考线且手肘正位于肩正下方（绿勾）；无文字无水印
```

#### #051 · `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/03-deadbug-exercise.webp`（16:9 · 死虫式核心稳定动作分解）
- **HTML 图注 `<figcaption>`**：护腰核心王牌动作「死虫式」：下背紧贴地面，对侧手脚慢放慢收
```text
运动康复科普干净插画，浅米白背景 #F7F5F0，仰卧瑜伽垫上做死虫式动作：下背部紧贴地面不留空隙，对侧右手向头顶后上方伸直、同时对侧左腿缓慢向前下方伸展悬空，另一组手脚保持90度屈曲垂直稳定，简洁箭头示缓慢控制方向；无文字无水印
```

#### #052 · `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/01-high-waist-proportion.webp`（16:9 · 高腰线视觉黄金比例前后对比）
- **HTML 图注 `<figcaption>`**：显高黄金法则：提升腰线位置（三七分/四六分）比盲目堆叠配饰更有效
```text
高级时尚手绘插画风，干净暖白纯色背景 #F7F5F0，左右站立同一身材比例成年人对比：左侧穿宽松长款上衣盖过臀部显得五五分比例略矮；右侧将简洁合身上衣扎进高腰直筒裤并系细腰带、露出一点脚踝，清晰虚线标示腿长视觉提升效果；高级莫兰迪低饱和配色，无文字无水印
```

#### #053 · `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/02-capsule-wardrobe-flatlay.webp`（16:9 · 基础款胶囊衣橱色盘平铺）
- **HTML 图注 `<figcaption>`**：胶囊衣橱基础配色思路：80% 中性低饱和基础色保证任意两件都能搭
```text
高级极简杂志风衣物平铺摄影插画，浅暖米白背景，整齐摆放一套可相互百搭的黑白灰藏青米驼大地色系基础款胶囊衣橱：白衬衫、黑针织衫、浅灰卫衣、卡其风衣、藏青西装外套、深蓝直筒牛仔裤、米白阔腿裤、白板鞋与棕色乐福鞋；柔和自然影棚光，无文字无水印
```

#### #054 · `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/03-warm-cool-undertone.webp`（16:9 · 冷暖肤色配色盘对比）
- **HTML 图注 `<figcaption>`**：四季冷暖配色参考：暖调配米驼棕金更柔和，冷调配白灰蓝银更显利落
```text
时尚美学科普干净扁平插画，浅灰白背景，左右对比两组色卡圆盘搭配简约人像色块：左侧暖肤色搭配柔和米白、驼色、焦糖棕、橄榄绿与金色饰品显得温暖和谐；右侧冷肤色搭配纯净雪白、雾霾蓝、冷灰、酒红与银色饰品显得干净通透；高级简约，无文字无水印
```

#### #055 · `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/01-guitar-anatomy.webp`（16:9 · 民谣木吉他结构部位实物插画）
- **HTML 图注 `<figcaption>`**：民谣木吉他主要结构认知：琴头、弦钮、品丝、音孔、琴码与琴箱
```text
乐器百科级写实3D插画，干净暖白纯色背景 #F7F5F0，完整斜立展示一把原木色D型民谣木吉他全景，琴头、弦钮、琴枕、指板、品丝、音孔、玫瑰木面板护板、琴码、固弦锥细节清晰锐利无多余琴弦，方便后期标注部位；高端温暖光影，无文字无数字无水印
```

#### #056 · `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/02-guitar-thumb-posture.webp`（16:9 · 吉他左手大拇指后置 vs 扣颈对比）
- **HTML 图注 `<figcaption>`**：吉他左手按弦要点：指尖垂直立起靠近品丝，掌心留空避免闷住相邻琴弦
```text
清晰教学特写插画，暖白纯色背景 #F7F5F0，左右双分屏特写左手握吉他琴颈按弦手型：左侧正确古典/标准手型，指尖垂直立起按弦、掌心留出空隙、大拇指自然抵在琴颈背面正中；右侧错误手型手指躺平倒指触碰邻弦、虎口紧死贴住琴颈；清晰写实手指结构准确（严格五指正常），无文字无水印
```

#### #057 · `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/03-guitar-sitting-angle.webp`（16:9 · 坐姿抱琴角度侧面示意）
- **HTML 图注 `<figcaption>`**：坐姿抱琴基础姿势：琴颈微抬不低垂、双肩放松不耸起
```text
温和简约音乐教学扁平插画，浅米白背景 #F7F5F0，正面微侧展示成年人坐姿自然抱持民谣吉他：琴箱凹腰稳定架在右大腿、琴颈略微向上倾斜约15至20度、右小臂自然搭在琴箱棱边放松垂下、双肩水平不歪斜耸肩；干净美观，无文字无水印
```

#### #058 · `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/01-piano-hand-shape.webp`（16:9 · 钢琴自然弧形手型 vs 折指塌腕）
- **HTML 图注 `<figcaption>`**：钢琴正确手型：像轻握一颗小球，掌关节支起、手腕放松平稳不塌陷不折指
```text
精致音乐教育写实侧面特写插画，浅暖白背景 #F7F5F0，左右对比一只右手放在干净黑白钢琴键盘上：左侧标准自然握球弧形手型，手腕与前臂基本平齐、掌关节稳固隆起、五指圆润自然触键（旁边虚线半透明小圆球辅助理解）；右侧错误手腕大幅塌下低过键盘、第一指节向内折陷扁平；手指解剖准确五指正常，无文字无水印
```

#### #059 · `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/02-piano-bench-posture.webp`（16:9 · 钢琴坐姿距离与肘部高度侧面）
- **HTML 图注 `<figcaption>`**：钢琴坐姿基准：坐凳前半 1/3、肘部约与白键齐平、重心稳落双脚
```text
优雅现代音乐教学扁平插画，浅米白背景 #F7F5F0，侧面展现钢琴演奏者坐在琴凳前半部分三分之一处：挺直腰背微前倾、上臂自然垂落、前臂与琴键基本处于同一水平面、双脚稳稳平踩地面（或右脚轻置延音踏板旁）；简洁绿色水平参考虚线，无文字无水印
```

#### #060 · `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/03-piano-keys-octave.webp`（16:9 · 钢琴标准黑白键循环分组俯视）
- **HTML 图注 `<figcaption>`**：钢琴键盘排列口诀：「两黑三黑」循环往复（两黑左边第一个白键就是 Do/C）
```text
极简高精准平面插画，纯白背景，俯视视角横向完整展示两个八度的现代钢琴黑白键：严格按照2个黑键一组、3个黑键一组的正确钢琴键盘规律循环排列（绝不错排黑键数量），白键整齐光洁带轻微自然立体投影，极简高端，无文字无字母无水印
```

## Batch D4-A · 制造/硬件/CAD/机器人（19 张）

#### #061 · `mold-injection-stamping-course` → `assets/illustrations/mold-injection-stamping-course/06-mold-cooling-gate-types.webp`（16:9 · 注塑常见浇口形式对比）
- **HTML 图注 `<figcaption>`**：常见 4 种注塑浇口形式：直浇口、侧浇口、点浇口、潜伏式浇口
```text
2行2列干净工业教学3D剖面特写图，暖米白纯色背景 #F7F5F0，分别展示4种经典注塑模具浇口结构与浅蓝色熔融塑料流入灰白色透明感型腔的形态：左上直浇口（中心粗流道）、右上侧浇口（扁平边缘进入）、左下点浇口（细小锥形顶进留极小痕）、右下潜伏式浇口（斜向暗孔脱模自动剪断）；工业CAD渲染质感极清晰，无文字无数字无水印
```

#### #062 · `cnc-machining-cad-cam-course` → `assets/illustrations/cnc-machining-cad-cam-course/05-turning-vs-milling-edm.webp`（16:9 · 车床/铣床/线切割/EDM 四大工艺分工）
- **HTML 图注 `<figcaption>`**：金属精密加工四大主力分工：车床（回转体）、铣床（平面/腔体）、线切割（通孔精密外形）、EDM（盲腔/尖角）
```text
2行2列干净工业教材级3D插画，暖米白纯色背景 #F7F5F0，分别展示4种典型金属加工原理特写：左上数控车床（圆柱金属棒高速旋转、静态车刀削外圆）；右上立式铣床（平板铝块固定、旋转铣刀横向切削平面台阶）；左下慢走丝线切割（细亮黄铜丝垂直切穿厚钢块割出复杂齿轮内孔）；右下电火花成型EDM（铜电极在透明液体槽内微距放电蚀刻盲孔）；无文字无数字无水印
```

#### #063 · `hardware-fasteners-metal-course` → `assets/illustrations/hardware-fasteners-metal-course/05-caliper-micrometer-reading.webp`（16:9 · 游标卡尺与外径千分尺测量场景）
- **HTML 图注 `<figcaption>`**：机械质检两大基础量具：游标卡尺（日常 0.02mm 级）与外径千分尺（精密 0.01mm 级，注意轻轻旋动测力棘轮）
```text
左右双分屏工业教学写实静物摄影，浅暖白纯色背景 #F7F5F0。左侧特写不锈钢游标卡尺外量爪稳稳夹持一个小型铝合金圆柱零件（卡尺刻度留清晰细腻线条但不要乱码数字）；右侧特写金属外径千分尺U型架棘轮测量一根精密钢轴；工业微距高清光影，无文字无乱码数字无水印
```

#### #064 · `autocad-solidworks-course` → `assets/illustrations/autocad-solidworks-course/01-first-vs-third-angle-proj.webp`（16:9 · 第一角投影 vs 第三角投影立体展开）
- **HTML 图注 `<figcaption>`**：机械工程图第一角（国标主流）与第三角（欧美日常用）投影视角区别
```text
左右双分屏干净工程制图3D教学插画，浅米白纯色背景 #F7F5F0。展示同一个L型蓝灰色机械零件分别置于半透明投影玻璃盒内展开：左侧第一角投影示意（物体在人眼与投影面之间，右视图落在左侧、俯视图落在下侧）；右侧第三角投影示意（透明玻璃面在人眼与物体之间，右视图落在右侧、俯视图落在上侧）；线条精准几何清爽，无文字无字母无水印
```

#### #065 · `autocad-solidworks-course` → `assets/illustrations/autocad-solidworks-course/02-cad-extrude-revolve-sweep-loft.webp`（16:9 · 3D 建模四大基础特征：拉伸/旋转/扫描/放样）
- **HTML 图注 `<figcaption>`**：SolidWorks/3D 建模四大基础命令：拉伸、旋转、扫描、放样
```text
2行2列现代CAD教学3D插画，暖白纯色背景 #F7F5F0，用淡橙色草图轮廓与浅蓝色半透明成型体清晰对比4种经典参数化建模操作：左上拉伸（矩形草图垂直拉成长方体）、右上旋转（半截面绕中心虚线轴旋转360度成花瓶/轴类）、左下扫描（圆形截面沿S形空间路径扫出弯管）、右下放样（底部方形渐变过渡到顶部圆形平滑loft体）；极度清晰直观，无文字无数字无水印
```

#### #066 · `autocad-solidworks-course` → `assets/illustrations/autocad-solidworks-course/03-assembly-exploded-view.webp`（16:9 · 机械装配体爆炸图示意）
- **HTML 图注 `<figcaption>`**：3D 装配体爆炸图示例：零件按装配顺序沿虚线轴向展开，便于 BOM 与售后维修沟通
```text
高端工业CAD等轴测爆炸图插画，浅暖白纯色背景 #F7F5F0，一套简约精密小型铝制减速箱或轴承座各零件沿同轴虚线有序拉开展示：前盖板、6颗内六角螺丝、橡胶密封圈、深沟球轴承、传动钢轴、齿轮、后壳体，对齐精准层次感强，无文字无编号无水印
```

#### #067 · `autocad-solidworks-course` → `assets/illustrations/autocad-solidworks-course/04-section-view-cutaway.webp`（16:9 · 工程图剖视图剖切概念）
- **HTML 图注 `<figcaption>`**：剖视图核心原理：假想用刀切开零件，看清外部看不见的内部台阶孔与壁厚
```text
干净工业3D教学插画，暖白纯色背景 #F7F5F0，展示一个带内部阶梯孔与螺纹孔的金属法兰阀门外壳：半透明红色垂直虚拟剖切面将其正中切开，前侧虚线隐去，暴露出内部清晰斜向45度剖面金属实心阴影线与空腔流道；直观易懂，无文字无数字无水印
```

#### #068 · `automotive-electronics-adas` → `assets/illustrations/automotive-electronics-adas/01-adas-sensor-coverage.webp`（16:9 · 智驾汽车四周传感器覆盖俯视图）
- **HTML 图注 `<figcaption>`**：智能驾驶多传感器融合感知示意：长焦视觉/毫米波雷达/激光雷达/超声波各司其职（辅助驾驶不等于无人驾驶）
```text
现代科技科普3D正俯视插画，干净浅暖灰白背景，中央一辆简约银白智能轿车模型，四周用半透明柔和色块光锥直观呈现不同传感器感知范围（无文字）：车头最远窄长浅蓝光束（前向毫米波/长焦视觉）、车顶半球形浅紫扇环（激光雷达环视）、前后左右短扇形浅青光圈（环视摄像头与短距超声波泊车盲区）；高级清爽，无文字无字母无水印
```

#### #069 · `automotive-electronics-adas` → `assets/illustrations/automotive-electronics-adas/02-ev-domain-controller-layout.webp`（16:9 · 整车电子电气架构与线束概念）
- **HTML 图注 `<figcaption>`**：现代汽车域集中式电子电气架构概念：高压橘线警示强电，低压以太网/CAN 互联各域
```text
干净汽车工程科普3D半透明X光透视插画，浅暖白背景 #F7F5F0，一辆现代纯电动轿车半透明车身轮廓内清晰高亮核心电子部件：底盘平整高压动力电池包（橙色高压线缆）、前舱驱动电控、座舱中控双大屏域控制器、后备箱辅助计算单元及精简蓝色车载以太网骨干线束；工业美学精致，无文字无Logo无水印
```

#### #070 · `automotive-electronics-adas` → `assets/illustrations/automotive-electronics-adas/03-smart-cockpit-safety-view.webp`（16:9 · 智能座舱与驾驶员视线安全区）
- **HTML 图注 `<figcaption>`**：车载交互安全红线：高频关键信息优先落入 HUD 与仪表平视区，减少低头分心
```text
干净现代汽车科普侧面剖视插画，浅米白纯色背景 #F7F5F0，展现驾驶员坐姿视线高度与AR-HUD抬头显示投影区域、方向盘、中控大屏的相对位置，绿色柔和视线夹角指示平视前方路面为最安全区；温和专业，无文字无乱码无水印
```

#### #071 · `drone-uav-course` → `assets/illustrations/drone-uav-course/01-quadcopter-thrust-torque.webp`（16:9 · 四轴无人机旋翼转向与升力俯视）
- **HTML 图注 `<figcaption>`**：四轴飞行器基本原理：对角两桨同向、相邻两桨反向，抵消反扭力保持机身不自转
```text
干净航空科普3D俯斜等轴测插画，暖白纯色背景 #F7F5F0，中央一架对称碳纤维四轴无人机模型，对角线两颗白色螺旋桨配顺时针浅蓝弧形旋转箭头、另对角线两颗橙色螺旋桨配逆时针浅红弧形旋转箭头，机身四周标四条简洁向上升力箭头，直观展示反扭力抵消原理；高精度清晰，无文字无字母无水印
```

#### #072 · `drone-uav-course` → `assets/illustrations/drone-uav-course/02-drone-indoor-props-off.webp`（16:9 · 无人机室内调试必拆螺旋桨安全红线）
- **HTML 图注 `<figcaption>`**：无人机生命安全红线：室内桌面通电调试飞控或校准电调前，务必先拆下全部螺旋桨
```text
左右双分屏扁平矢量安全教育插画，干净纯白背景。左侧柔和红色警示底框：桌面室内给装着锋利螺旋桨的四轴无人机插USB线/电池通电调参，桨叶高速旋转危险符号与红叉；右侧柔和绿色安全底框：四只螺旋桨已完全拆下单独放在桌面托盘里，裸露电机轴安全通电连接电脑调参，绿勾；极清晰直观，无文字无水印
```

#### #073 · `drone-uav-course` → `assets/illustrations/drone-uav-course/03-aerial-camera-angles.webp`（16:9 · 航拍四大经典运镜视角示意）
- **HTML 图注 `<figcaption>`**：航拍基础运镜四法：垂直俯拍、低空跟拍、环绕主体、拉升渐远
```text
2行2列现代航拍教学3D俯斜插画，清爽自然海岛公路场景：左上上帝正俯视（90°垂直向下拍海岸线曲线）；右上低空跟拍（贴近海面斜追汽车）；左下环绕拉升（围绕灯塔螺旋曲线箭头升空）；右下渐远拉高（背离人物向远山飞退拓展宏大视野）；画面通透精美，无文字无数字无水印
```

#### #074 · `industrial-plc-newenergy` → `assets/illustrations/industrial-plc-newenergy/01-solar-storage-ev-flow.webp`（16:9 · 光储充一体微网能量流全景）
- **HTML 图注 `<figcaption>`**：光储充一体化典型能量流：光伏发电 → 逆变/储能平抑波峰 → 供给负载与电动车快充
```text
现代绿色能源科普3D等轴测全景插画，干净浅暖白纯色背景 #F7F5F0，清爽展示一套完整光伏-储能-充电桩微网系统：屋顶倾斜深蓝色光伏电池板、壁挂/落地式白色逆变器与PCS变流柜、集装箱式银灰储能电池柜、户外电动车直流快充桩与一辆正在充电的简约白色电动车，用金色柔和光带箭头串联能量流动方向；精致高级，无文字无数字无水印
```

#### #075 · `industrial-plc-newenergy` → `assets/illustrations/industrial-plc-newenergy/02-plc-cabinet-components.webp`（16:9 · 工业 PLC 控制柜核心硬件外观识别）
- **HTML 图注 `<figcaption>`**：自动化电控柜核心外观认知：开关电源、PLC 主控与扩展 I/O、中间继电器、端子排与变频器
```text
干净工业自动化教材3D正视图插画，浅米白纯色背景 #F7F5F0，打开的整洁控制柜内分色呈现典型自动化硬件外观（不画接线号）：导轨左侧灰色开关电源模块、中间带绿色状态指示灯群的模块化PLC主控与I/O扩展块、下方小型中间继电器排与接线端子排、右侧银黑散热片变频器驱动器；真实质感无乱码文字无水印
```

#### #076 · `industrial-plc-newenergy` → `assets/illustrations/industrial-plc-newenergy/03-ev-battery-pack-cutaway.webp`（16:9 · 新能源锂电池模组与BMS剖面结构）
- **HTML 图注 `<figcaption>`**：动力电池包核心结构：电芯 → 模组 → 液冷板热管理 → BMS 采集保护 → 高压密封壳体
```text
现代新能源工程3D爆炸剖面插画，干净浅暖白纯色背景 #F7F5F0，展示一块简约动力电池包分层打开：底部带蓝色冷却液蛇形管路的铝制液冷板、中间整齐排列的蓝壳方形锂电芯组成模组、上方橙色高压母排连接片与一块紧凑绿色PCB电池管理主板（BMS）及顶部密封上盖；极清晰科技感，无文字无数字无水印
```

#### #077 · `robotics-ros2-course` → `assets/illustrations/robotics-ros2-course/01-robot-6dof-arm-joints.webp`（16:9 · 六轴机械臂关节自由度与坐标系）
- **HTML 图注 `<figcaption>`**：六轴协作机械臂典型关节自由度与基座/末端坐标系（红 X、绿 Y、蓝 Z）
```text
高端机器人学3D教材插画，暖米白纯色背景 #F7F5F0，一台现代工业白橙配色六轴协作机械臂优雅伸展，每个旋转关节处配有极细简洁的彩色弧形旋转箭头以及基座与末端夹爪处红绿蓝三轴迷你直角坐标箭头（XYZ物理色彩规范），清楚呈现6个自由度的空间运动关系；无文字无字母无水印
```

#### #078 · `robotics-ros2-course` → `assets/illustrations/robotics-ros2-course/02-robot-lidar-camera-fov.webp`（16:9 · 移动机器人激光雷达与深度相机视野）
- **HTML 图注 `<figcaption>`**：ROS 机器人常见传感器视野分工：2D 激光雷达 360° 水平避障 + 深度相机前向立体识别
```text
干净机器人学3D俯斜等轴测插画，浅暖灰白背景，一台简约白色圆盘移动小车（AMR/ROS机器人）行驶在房间内，顶部360度绿色半透明扁平扇面扫描圈代表2D激光雷达测距层，车头向前投射柔和蓝色锥体光束代表深度RGB-D相机视野，遇到前方纸箱和椅子处形成高亮边界探测点；科技清爽，无文字无水印
```

#### #079 · `robotics-ros2-course` → `assets/illustrations/robotics-ros2-course/03-slam-mapping-concept.webp`（16:9 · SLAM 同步定位与建图概念示意）
- **HTML 图注 `<figcaption>`**：SLAM 核心概念：一边在未知房间里走（定位），一边把墙和障碍画进二维栅格地图（建图）
```text
左右双分屏科技科普3D俯视插画，浅暖白背景。左侧展示真实微缩室内空间（走廊、桌椅、墙角、纸箱与移动小车）；右侧一一对应同一俯视空间的简洁黑白灰栅格地图（白色畅通地板、黑色清晰墙壁障碍轮廓、绿色小车当前位姿与蓝色未来规划折线路径）；直观绝妙，无文字无水印
```

## Batch D4-B · AI图像视频/Adobe/剪映/直播（33 张）

#### #080 · `ai-video-consistency-course` → `assets/illustrations/ai-video-consistency-course/01-character-turnaround-sheet.webp`（16:9 · 角色三视图参考图标准模板）
- **HTML 图注 `<figcaption>`**：AI 视频角色一致性基石：先固定同背景、同穿搭、等比例的正/侧/背三视图
```text
现代角色设定集干净平面插画，浅暖灰纯色背景，同一位穿着深蓝工装夹克、白T恤、卡其长裤与白球鞋的年轻虚构亚裔插画角色，横向整齐站立3个完全一致的等高全身姿势：正面平视、左侧面90度、背面视图；发型、五官、衣褶配色、身高比例高度统一，柔和无影棚光，无文字无水印
```

#### #081 · `ai-video-consistency-course` → `assets/illustrations/ai-video-consistency-course/02-virtual-tryon-lighting-match.webp`（16:9 · 换装前后光影一致性对比）
- **HTML 图注 `<figcaption>`**：换装/换背景最容易穿帮的不是衣服版型，而是主体边缘与环境色温、受光方向不一致
```text
左右双分屏写实商业人像教学对比，同一位站在暖色夕阳咖啡馆窗边的虚构模特换上深绿色针织开衫：左侧错误合成感明显，衣服呈冷白生硬平光与暖黄夕阳环境完全割裂（红虚线）；右侧融合自然，针织衣右侧边缘泛起温暖金黄夕阳轮廓光、左侧呈柔和环境阴影（绿虚线）；高度逼真，无文字无水印
```

#### #082 · `ai-video-consistency-course` → `assets/illustrations/ai-video-consistency-course/03-pose-skeleton-transfer.webp`（16:9 · 姿态骨架驱动动作复刻对照）
- **HTML 图注 `<figcaption>`**：动作复刻核心管线：参考动作视频 → 提取关节点骨架 → 驱动目标角色保持五官服装不变
```text
横排3列现代AI计算机视觉教学插画，干净浅暖灰背景：左列是一位舞者抬手跳跃动作照片；中列纯黑底上精确提取对应的彩色关节火柴人姿态骨架节点与连线；右列是一位完全不同服装画风的3D卡通/写实虚拟角色精确做出完全相同的抬手跳跃动作；干净前沿，无文字无水印
```

#### #083 · `ai-video-consistency-course` → `assets/illustrations/ai-video-consistency-course/04-first-last-frame-interp.webp`（16:9 · 首尾帧平滑过渡镜头示意）
- **HTML 图注 `<figcaption>`**：首尾帧控制技巧：锁定机位与主体位置，只改变状态/光线，大幅减少 AI 镜头乱飞
```text
横向4连格电影分镜插画，浅暖白背景配柔和灰色向右连接箭头：第1格（首帧）一只合着花苞的粉色莲花在清晨薄雾水面；第2-3格半透明过渡状态花瓣逐渐舒展微张、阳光渐强；第4格（尾帧）同一朵莲花在同一机位完全盛开沐浴金色阳光；机位背景高度锁定不变，无文字无水印
```

#### #084 · `diffusion-image-ai-course` → `assets/illustrations/diffusion-image-ai-course/01-diffusion-denoising-steps.webp`（16:9 · 扩散模型加噪到去噪渐进序列）
- **HTML 图注 `<figcaption>`**：扩散模型核心直觉：并非凭空画图，而是从纯随机噪点一步步去噪雕塑出清晰画面
```text
横向5列正方形画面等距排列，干净纯暖白背景 #F7F5F0，下方柔和向右渐进箭头，直观展示同一只橙白小猫肖像从左到右逐步生成：第1格完全随机彩色雪花噪点图；第2格隐约出现大块橙白模糊色块轮廓；第3格清晰识别出猫耳与圆眼睛但表面仍粗糙；第4格毛发细腻成形仅留轻微噪点；第5格极其锐利逼真的高清橘猫摄影；直观绝佳，无文字无数字无水印
```

#### #085 · `diffusion-image-ai-course` → `assets/illustrations/diffusion-image-ai-course/02-controlnet-3conditions.webp`（16:9 · ControlNet 线稿/深度/姿态三大控制对比）
- **HTML 图注 `<figcaption>`**：ControlNet 三大常用控制条件：线稿控边缘、深度图控空间前后、姿态骨架控人体动作
```text
2行2列现代AI视觉教学插画，干净浅灰白背景，展示同一位坐在书桌前看书的虚构人物的3种控制信号与最终生成成片：左上黑白线稿轮廓图（Canny）；右上近白远黑光滑灰阶深度图（Depth）；左下黑底彩色关节骨架图（OpenPose）；右下严格遵循以上构图姿势生成的电影感室内暖光成片；极度专业直观，无文字无水印
```

#### #086 · `diffusion-image-ai-course` → `assets/illustrations/diffusion-image-ai-course/03-cfg-scale-compare.webp`（16:9 · CFG 引导强度过低/适中/过高对比）
- **HTML 图注 `<figcaption>`**：CFG / 引导强度直观对比：过低发散平淡，过高过饱和油腻炸裂，黄金区间最自然
```text
横排3列同一幅阳光下陶瓷花瓶与向日葵静物生成图对比：左侧引导过低显得画面发灰松散、颜色平淡轮廓含糊；中间引导适中光影自然通透、向日葵花瓣与陶瓶质感柔和真实高级；右侧引导过高颜色刺眼过饱和油腻、阴影发黑焦灼生硬出现伪影裂纹；一眼懂，无文字无数字无水印
```

#### #087 · `comfyui-workflow-mastery` → `assets/illustrations/comfyui-workflow-mastery/01-node-pipeline-metaphor.webp`（16:9 · 节点式图像工作流流水线隐喻）
- **HTML 图注 `<figcaption>`**：ComfyUI 节点工作流心智模型：每个节点是一道工序，连线是数据水管（改一处不必重跑全线）
```text
干净现代科技3D等轴测概念插画，暖白纯色背景 #F7F5F0，用直观可爱的积木式透明加工流水线比喻节点工作流：多个圆角简约白/灰模块方块用柔和彩色粗导线有序串联（模型源 → 提示词过滤 → 噪点雕塑炉 → 高清放大镜 → 成品相框出口），像自来水管与工厂流水线一样清清楚楚；极简高级，无文字无字母无水印
```

#### #088 · `comfyui-workflow-mastery` → `assets/illustrations/comfyui-workflow-mastery/02-denoise-strength-series.webp`（16:9 · 图生图重绘幅度 Denoise 渐进对比）
- **HTML 图注 `<figcaption>`**：重绘幅度（Denoise）直觉：值越低越像原图，值越高 AI 发挥越自由
```text
横向4列对比同一座简陋儿童蜡笔小屋草图逐步重绘变化：第1列原草图不变；第2列低重绘（仅润色纹理线条仍保留原始简陋轮廓）；第3列中等重绘（忠实保留屋顶门窗构图同时变成精美温暖插画小屋）；第4列极高重绘（完全重新想象成一座构图迥异的宏伟欧洲古堡）；清晰无比，无文字无数字无水印
```

#### #089 · `photo-video-editing-course` → `assets/illustrations/photo-video-editing-course/06-golden-hour-vs-noon.webp`（16:9 · 正午顶光硬阴影 vs 黄金时刻柔光）
- **HTML 图注 `<figcaption>`**：自然光时间玄学：尽量避开正午顶光硬阴影，抓住日出后/日落前 1 小时黄金柔光
```text
左右双分屏写实室外人像摄影教学对比，同一位站在开阔草坪上的模特：左侧正午刺眼硬顶光，眼窝鼻下出现生硬难看的黑阴影、高光发惨过曝；右侧日落前黄金时刻柔和斜暖侧光，面容通透立体柔和、发丝边缘泛着温暖金色逆光轮廓；色彩对比鲜明高级，无文字无水印
```

#### #090 · `adobe-photoshop-course` → `assets/illustrations/adobe-photoshop-course/05-ecommerce-hero-hierarchy.webp`（16:9 · 电商主图视觉层级与留白对比）
- **HTML 图注 `<figcaption>`**：电商主图第一铁律：主体大而清晰、背景干净克制、预留清爽留白给卖点（少即是多）
```text
左右双分屏现代商业设计教学对比，纯浅灰白背景，展示同一只简约银色保温杯的两张方形海报排版：左侧坏例背景堆满杂乱高饱和几何爆炸块与色块没有呼吸感主体淹没；右侧好例干净低饱和渐变背景、保温杯占黄金比例居中突出、顶部与侧边留出充足整齐留白供放标题卖点、柔和倒影高级质感；无文字无水印
```

#### #091 · `davinci-lightroom-color-course` → `assets/illustrations/davinci-lightroom-color-course/05-skin-tone-color-balance.webp`（16:9 · 人像肤色偏青绿/正常红润/偏死黄对比）
- **HTML 图注 `<figcaption>`**：调色第一优先级永远是还原自然健康肤色，环境可以风格化但人不能发绿或蜡黄
```text
横排3列高清商业人像肤色校准教学对比，同一位浅背景室内微笑成年人半身像：左侧肤色明显病态偏冷青绿发暗；中间准确健康自然暖红润通透肤色（最耐看）；右侧肤色明显偏浓重橘黄蜡黄失真；服装背景保持一致，绝无文字水印
```

#### #092 · `adobe-illustrator-course` → `assets/illustrations/adobe-illustrator-course/01-vector-vs-raster-logo.webp`（16:9 · Logo 矢量与位图多尺寸延展对比）
- **HTML 图注 `<figcaption>`**：为什么 Logo 必须做矢量（AI/SVG）？同一份文件既能印 1cm 图标也能喷绘 10 米广告牌
```text
干净商业品牌设计教学3D展陈插画，浅暖白背景 #F7F5F0，展示同一个极简抽象几何飞鸟Logo同时清晰印在三种巨大差异载体上：极小名片角标、笔记本外壳与户外巨幅高楼广告牌，边缘始终锐利无失真，体现矢量图形一次设计无限放大全场景通吃；无文字无水印
```

#### #093 · `adobe-illustrator-course` → `assets/illustrations/adobe-illustrator-course/02-bezier-corner-vs-smooth.webp`（16:9 · 尖角锚点 vs 平滑曲线锚点对比）
- **HTML 图注 `<figcaption>`**：AI 钢笔进阶：共线对称手柄出顺滑弧线，断开手柄出锐利折角
```text
极简设计教材级扁平矢量插画，纯白细网格背景，上下清晰展示两组蓝线几何路径：上组平滑曲线节点两侧手柄长度对称共线呈现圆润S弯；下组拐角尖点手柄折断呈V型急转弯（像山峰折角）；干净精致精准，无文字无字母无水印
```

#### #094 · `adobe-illustrator-course` → `assets/illustrations/adobe-illustrator-course/03-boolean-pathfinder-4ops.webp`（16:9 · 布尔运算 4 种核心结果对比）
- **HTML 图注 `<figcaption>`**：路径查找器 4 大神技：联集、减去顶层、交集、排除重叠（画复杂图标不用手抠）
```text
2行2列极简矢量教学插画，纯暖白背景 #F7F5F0，每一格上方先以浅虚线标示完全相同的左圆加右方两个重叠形状，下方用饱满深蓝色实心展示4种路径查找器布尔运算结果：左上合并联集（融合成一整体）、右上减去顶层（圆形咬掉右侧交集月牙）、左下交集（仅留中间透镜交叠区）、右下差集排除重叠（保留外侧两块中间挖空）；清晰教科书级，无文字无水印
```

#### #095 · `adobe-illustrator-course` → `assets/illustrations/adobe-illustrator-course/04-logo-grid-construction.webp`（16:9 · Logo 黄金辅助线与安全留白网格）
- **HTML 图注 `<figcaption>`**：专业 Logo 交付规范：几何相切辅助网格 + 四周安全留白区 + 黑白单色可用性校验
```text
高端品牌VI设计手册风格扁平矢量插画，浅暖米白网格背景，中央展示一个优雅简约的几何叶子/水滴抽象Logo，外围叠加纤细低饱和浅青色圆形相切构造辅助线与四角等距留白安全框；克制高级设计感，无文字无数字无水印
```

#### #096 · `ai-video-generation-course` → `assets/illustrations/ai-video-generation-course/01-camera-movements-3d.webp`（16:9 · 影视五大运镜轨迹 3D 示意图）
- **HTML 图注 `<figcaption>`**：写好 AI 视频提示词的运镜词汇：推进（Push in）、拉远（Pull out）、平移（Truck）、摇镜（Pan）、环绕（Orbit）
```text
现代电影摄影教学3D等轴测插画，干净浅暖灰白背景，中央舞台上站着一位简约人偶模特，四周用柔和彩色虚线箭头与迷你摄影机图标直观展示5种经典镜头运动轨迹：直线向前推进、直线后退拉远、横向轨道平移、原地扇形左右摇镜、围绕模特圆形环绕运镜；清爽极高可读性，无文字无字母无水印
```

#### #097 · `ai-video-generation-course` → `assets/illustrations/ai-video-generation-course/02-shot-sizes-lighting-mood.webp`（16:9 · 同一主题不同光影风格对比）
- **HTML 图注 `<figcaption>`**：同一场景换光影词，情绪彻底不同：晨光清新、黄昏治愈、雨夜悬疑、百叶窗戏剧张力
```text
2行2列高清影视剧照对比，同一间古风木质书房与桌上的茶杯书本呈现4种截然不同情绪光影：左上明亮清新晨间窗光、右上温暖金黄黄昏夕阳长影、左下冷峻青蓝雨夜台灯暗调、右下戏剧性强烈明暗百叶窗条纹光影；电影级摄影质感，无文字无水印
```

#### #098 · `ai-video-generation-course` → `assets/illustrations/ai-video-generation-course/03-ai-video-artifacts-check.webp`（16:9 · AI 视频常见翻车伪影警示图）
- **HTML 图注 `<figcaption>`**：AI 视频交付质检清单：检查直线畸变、背景物体闪烁融化、手指/倒影穿帮与主体身份漂移
```text
2行2列教学科普对照插画，浅灰白背景，分别以清晰温和画面提示AI生成视频发布前必查的4类视觉瑕疵：左上背景直立建筑物墙线扭曲变形、右上水中倒影方向错乱不一致、左下人物运动残影背景物品凭空闪烁融化、右下远景人群五官模糊塌陷；画面克制无惊悚恐怖，无文字无水印
```

#### #099 · `ai-video-generation-course` → `assets/illustrations/ai-video-generation-course/04-storyboard-4panel-flow.webp`（16:9 · 电影四格分镜叙事示范）
- **HTML 图注 `<figcaption>`**：先写分镜再生成视频：远景交代环境 → 中景进场 → 特写情绪/卖点 → 近景收尾
```text
横排4格优雅温暖手绘分镜脚本插画（中间白色干净间隔），讲一个简洁小故事：第1格远景雨后安静咖啡馆街角；第2格中景主人公推门走入挂着暖灯的店门；第3格特写温暖蒸汽从拿铁咖啡拉花表面袅袅升起；第4格近景人物捧杯望向窗外露出会心微笑；风格统一连贯高级，无文字无水印
```

#### #100 · `livestreaming-zero-to-pro` → `assets/illustrations/livestreaming-zero-to-pro/01-livestream-room-topdown.webp`（16:9 · 带货直播间布光与机位俯视图）
- **HTML 图注 `<figcaption>`**：低成本高质量直播间标准俯视布局：主播留出 1.5m 背景景深，左主右辅+顶光分离人货场
```text
现代电商培训级3D俯斜等轴测插画，干净浅暖米白背景 #F7F5F0，展示一间整洁紧凑的带货直播间空间布局：后墙极简暖白货架与背景氛围灯带、中间主桌摆产品、主播坐/站位前方正中架着手机三脚架与大号环形提词支架、左前45度柔光箱主光、右前较弱辅光板、后上方顶部小补光发丝灯；布局合理明亮清晰，无文字无水印
```

#### #101 · `livestreaming-zero-to-pro` → `assets/illustrations/livestreaming-zero-to-pro/02-livestream-framing-3in1.webp`（16:9 · 直播出镜三种景别构图对比）
- **HTML 图注 `<figcaption>`**：直播出镜景别怎么选：口播选半身、桌播带货选中景、服饰鞋包选全身
```text
横排3列竖屏感构图展示（同一位整洁专业主播站在简约明亮直播间）：左侧半身中近景（胸上留头顶少量呼吸空间，最适合口播讲解）；中间七分身中景（腰胯以上兼顾手势与桌面产品展示，最适合带货）；右侧全身远景（完整展示服装版型穿搭与步态走位）；干净商业感，无文字无水印
```

#### #102 · `livestreaming-zero-to-pro` → `assets/illustrations/livestreaming-zero-to-pro/03-background-clutter-vs-clean.webp`（16:9 · 杂乱直播背景 vs 干净景深背景）
- **HTML 图注 `<figcaption>`**：决定观众停不停留的前三秒颜值：先收拾杂乱背景，再把人货分离打亮
```text
左右双分屏写实教学对比，同一位主播手持白色护肤品瓶子讲解：左侧背景堆满杂乱快递纸箱、晾衣架、乱电线且主灯刺眼反光严重；右侧背景整洁极简暖灰墙配柔化虚化的暖灯与整齐少量陈列品、商品主体清晰高亮；质感高下立判，无文字无水印
```

#### #103 · `livestreaming-zero-to-pro` → `assets/illustrations/livestreaming-zero-to-pro/04-mic-light-placement.webp`（16:9 · 领夹麦佩戴位置与反光避坑）
- **HTML 图注 `<figcaption>`**：收音与眼镜反光细节：领夹麦别锁骨下方防喷麦蹭衣；戴眼镜时主灯抬高并外移至 45°
```text
左右双分屏干净商业教学特写，浅暖白背景：左侧正确示范，小巧黑色无线领夹麦整齐夹在主播锁骨下方约一拳处领口位置远离下巴摩擦、柔光箱高于眼睛45度略向下照避免眼镜反白光；右侧错误示范麦贴得过近下巴衣服摩擦、光源直怼正脸导致眼镜整片刺眼白反光（打温和红叉）；无文字无水印
```

#### #104 · `adobe-after-effects-course` → `assets/illustrations/adobe-after-effects-course/01-easing-ball-spacing.webp`（16:9 · 匀速运动 vs 缓入缓出间距轨迹对比）
- **HTML 图注 `<figcaption>`**：动效有灵魂的秘密（F9 缓入缓出）：起步慢→中段快→刹车稳，绝不用死板线性关键帧
```text
极简动效设计教材级扁平矢量插画，浅暖灰纯色背景，上下两条水平黑色导轨对比一颗圆球从左向右移动的残影频闪帧间距：上排匀速运动每颗残影球间距完全等宽生硬机械；下排优雅缓入缓出运动左侧起步密集、中间飞速拉宽间距、右侧减速密集轻盈停下，旁边配柔和蓝色S型速度曲线；极度直观，无文字无水印
```

#### #105 · `adobe-after-effects-course` → `assets/illustrations/adobe-after-effects-course/02-parent-child-rig.webp`（16:9 · 父子层级绑定运动原理示意）
- **HTML 图注 `<figcaption>`**：AE 父子层级（Parenting）：绑好骨骼父子链后，只需给父层打关键帧就能带动全身联动
```text
现代动画教学扁平矢量插画，浅暖白背景 #F7F5F0，用一只可爱清晰的机械小手臂关节展示层级绑定：肩膀圆轴（父）→ 上臂连接 → 手肘圆轴（子）→ 前臂 → 手掌夹爪（孙），用柔和弧形虚线箭头表示旋转肩膀时整条手臂联动跟随，而单独转动手肘不影响肩膀；简洁清晰，无文字无水印
```

#### #106 · `adobe-after-effects-course` → `assets/illustrations/adobe-after-effects-course/03-greenscreen-keying-before-after.webp`（16:9 · 绿幕抠像前后与溢绿处理对比）
- **HTML 图注 `<figcaption>`**：绿幕抠像成败 70% 在前期：绿布打平打匀、人物离绿布至少 1.5 米防边缘溢绿
```text
左右双分屏电影后期教学对比，同一位站在均匀绿幕布前的虚拟主播模特：左侧为原始绿色背景拍摄画面（绿幕平滑无严重褶皱）；右侧干净抠出人像并丝滑置入温暖通透的现代城市落地窗虚化办公室背景中，发丝边缘干净无绿色泛边残留；极高专业度，无文字无水印
```

#### #107 · `adobe-premiere-pro-course` → `assets/illustrations/adobe-premiere-pro-course/01-five-shot-sizes.webp`（16:9 · 影视景别五级连续展示）
- **HTML 图注 `<figcaption>`**：影视剪辑五大景别节奏：远景定场、全景交代、中景互动、近景情绪、特写高潮
```text
横排5列干净统一画风的影视教学插画，浅暖白间隔，同一位站在公园长椅边的虚构角色逐级拉近：第1格远景（环境宏大人很小）、第2格全景（人物头脚完整入画）、第3格中景（腰部以上兼顾肢体）、第4格近景（胸肩以上突出表情）、第5格特写（眼部与手中咖啡细节充满画面）；极度清晰直观，无文字无水印
```

#### #108 · `adobe-premiere-pro-course` → `assets/illustrations/adobe-premiere-pro-course/02-180-degree-rule.webp`（16:9 · 180 度轴线原则防越轴俯视图）
- **HTML 图注 `<figcaption>`**：180° 轴线防穿帮铁律：双人对话时摄像机尽量留在视线轴线同一侧，避免观众方向感错乱
```text
现代电影摄影教材级3D俯视平面插画，干净浅暖灰白背景，两把相对而坐交谈的人物模型之间拉一条清晰绿色虚线（视线轴线），下方半圆绿色扇区内架设两台正常机位摄像机（左机绿勾、右机绿勾）；对面半圆淡红色警示区内画一台错误越轴机位摄像机（红叉）；一眼秒懂永不穿帮，无文字无字母无水印
```

#### #109 · `adobe-premiere-pro-course` → `assets/illustrations/adobe-premiere-pro-course/03-jcut-lcut-visual.webp`（16:9 · J-cut / L-cut 声画错位剪辑概念图）
- **HTML 图注 `<figcaption>`**：告别僵硬硬切：J-cut（声先入，引出下个画面）与 L-cut（声延后，余韵托住情绪）
```text
极简现代非线性剪辑教学扁平插画，浅暖灰白纯底，上下两段抽象彩色视频色块轨（蓝色场景A→橙色场景B）与下方波形音频轨示意错位衔接：左侧呈现音频波形提前伸入前一画面下方（声先画后），右侧呈现前一场景声音波形延续到下一画面下方（画切声延）；极简高端科技感，无文字无水印
```

#### #110 · `jianying-capcut-course` → `assets/illustrations/jianying-capcut-course/01-vertical-916-safezone.webp`（16:9 · 竖屏 9:16 短视频安全区避让示意）
- **HTML 图注 `<figcaption>`**：竖屏 9:16 剪辑避坑：关键字幕与人脸务必放进中央绿色安全区，避开右侧按钮与底部文案遮挡
```text
干净新媒体UI教学插画，暖白纯色背景 #F7F5F0，横向居中摆放3只简约现代智能手机竖屏框：左侧用柔和半透明淡红色蒙层标出短视频常见的顶栏、右侧一列圆形点赞评论按钮区与底部两行文案区遮挡范围；中间手机框用清晰淡绿色中心矩形框展示安全构图核心区；右侧手机框放置一位完美避开红区、人脸与主体居中舒适的成片示例；无文字无水印
```

#### #111 · `jianying-capcut-course` → `assets/illustrations/jianying-capcut-course/02-first-3sec-hook-compare.webp`（16:9 · 短视频前 3 秒开场对比）
- **HTML 图注 `<figcaption>`**：短视频留存生死线在前 3 秒：直接上冲突/结果特写/强视觉主体，别慢吞吞铺垫黑屏
```text
左右双分屏新媒体教学插画，干净浅暖灰白背景：左侧平淡弱开场（远距离静止模糊房间角落、主体极小毫无视觉焦点）；右侧强钩子高能开场（紧凑饱满近景特写、人物直视镜头富有表情活力、明亮主体产品突出背景柔焦）；对比强烈一目了然，无文字无水印
```

#### #112 · `jianying-capcut-course` → `assets/illustrations/jianying-capcut-course/03-subtitle-contrast-compare.webp`（16:9 · 花字字幕可读性配色对比）
- **HTML 图注 `<figcaption>`**：字幕高级感法则：宁可纯白+微黑投影或深色半透明底条，绝不用刺眼彩虹花字挡画面
```text
横排3列干净简洁平面设计教学卡片，模拟同一明亮沙滩人像底部横条区域（用干净纯色几何横条代替文字以防乱码）：左列亮黄浅色矩形条直接压在明亮沙滩上几乎融合看不清（红叉）；中列廉价高饱和彩虹边框杂乱刺眼（红叉）；右列清晰深色半透明圆角底衬托高对比纯白简洁主条带，优雅高级一目了然（绿勾）；无文字无水印
```

## Batch D4-C · 3D/Shader/OpenGL（10 张）

#### #113 · `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/02-quad-topology-vs-mess.webp`（16:9 · 良好四边面拓扑 vs 混乱三角面崩坏）
- **HTML 图注 `<figcaption>`**：3D 建模拓扑黄金原则：弯曲动画部位保持整齐四边面环线，避免细长三角面拉扯破光
```text
左右双分屏3D建模教材级等轴测插画，浅暖灰纯色背景，展示两颗完全相同的圆润3D弯管/角色肩膀模型并叠加清晰线框网格：左侧布满均匀整齐流畅环绕的四边面网格、曲率平滑反光优雅（淡绿勾号）；右侧布满混乱尖锐拉长的三角面与极点星形堆叠、表面反射明显凹凸起皱破面（淡红叉）；极专业清晰，无文字无水印
```

#### #114 · `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/03-uv-unwrapping-orange.webp`（16:9 · UV 展开橘子皮类比示意）
- **HTML 图注 `<figcaption>`**：什么是 UV 展开？就像把立体橘子皮剪开缝隙、平整摊到一张 2D 纸上画贴图
```text
现代3D图形学绝妙科普插画，干净暖白纯色背景 #F7F5F0，从左到右三步直观比喻UV展开：左侧一颗完整带经纬格子纹理的圆润橘子/地球球体；中间沿几道红色剪缝剥开的立体橙皮曲面；右侧完全平整摊铺在正方形棋盘网格面上的二维平面展开图；生动秒懂，无文字无字母无水印
```

#### #115 · `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/04-3d-three-point-studio.webp`（16:9 · 3D 场景三点布光渲染对比）
- **HTML 图注 `<figcaption>`**：Blender 渲染出片秘诀：模型再精细，缺乏主辅冷暖光和轮廓光也会像塑料白模
```text
左右双分屏高端3D静物渲染教学对比，同一尊简洁白色大理石几何石膏半身像：左侧仅有一盏正前方死白平光照射显得苍白扁平毫无立体感；右侧布置暖金主光+冷青暗部补光+身后轮廓背光，雕塑肌肉转折与边缘高光瞬间立显电影质感；无文字无水印
```

#### #116 · `spatial-3d-blender-xr` → `assets/illustrations/spatial-3d-blender-xr/05-vr-ar-mr-compare.webp`（16:9 · VR / AR / MR 三种空间计算体验对比）
- **HTML 图注 `<figcaption>`**：XR 三兄弟分工：VR 全封闭沉浸、AR 画面叠加、MR 虚实融合且互相空间遮挡
```text
横排3列现代空间计算科普扁平写实插画，浅暖白间隔：左列VR（人物戴全封闭头显完全沉浸在奇幻星空浮岛虚拟世界中看不见真实客厅）；中列AR（透过手机屏幕或轻薄眼镜在真实木桌上叠加一只悬浮半透明3D地球）；右列MR（戴透视头显在真实客厅里用手真实拨动与真实沙发相互遮挡的立体全息家具）；科技清晰绝美，无文字无水印
```

#### #117 · `graphics-shader-webgl-course` → `assets/illustrations/graphics-shader-webgl-course/02-normal-map-illusion.webp`（16:9 · 法线贴图欺骗光影凹凸对比）
- **HTML 图注 `<figcaption>`**：法线贴图魔法：不增加一个真实多边形三角面，却能靠改写像素法线朝向骗出逼真凹凸光照
```text
左右双分屏3D图形学教材渲染图，中性浅灰摄影棚背景，两块侧面边缘轮廓完全笔直平坦的低面数正方形石砖板：左侧无任何贴图显得平淡光滑一块板；右侧依然只有平直极简几何轮廓，但借助蓝紫色法线贴图欺骗光影呈现出深浅逼真凹凸不平的粗糙古老砖石缝隙质感；直观炸裂，无文字无水印
```

#### #118 · `graphics-shader-webgl-course` → `assets/illustrations/graphics-shader-webgl-course/03-gpu-render-pipeline-3d.webp`（16:9 · 顶点到片元渲染管线立体示意）
- **HTML 图注 `<figcaption>`**：GPU 渲染管线直觉：3D 顶点 → 三角形装配 → 光栅化切像素 → 片元着色打光 → 屏幕图像
```text
现代图形学教材级3D流水线等轴测插画，干净暖白纯色背景 #F7F5F0，从左到右用5座简洁悬浮玻璃工站串联三维物体变成屏幕像素的过程：3D线框网格顶点 → 几何投影变平面三角片 → 栅格化把三角形切成小方块像素格 → 给每个小像素上色打光阴影 → 输出清晰彩色电视屏幕成片；科技通透优雅，无文字无水印
```

#### #119 · `graphics-shader-webgl-course` → `assets/illustrations/graphics-shader-webgl-course/04-mipmap-aliasing-compare.webp`（16:9 · 无 Mipmap 远处摩尔纹锯齿 vs 开启平滑）
- **HTML 图注 `<figcaption>`**：Mipmap 存在意义：远处物体贴图自动切换低分辨率金字塔层级，既防摩尔纹闪烁又省显存带宽
```text
左右双分屏3D游戏路面渲染教学对比，一条向远处地平线延伸的黑白棋盘格石板长廊：左侧远处棋盘格彻底碎裂成刺眼闪烁混乱的杂色摩尔纹与锯齿雪花；右侧启用多级纹理渐远过滤（Mipmap）后远处自然平滑过渡柔和整洁无闪烁锯齿；对比极具冲击力，无文字无水印
```

#### #120 · `opengl-es-graphics-course` → `assets/illustrations/opengl-es-graphics-course/01-3d-coordinate-spaces.webp`（16:9 · 3D 坐标空间变换流水线示意）
- **HTML 图注 `<figcaption>`**：MVP 矩阵本质：局部空间 →（Model）世界空间 →（View）观察空间 →（Projection）裁剪空间
```text
现代计算机图形学3D等轴测概念插画，浅暖白纯色背景 #F7F5F0，从左到右4个悬浮半透明坐标框用柔和蓝箭串联：第1框物体自身中心独立坐标系里的小房子 → 第2框放进带树木阳光的大世界空间 → 第3框对着一台小摄像机朝向变换成相机视角 → 第4框压缩规整进标准正方体投影裁剪空间中；几何极精准美观，无文字无字母无水印
```

#### #121 · `opengl-es-graphics-course` → `assets/illustrations/opengl-es-graphics-course/02-view-frustum-culling.webp`（16:9 · 视锥体裁剪示意）
- **HTML 图注 `<figcaption>`**：视锥体裁剪（Frustum Culling）：只在镜头视野金字塔内的物体才提交 GPU 绘制，视野外一律扔掉
```text
干净3D引擎教学斜俯视插画，浅暖灰纯色背景，一台简约黑色小摄像机向前张开一座半透明浅蓝色截头金字塔视锥体：落在视锥体内部的彩色几何立方体与球体全部清晰高亮实体显示；掉在视锥体外部侧方与后方的几个灰色半透明方块表示直接被裁剪剔除不画以省性能；极清晰直观，无文字无水印
```

#### #122 · `opengl-es-graphics-course` → `assets/illustrations/opengl-es-graphics-course/03-texture-wrap-repeat-clamp.webp`（16:9 · 纹理环绕模式 Repeat/Mirror/Clamp 对比）
- **HTML 图注 `<figcaption>`**：UV 超出 [0,1] 时怎么处理？Repeat 重复平铺、Mirrored 镜像平铺、Clamp 边缘像素拉伸
```text
横排3列简洁平面设计教学插画，浅暖白纯色背景 #F7F5F0，用同一张小巧蓝色斜向箭头方砖纹理铺满一块更大的3x3大方形面板：左格Repeat直接整齐重复平铺9块相同方向方砖；中格Mirrored对称镜像翻转拼接消除接缝感；右格Clamp边缘拉伸将四周最外一行像素拉成光滑条纹延展至边界；一眼懂，无文字无水印
```

## Batch D4-D · 急救/运动/艺术/英语（28 张）

#### #123 · `first-aid-cpr-sleep-health` → `assets/illustrations/first-aid-cpr-sleep-health/05-recovery-position.webp`（16:9 · 成人复原侧卧位安全姿势示意）
- **HTML 图注 `<figcaption>`**：复原侧卧位科普：无呼吸无意识才做 CPR；仍有自主呼吸时采用稳定侧卧防呕吐物误吸并立即呼救 120
```text
医学科普级干净扁平矢量插画，柔和浅米白背景 #F7F5F0，展示一名昏迷但有正常呼吸的成年人安全平躺呈稳定侧卧复原体位：下方手臂向前平伸、上方手背垫在脸颊下方托住微仰头部保持气道通畅、上方腿屈膝90度支撑身体防止翻滚俯卧；温和专业卫生教育风，无暴露无血腥无文字无水印
```

#### #124 · `fitness-zero-to-coach` → `assets/illustrations/fitness-zero-to-coach/05-progressive-overload-stairs.webp`（16:9 · 渐进超负荷阶梯成长隐喻）
- **HTML 图注 `<figcaption>`**：健身持续进步的核心：渐进超负荷（小步微增重量/次数/质量，并穿插休息减载周）
```text
阳光现代健身科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，一座向上稳步攀升的柔和绿色与浅蓝阶梯曲线，每一阶旁配简约运动剪影符号（更小哑铃 → 稍大哑铃 → 多一组 → 更稳控制动作），途中包含一处平缓小小蓝色休息平台表示合理减载恢复，整体表达稳健科学成长而非盲目冲大重量；无文字无数字无水印
```

#### #125 · `posture-presence-course` → `assets/illustrations/posture-presence-course/05-standing-balance-posture.webp`（16:9 · 站姿重心脚底三角受力分布）
- **HTML 图注 `<figcaption>`**：站姿稳固口诀：重心均匀落在脚掌足跟-大脚趾球-小脚趾球三角支撑点，膝微松不超伸锁死
```text
运动康复科普干净扁平插画，浅米白背景 #F7F5F0，左右对称展现一双光脚足底俯视简化受力热点图（柔和绿色热区集中在足跟正中、大脚趾球与小脚趾球构成的稳定三角形三点）与旁边挺拔自然双手微垂放松站立的全身侧面轮廓；优雅科学，无文字无水印
```

#### #126 · `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/04-sandwich-color-outfit.webp`（16:9 · 三明治配色穿搭法示例）
- **HTML 图注 `<figcaption>`**：最不会出错的三明治配色法：上装（或配饰）与鞋子保持同色系呼应，中段用中性深色稳住
```text
高级极简时尚插画，浅暖白纯色背景 #F7F5F0，展示3位风格清爽的简约成人全身穿搭立绘，示范上下呼应三明治配色法则：第1位白色内搭/上衣+藏青长裤+白色板鞋；第2位驼色针织衫+深灰阔腿裤+驼色乐福鞋；第3位浅灰卫衣+黑色直筒裤+浅灰运动鞋；高级莫兰迪配色，极耐看，无文字无水印
```

#### #127 · `wardrobe-style-course` → `assets/illustrations/wardrobe-style-course/05-five-body-shapes-balance.webp`（16:9 · 常见身形穿搭平衡比例剪影）
- **HTML 图注 `<figcaption>`**：穿搭不是遮丑，而是通过版型垂坠与视觉重心平衡优化整体比例
```text
优雅简约时尚教学扁平插画，干净浅暖白背景 #F7F5F0，横排4组温和中性抽象服装廓形平衡示意：上宽下窄倒三角配阔腿裤增加下盘量感；上窄下宽梨形配明亮垫肩挺括上衣平衡视线；H型直筒身形用腰带掐出腰线弧度；苹果微圆身形用V领与垂坠直筒长外套纵向拉长；高级美观无身材焦虑无文字无水印
```

#### #128 · `abs-core-fatloss-course` → `assets/illustrations/abs-core-fatloss-course/04-body-fat-silhouette-guide.webp`（16:9 · 健康体脂率视觉变化科普参考）
- **HTML 图注 `<figcaption>`**：体脂管理科普：局部无法减脂，靠饮食温和热量缺口+力量训练+睡眠共同降低整体体脂
```text
温和科学健康科普扁平插画，干净暖白纯色背景 #F7F5F0，横排4位比例自然健康的抽象简约人形正面剪影（穿基础灰色运动短袖短裤，零夸张健美肌肉零身材羞辱），从左到右呈现皮下脂肪适度递减、腰腹线条逐渐紧致平缓的客观渐变；表达适中健康体脂最利于长期维持而非极端干瘦，无文字无数字无水印
```

#### #129 · `guitar-zero-to-pro` → `assets/illustrations/guitar-zero-to-pro/04-guitar-righthand-picking.webp`（16:9 · 吉他右手自然拨弦与手腕位置）
- **HTML 图注 `<figcaption>`**：吉他右手入门拨弦分工：大拇指管低音粗弦（6/5/4），食/中/无名指分别照看 3/2/1 弦
```text
温暖写实音乐教学特写插画，浅暖白纯色背景 #F7F5F0，微斜俯拍民谣吉他音孔右侧区域：右手手腕自然放松微拱如轻抚苹果，大拇指靠外侧自然负责上方粗弦，食指中指无名指微弯轻搭在下方细弦表面随时准备向掌心方向拨动（严格五指解剖正确无多指）；柔和自然光，无文字无水印
```

#### #130 · `piano-zero-to-pro` → `assets/illustrations/piano-zero-to-pro/04-piano-pedal-foot.webp`（16:9 · 钢琴延音踏板脚部放置示意）
- **HTML 图注 `<figcaption>`**：右脚延音踏板正确发力：脚跟落地作支点不悬空乱跺，用前脚掌轻柔控制抬放深度
```text
优雅精致音乐教育写实低机位侧面特写，浅暖米白背景 #F7F5F0，展示钢琴底部三只金属金色踏板与穿平底轻便鞋的右脚规范动作：右脚脚跟稳稳贴地作为固定支点、前脚掌轻柔稳搭在最右侧延音踏板上向下平滑微踩，左脚舒适轻放在旁侧地面保持重心稳健；高雅专业，无文字无水印
```

#### #131 · `running-zero-to-pro` → `assets/illustrations/running-zero-to-pro/01-overstride-vs-midfoot.webp`（16:9 · 跑步跨步刹车 vs 重心下方落地）
- **HTML 图注 `<figcaption>`**：跑步最常见伤膝元凶跨大步刹车：落脚点尽量靠近臀部重心正下方，微屈膝缓冲
```text
运动生物力学干净扁平矢量插画，浅米白背景 #F7F5F0，左右两位侧面奔跑人体对比：左侧错误跨大步落地，前脚远远伸在身体重心前方直膝狠踩地面（红色向后反弹阻力箭头示意膝盖受力）；右侧正确高步频短步幅，落脚点稳稳收在身体重心正下方附近、微屈膝缓冲平滑向前推进（绿色向前顺畅箭头）；无文字无水印
```

#### #132 · `running-zero-to-pro` → `assets/illustrations/running-zero-to-pro/02-running-form-chain.webp`（16:9 · 科学跑姿全身力学链侧面）
- **HTML 图注 `<figcaption>`**：高效省力跑姿五要点：眼看前方、肩沉肘屈 90°、核心稳、脚落重心下方
```text
阳光健康运动科普矢量插画，暖白纯色背景 #F7F5F0，侧面定格一名跑姿舒展流畅的成年跑者：头颈放松目视前方约15米、双肩下沉远离耳朵、肘关节自然约90度前后轻快摆动不交叉过胸中线、核心微紧微前倾、前脚掌平稳衔接蹬离；清爽优雅，无文字无水印
```

#### #133 · `running-zero-to-pro` → `assets/illustrations/running-zero-to-pro/03-dynamic-warmup-4moves.webp`（16:9 · 跑前 4 个动态热身动作连拍）
- **HTML 图注 `<figcaption>`**：跑前动态热身唤醒肌肉：先做高抬腿/后踢臀/弓步转体/提踵，再开始正式开跑（静态拉伸放跑后）
```text
2行2列清爽运动教学扁平矢量插画，浅暖白背景 #F7F5F0，展示一位年轻跑者跑前必做的4个动态热身动作：左上原地轻快高抬腿、右上后踢臀跑、左下弓步跨开配合上半身轻柔转体、右下小腿踮脚提踵激活踝关节；健康活力莫兰迪蓝橙配色，无文字无水印
```

#### #134 · `running-zero-to-pro` → `assets/illustrations/running-zero-to-pro/04-foot-arch-cushioning.webp`（16:9 · 跑鞋中底缓震与足弓受力概念）
- **HTML 图注 `<figcaption>`**：选跑鞋核心不是越软越好，而是缓震与足弓支撑均衡匹配你的体重和脚型
```text
现代运动装备科普3D剖面插画，干净浅暖灰白背景，展示一只现代慢跑鞋纵向半透明侧面剖开：厚实弹性白色发泡中底在落地受压处微微形变缓冲吸收冲击波、下方耐磨橡胶外底防滑纹路、足弓内侧温和支撑弧线与透气编织鞋面；高级清爽，无文字无品牌Logo无水印
```

#### #135 · `sports-science-rehab` → `assets/illustrations/sports-science-rehab/01-major-muscles-front-back.webp`（16:9 · 人体主要大肌群正背面科普插画）
- **HTML 图注 `<figcaption>`**：全身主要大肌群正背面分区认知：训练规划需兼顾推/拉/蹲/髋铰链前后平衡
```text
医学运动解剖科普级温和干净扁平矢量插画，暖白纯色背景 #F7F5F0，左右并排一具中性无细节脸孔的标准解剖比例人形（正面+背面），用低饱和柔和蓝橘紫绿区分各大主要肌群区块：正面突出胸大肌、三角肌、腹直肌、股四头肌；背面突出斜方肌、背阔肌、臀大肌、腘绳肌与小腿腓肠肌；优雅清晰绝无血腥，无文字无水印
```

#### #136 · `sports-science-rehab` → `assets/illustrations/sports-science-rehab/02-joint-stress-lines.webp`（16:9 · 常见易伤部位受力线科普示意）
- **HTML 图注 `<figcaption>`**：高频易伤四大关节警戒区：肩、腰、膝、踝（出现急性撕裂痛、肿胀麻木务必停练就医）
```text
运动康复科普级干净扁平矢量插画，浅米白背景 #F7F5F0，用半透明柔和橙色圆环温和标记日常运动中最容易累积劳损的4个关节部位：颈肩上背部、腰椎下背、双膝前侧、双踝跟腱，配简洁温和健康线条；专业不恐怖无文字无水印
```

#### #137 · `sports-science-rehab` → `assets/illustrations/sports-science-rehab/03-joint-mobility-arrows.webp`（16:9 · 肩髋踝三大灵活关节活动方向）
- **HTML 图注 `<figcaption>`**：科学防伤理念灵活与稳定交替：优先活动肩/胸椎/髋/踝，稳定腰椎与膝关节
```text
运动科学干净扁平矢量插画，浅暖白背景 #F7F5F0，横向3列抽象人体局部示意三大需要灵活度的关节活动弧度：左列肩关节大范围流畅画圆外展内旋；中列髋关节前屈后伸与外展打开；右列踝关节向小腿方向背屈下压滑行；清爽低饱和蓝色弧箭，无文字无水印
```

#### #138 · `sports-science-rehab` → `assets/illustrations/sports-science-rehab/04-balanced-nutrition-plate.webp`（16:9 · 运动健康均衡餐盘比例俯拍）
- **HTML 图注 `<figcaption>`**：大众营养黄金餐盘直觉：1/2 蔬菜 + 1/4 优质蛋白 + 1/4 复合碳水，搭配适量好脂肪与饮水
```text
高级干净饮食营养科普俯拍静物插画，纯浅暖白背景 #F7F5F0，一只极简白色大圆餐盘优雅划分为直观黄金比例：约一半盛满多彩新鲜西兰花彩椒菠菜叶等蔬果、约四分之一盛满鸡胸肉三文鱼豆腐鸡蛋等优质蛋白、约四分之一盛满糙米紫薯全麦主食、盘边一小碟清爽牛油果坚果优质脂肪与一杯清水；配色治愈高级，无文字无水印
```

#### #139 · `dance-zero-to-instructor` → `assets/illustrations/dance-zero-to-instructor/01-body-isolation-zones.webp`（16:9 · 舞蹈身体隔离 Isolation 三区示意）
- **HTML 图注 `<figcaption>`**：舞蹈基本功身体隔离：学会让头、胸、胯像独立积木一样互不带跑
```text
现代流行舞蹈教学干净扁平矢量插画，浅暖白背景 #F7F5F0，横排3位简约中性舞蹈剪影分别只高亮一个独立移动部位（其他部位保持静止直线）：左列仅头部左右轻巧平移；中列仅胸腔前后左右孤立滑动；右列仅胯部骨盆左右独立顶出摆动；动感干净配色，无文字无水印
```

#### #140 · `dance-zero-to-instructor` → `assets/illustrations/dance-zero-to-instructor/02-groove-knee-bounce.webp`（16:9 · 律动 Groove 重心下沉与屈膝弹性）
- **HTML 图注 `<figcaption>`**：摆脱跳舞像做广播体操的关键：全程保持微屈膝与核心弹性律动（Bounce）
```text
活力现代舞教学扁平矢量插画，浅米白背景 #F7F5F0，侧面连续3帧节奏律动动作分解：膝盖柔和微屈重心轻微下沉（吸气弹性）→ 核心微收带出自然胸腔回弹 → 再次轻盈下沉衔接下一拍，底部配简洁波浪弹性曲线表示松弛律动感而非僵硬直立；无文字无水印
```

#### #141 · `dance-zero-to-instructor` → `assets/illustrations/dance-zero-to-instructor/03-stage-formation-dots.webp`（16:9 · 团课与编舞 3 种经典队形俯视点阵）
- **HTML 图注 `<figcaption>`**：团课带教与编舞防遮挡秘诀：善用三角穿插、V 字展开与斜线错落队形
```text
极简舞台编舞教学平面插画，干净浅暖灰白背景，横向整齐展示3个矩形舞台空间内的极简圆形站位点阵（橙色代表领舞/C位，蓝色代表队员）：左格整齐交错三角形箭头阵（无遮挡视野）；中格宽阔V字展翅形；右格前后双斜线对角线层次形；极度清晰专业，无文字无数字无水印
```

#### #142 · `jump-rope-zero-to-pro` → `assets/illustrations/jump-rope-zero-to-pro/01-wrist-turn-elbow-in.webp`（16:9 · 跳绳小臂内收手腕画圆摇绳）
- **HTML 图注 `<figcaption>`**：跳绳最省力发力点：大臂贴近躯干别张开，核心稳住靠手腕画小圆甩绳
```text
活力运动科普干净扁平矢量插画，暖白纯色背景 #F7F5F0，左右正面人物跳绳对比：左侧错误示范双大臂大幅外展张开像挥大风车一样笨重甩绳（红色大圆圈警示）；右侧正确示范双大臂舒适贴近肋骨两侧、小臂微向前外伸、仅仅靠手腕轻巧画小圆摇动跳绳（绿色小圆圈箭头）；健康阳光，无文字无水印
```

#### #143 · `jump-rope-zero-to-pro` → `assets/illustrations/jump-rope-zero-to-pro/02-low-jump-midfoot-land.webp`（16:9 · 跳绳起跳高度与前脚掌着地）
- **HTML 图注 `<figcaption>`**：防膝伤防累诀窍：起跳只需刚够绳子穿过（2–4cm），前脚掌弹性轻落轻起
```text
运动科普干净侧面特写扁平插画，浅米白背景 #F7F5F0，聚焦跳绳瞬间双腿脚踝动作：微屈膝放松、身体挺直、前脚掌轻盈离地仅仅略高过贴地掠过的细绳约2到4厘米，柔和落地缓冲避免整只脚掌重重砸地；底部简洁低矮绿色弧线高度提示，无文字无数字无水印
```

#### #144 · `jump-rope-zero-to-pro` → `assets/illustrations/jump-rope-zero-to-pro/03-crossover-sequence.webp`（16:9 · 单摇转交叉摇三帧分解）
- **HTML 图注 `<figcaption>`**：花样跳绳进阶交叉摇节奏：双臂交叉务必手肘过中线贴紧身体，让绳圈足够宽敞
```text
横向3连格清晰活力运动教学插画，暖白纯色背景 #F7F5F0：第1格基础双脚单摇双手位于胯侧轻松甩绳；第2格跳绳举高将过头顶瞬间双小臂迅速在胸腹前大幅交叉抱拢形成清晰X形绳弧；第3格身体轻盈穿过绳弧底部后双臂顺势舒展回开继续平稳落地；流畅易懂，无文字无水印
```

#### #145 · `vocal-singing-zero-to-pro` → `assets/illustrations/vocal-singing-zero-to-pro/01-diaphragm-breathing.webp`（16:9 · 腹式横膈膜呼吸剖面示意）
- **HTML 图注 `<figcaption>`**：声乐呼吸根基：吸气时下肋与腹部自然膨胀（横膈膜下沉），呼气稳住匀速支撑
```text
医学声乐科普级干净半透明扁平矢量插画，浅暖白纯色背景 #F7F5F0，左右两位中性成年人简洁侧面胸腹剖面对比：左侧吸气瞬间（绿色向下箭头），浅粉色双肺舒展扩大、底部淡橘弧形横膈膜平缓向下推压、小腹与两侧下肋骨自然向外柔和撑开扩张；右侧呼气发声（柔和蓝向上箭头），横膈膜平稳向上回弹托住匀速细长气流；温和专业无血腥，无文字无水印
```

#### #146 · `vocal-singing-zero-to-pro` → `assets/illustrations/vocal-singing-zero-to-pro/02-oral-resonance-soft-palate.webp`（16:9 · 口腔软腭抬起共鸣腔体剖面）
- **HTML 图注 `<figcaption>`**：找准高位置头腔/咽腔共鸣：想象轻吸一口凉气打半个哈欠，温和抬起软腭别挤嗓子
```text
干净医学声乐科普矢量侧面剖面插画，浅米白背景 #F7F5F0，简洁温和的人头颈部内侧轮廓剖面：左侧关闭扁平压扁口腔（通道窄小浅红），右侧打哈欠般柔和抬起口腔后部软腭、舌头平稳轻放下方、打开宽敞圆润咽腔共鸣空间（泛柔和暖金气流路径）；干净专业不惊悚，无文字无水印
```

#### #147 · `vocal-singing-zero-to-pro` → `assets/illustrations/vocal-singing-zero-to-pro/03-tension-vs-relaxed-neck.webp`（16:9 · 耸肩憋气挤喉 vs 沉肩放松歌唱）
- **HTML 图注 `<figcaption>`**：保护声带红线：唱不上去时别仰头耸肩挤喉咙；出现持续声音嘶哑或疼痛立即停唱就医
```text
左右双分屏声乐教学扁平矢量插画，浅暖白背景 #F7F5F0：左侧错误高音硬喊示范（耸起双肩、伸长脖子青筋紧绷感、仰头下巴死抬、红色警示线）；右侧正确放松高音状态（双肩自然舒展下沉、下巴微收颈部垂直放松挺拔、目光平和、绿色顺畅弧线）；优雅温和，无文字无水印
```

#### #148 · `practical-english-course` → `assets/illustrations/practical-english-course/01-th-sound-mouth-profile.webp`（16:9 · 英语 th 咬舌音口型舌位侧面剖面）
- **HTML 图注 `<figcaption>`**：攻克中国人最易读错的 /θ/ 和 /ð/（think / this）：舌尖轻放上下门牙之间送气，别读成 s/z/d
```text
语言学语音教学级干净极简矢量侧面剖面插画，暖白纯色背景 #F7F5F0，简洁友好的人物下半张脸口腔内部透明剖面图：清晰展现上下两排白色门牙微微张开，柔和粉色舌尖轻轻伸出并轻触上下门牙尖端之间留出极细微气流缝隙、蓝色细箭头示意气流柔和擦过舌尖吹出；极度清晰易学，无文字无音标乱码无水印
```

#### #149 · `practical-english-course` → `assets/illustrations/practical-english-course/02-r-vs-l-tongue-position.webp`（16:9 · 英语 r 与 l 舌位区别侧面剖面）
- **HTML 图注 `<figcaption>`**：分清 /l/ 与 /r/ 关键看舌尖碰不碰上颚：L 顶上齿龈，R 卷后悬空微撮嘴
```text
左右双分屏语言学语音教学矢量剖面插画，浅暖白纯色背景 #F7F5F0，简洁温和的人脸口腔剖面对比：左侧清晰展现舌尖坚定向上顶住上门牙后方牙龈脊位置（发清晰 L 音）；右侧清晰展现舌尖向后微微卷起悬在口腔中央不碰上颚也不碰牙齿、双唇略微圆撮（发饱满 R 音）；教学神图，无文字无音标乱码无水印
```

#### #150 · `practical-english-course` → `assets/illustrations/practical-english-course/03-long-short-i-lips.webp`（16:9 · 长短元音嘴型张开放松对比）
- **HTML 图注 `<figcaption>`**：区分长紧元音 /iː/ 与短松元音 /ɪ/ 不只是拉长短：前者微笑拉紧嘴角，后者彻底放松微张
```text
左右双分屏语言学口型正面温和插画，浅暖白背景 #F7F5F0：左侧饱满微笑状嘴角明显向左右两边拉宽绷紧的口型（对应长音 /iː/ 如 sheep）；右侧明显更加放松自然、上下唇微微张开一小指宽度的休闲松弛口型（对应短松音 /ɪ/ 如 ship）；干净亲切无文字无水印
```

## P1-AI · AI与机器学习概念（14 张）

#### #151 · `cv-embodied-ai-course` → `assets/illustrations/cv-embodied-ai-course/01-det-seg-pose-compare.webp`（16:9 · 目标检测/语义分割/姿态关键点对比）
- **HTML 图注 `<figcaption>`**：CV 三大基础任务直观对比：目标检测（框）、语义/实例分割（涂轮廓）、姿态估计（连关键点）
```text
横排3列现代计算机视觉教学插画，统一街头公园同一位骑自行车的人与旁边小狗场景：左列用干净绿色/橙色细矩形边框框住人和狗；中列用柔和半透明蓝色和紫色色块精准涂满人与狗的像素轮廓掩码；右列在骑车人头肩肘髋膝脚踝处标出彩色骨骼关键点与连线；清爽科技感，无文字无数字无水印
```

#### #152 · `cv-embodied-ai-course` → `assets/illustrations/cv-embodied-ai-course/02-embodied-robot-grasp.webp`（16:9 · 具身智能机械臂视觉抓取场景）
- **HTML 图注 `<figcaption>`**：具身智能典型闭环：视觉感知物体三维位置 → 规划路径 → 机械臂抓取执行
```text
干净现代科技3D等轴测插画，浅暖白纯色背景 #F7F5F0，整洁实验桌面上方架设一台深度视觉相机向桌面红色苹果与蓝色水杯投射浅蓝扫描扇面，旁边一台白橙协作机械臂张开柔和夹爪精准沿虚线轨迹伸向苹果；体现感知-决策-执行闭环，无文字无水印
```

#### #153 · `cv-embodied-ai-course` → `assets/illustrations/cv-embodied-ai-course/03-camera-lens-distortion.webp`（16:9 · 广角桶形畸变 vs 畸变校正对比）
- **HTML 图注 `<figcaption>`**：相机标定意义：消除广角镜头的桶形/枕形畸变，避免测量与识别位置偏移
```text
左右双分屏干净摄影与视觉教学插画，浅暖白背景，拍摄同一面笔直红色砖墙与正方形窗户：左侧明显广角桶形畸变，四周直线向外鼓起弯曲像鱼眼；右侧完成相机内参畸变校正后，所有横竖砖缝与窗框恢复笔直平行；极清晰直观，无文字无水印
```

#### #154 · `ai-ml-zero-foundation` → `assets/illustrations/ai-ml-zero-foundation/01-underfit-good-overfit.webp`（16:9 · 欠拟合/恰好拟合/过拟合概念对比）
- **HTML 图注 `<figcaption>`**：机器学习最核心三态：欠拟合（没学透）、恰好拟合（抓住规律）、过拟合（死记噪音）
```text
横排3列极简温和科学科普扁平插画，浅暖白纯色背景 #F7F5F0，3张相同坐标系卡片里散布着相同趋势的圆弧形蓝色散点：左格用一条僵硬死板直线硬穿（严重欠拟合漏掉规律）；中格用一条圆润顺滑绿色弧线柔和穿过趋势中心（恰好拟合泛化好）；右格用一条极其狂躁锯齿折线死死穿连每一个噪点（严重过拟合死记硬背）；秒懂教科书级，无文字无数字无水印
```

#### #155 · `ai-ml-zero-foundation` → `assets/illustrations/ai-ml-zero-foundation/02-sup-unsup-rl-metaphor.webp`（16:9 · 监督/无监督/强化学习生活漫画比喻）
- **HTML 图注 `<figcaption>`**：三大机器学习范式生活类比：监督（有老师给答案）、无监督（自己分类）、强化（试错拿奖励）
```text
横排3列温馨简约现代扁平插画，浅暖白背景 #F7F5F0：左格老师指着红苹果和黄香蕉卡片耐心教小朋友识别（监督学习=带答案）；中格小朋友自己按形状颜色把一堆混乱水果分成三篮（无监督学习=自己找规律）；右格小狗学会坐下后主人微笑递出一块小饼干奖励（强化学习=试错+奖惩）；生动通俗，无文字无水印
```

#### #156 · `gpu-cuda-triton-infra` → `assets/illustrations/gpu-cuda-triton-infra/01-cpu-vs-gpu-factory.webp`（16:9 · CPU 少量大核 vs GPU 海量小核比喻）
- **HTML 图注 `<figcaption>`**：CPU 与 GPU 设计哲学：CPU 擅长串行复杂逻辑，GPU 擅长成千上万个简单矩阵运算同时并行
```text
左右双分屏现代科技3D等轴测概念插画，浅暖白纯色背景 #F7F5F0。左侧展示4位穿着蓝色工装、极其聪明健壮的大师傅在宽敞工坊里处理复杂精密齿轮（比喻CPU强单核低延迟）；右侧展示整齐方阵排列的数百台小巧绿色机械小帮手同步并行整齐刷涂海量小色块（比喻GPU海量并行吞吐）；绝妙视觉类比，无文字无水印
```

#### #157 · `gpu-cuda-triton-infra` → `assets/illustrations/gpu-cuda-triton-infra/02-gpu-memory-hierarchy.webp`（16:9 · GPU 显存与片上高速缓存搬运比喻）
- **HTML 图注 `<figcaption>`**：CUDA/Triton 优化精髓：计算本身很快，真正卡脖子的是反复把数据从大显存搬到算力核旁边
```text
干净科技3D等轴测科普插画，浅暖白纯色背景 #F7F5F0，用宽窄不同的仓库传送带对比计算与搬运速度：左侧一座巨大但距离较远的深蓝主仓库（显存）连着细窄长通道，右侧紧贴计算小核集群是一只极小但发光极快的金色桌面工具箱（共享内存/SRAM）配超宽高速短轨道；直观秒懂显存带宽瓶颈，无文字无水印
```

#### #158 · `rl-llm-alignment-course` → `assets/illustrations/rl-llm-alignment-course/01-agent-env-reward-loop.webp`（16:9 · 智能体-环境-奖励反馈循环）
- **HTML 图注 `<figcaption>`**：强化学习最小闭环：观察状态 → 采取动作 → 环境反馈奖励/惩罚 → 不断更新策略
```text
现代科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，中央形成一条清爽柔和圆环闭环箭头：可爱简约白色机器人（智能体）在棋盘迷宫场景（环境）里迈出一步尝试，环境返回新状态与一颗闪亮金色小星星奖励或淡灰色小圆叉惩罚，机器人不断调整策略越走越聪明；温馨高级，无文字无水印
```

#### #159 · `rl-llm-alignment-course` → `assets/illustrations/rl-llm-alignment-course/02-human-preference-alignment.webp`（16:9 · 人类偏好对齐筛选双回答示意）
- **HTML 图注 `<figcaption>`**：RLHF/DPO 对齐直觉：把「预测下一个词」塑造成更符合人类有用、无害、诚实偏好的回答
```text
干净现代扁平科普插画，浅暖白背景 #F7F5F0，一位友善评测人员站在两张并排对话气泡卡片前：左侧一张略显杂乱含红色小叉警示的灰色气泡，右侧一张整洁友好配柔和绿色大拇指点赞图标的浅蓝气泡；表达大模型通过人类偏好反馈学会更有用、诚实且安全，无文字无水印
```

#### #160 · `speech-ai-asr-tts-course` → `assets/illustrations/speech-ai-asr-tts-course/01-waveform-vs-mel-spec.webp`（16:9 · 声波波形图 vs 梅尔频谱图质感对比）
- **HTML 图注 `<figcaption>`**：语音 AI 两大输入形态：上为时域波形（响度随时间变化），下为二维频谱（频率能量分布）
```text
上下双分屏科学音频科普视觉插画，浅暖灰纯底配深邃高级视窗：上窗一条起伏清晰清爽的青蓝色一维声音振幅波形曲线；下窗一一时间对齐的彩色绚丽二维热力能量频谱图（深蓝低能量背景上泛着暖橙金黄高能量语音共振峰条纹）；高端美观，无文字无数字无水印
```

#### #161 · `speech-ai-asr-tts-course` → `assets/illustrations/speech-ai-asr-tts-course/02-mic-pop-filter-setup.webp`（16:9 · 电容麦与防喷罩正确距离示意）
- **HTML 图注 `<figcaption>`**：高质量 ASR/配音采样基础：防喷罩+保持约 10–15cm 距离，远离喷麦气流噪声
```text
左右双分屏写实录音棚教学特写，浅暖白背景：左侧正确示范黑色圆形网状防喷罩置于电容麦前约一拳间距，挡住说话者呼出的轻微气流爆破音（柔和蓝线被缓冲分散）；右侧错误示范嘴唇几乎贴死无防护麦克风网罩导致强烈气浪冲击（温和红叉）；干净专业，无文字无水印
```

#### #162 · `transformer-huggingface-course` → `assets/illustrations/transformer-huggingface-course/01-attention-threads-concept.webp`（16:9 · 注意力机制词语关联连线概念图）
- **HTML 图注 `<figcaption>`**：Self-Attention 核心直觉：每个词都会回头扫视全句，把更多“注意力连线权重”分给真正相关的词
```text
极简高端科技概念扁平插画，干净暖白纯色背景 #F7F5F0，横排摆放7颗整齐圆润的浅灰与蓝色抽象小方块（象征句子里的词元Token），其中一颗发光亮蓝方块向另外两颗相关方块优雅拉出两条粗细不同的暖金半透明发光弧线连线（粗线代表强相关，细线代表弱相关）；高端教科书封面质感，无文字无字母无水印
```

#### #163 · `transformer-huggingface-course` → `assets/illustrations/transformer-huggingface-course/02-encoder-decoder-blocks.webp`（16:9 · 编码器理解 vs 解码器生成双塔比喻）
- **HTML 图注 `<figcaption>`**：Transformer 结构直觉：Encoder 并行看懂全局语境，Decoder 像接龙一样逐个预测生成下一个 Token
```text
干净现代科技3D等轴测插画，浅暖白纯色背景 #F7F5F0，左侧一座简约透明蓝玻璃叠层塔（接收整段光带压缩理解含义），中间一条柔和金色信息桥梁，右侧一座对称暖橙玻璃叠层塔（逐块依次吐出新鲜彩色圆球）；极简高雅，无文字无字母无水印
```

#### #164 · `classic-ml-xgboost-course` → `assets/illustrations/classic-ml-xgboost-course/01-random-forest-voting.webp`（16:9 · 多棵决策树集成森林投票示意）
- **HTML 图注 `<figcaption>`**：集成学习（随机森林/XGBoost）直觉：三个臭皮匠顶个诸葛亮，多棵小树投票或接力纠错
```text
温暖清爽科学科普扁平插画，浅暖白纯色背景 #F7F5F0，左侧呈现5棵造型各异简洁清爽的几何分叉小树苗（各代表一棵弱决策树模型）分别输出不同浅色小投票圆点（4颗蓝、1颗橙），汇聚向右进入中间汇总圆盘，最终得出高置信度的饱满亮蓝结果宝石；直观生动，无文字无水印
```

## P1-BIZ · 商业/设计/电商（20 张）

#### #165 · `ui-ux-design-course` → `assets/illustrations/ui-ux-design-course/01-whitespace-good-vs-bad.webp`（16:9 · UI 排版拥挤反例 vs 留白呼吸感好例）
- **HTML 图注 `<figcaption>`**：UI 高级感第一密码：适当留白（呼吸感）不是浪费空间，而是帮用户眼睛快速抓取重点
```text
左右双分屏极简现代UI设计教学对比，纯浅灰白背景，两张模拟手机商品详情卡片（用干净灰蓝色抽象矩形色条代替文字防乱码）：左侧卡片塞满密密麻麻彩色色块与刺眼边框毫无缝隙喘不过气（淡红叉）；右侧卡片克制使用大片柔和留白、清晰大图与清爽有序留白间距显得高级优雅（淡绿勾）；无文字无水印
```

#### #166 · `ui-ux-design-course` → `assets/illustrations/ui-ux-design-course/02-visual-hierarchy-scale.webp`（16:9 · 视觉层级主次大小对比）
- **HTML 图注 `<figcaption>`**：建立一眼扫清的视觉层级：靠字号大小、字重粗细、颜色对比与间距，而不是所有东西都加粗放大
```text
左右双分屏现代UI设计教育卡片，浅暖白背景：左侧3条横排矩形内容条完全同样大小同样深浅灰度让人不知道先看谁；右侧形成鲜明清晰三级金字塔层级——顶部宽阔深蓝主视觉标题块、中部温和中等副块、底部轻盈浅灰辅助块与一枚醒目橙色主按钮；清晰教科书级，无文字无水印
```

#### #167 · `ui-ux-design-course` → `assets/illustrations/ui-ux-design-course/03-grid-alignment-consistency.webp`（16:9 · 栅格对齐与圆角统一规范对比）
- **HTML 图注 `<figcaption>`**：界面显得“专业还是山寨”，往往就差在统一栅格、间距倍数（4/8px）与一致圆角规范
```text
左右双分屏干净UI规范教学插画，浅暖灰纯色背景，展示一组6张卡片列表：左侧卡片参差不齐、圆角有尖有圆毫无规律（淡红叉）；右侧叠加极细淡青色4列垂直对齐栅格辅助线，所有卡片严格左右齐平、间距相等、圆角一致和谐（淡绿勾）；极度舒适，无文字无水印
```

#### #168 · `ui-ux-design-course` → `assets/illustrations/ui-ux-design-course/04-color-60-30-10-rule.webp`（16:9 · 60-30-10 黄金配色比例示例）
- **HTML 图注 `<figcaption>`**：永不翻车的界面配色比例：60% 中性主背景 + 30% 辅助结构色 + 10% 行动点缀色（CTA）
```text
极简高级平面设计教学插画，暖白纯色背景 #F7F5F0，上方展示三条优雅圆角比例色带（60%柔和温暖浅米白主背景色、30%沉稳深雾霾蓝辅助框架色、10%明亮活力暖橙点缀按钮色），下方展示一张按此比例优雅配色的简约网页UI模型样机；耐看高级，无文字无数字无水印
```

#### #169 · `cross-border-ecommerce-course` → `assets/illustrations/cross-border-ecommerce-course/01-crossborder-logistics-flow.webp`（16:9 · 跨境电商头程海空运与海外仓尾程全景）
- **HTML 图注 `<figcaption>`**：跨境电商典型履约链路：国内集货质检 → 头程海运/空运 → 清关入海外仓 → 尾程本地派送
```text
现代商业科普3D等轴测全景插画，干净浅暖白纯色背景 #F7F5F0，从左到右一条流畅浅蓝航线串联跨境出海履约全链路：整洁国内打包仓库 → 集装箱货车驶向港口巨轮/货运飞机 → 跨洋飞跃大海 → 目标国海外现代化立体仓（FBA风格）→ 白色快递小货车送达温馨外国独栋住宅门前；高级商业图鉴风，无文字无Logo无水印
```

#### #170 · `cross-border-ecommerce-course` → `assets/illustrations/cross-border-ecommerce-course/02-global-aesthetic-contrast.webp`（16:9 · 不同海外市场审美风格对比）
- **HTML 图注 `<figcaption>`**：出海切忌一套图打天下：主图构图、配色情绪与场景模特需本地化贴合目标市场审美
```text
横排3列现代电商包装与视觉设计对比插画，干净浅灰白背景，展示同一瓶简约透明精华护肤品在3种文化偏好下的海报风格：左列欧美极简留白自然大地绿植风；中列日韩清新通透粉白水润极简风；右列东南亚明亮热烈热带高饱和暖黄橙活力风；高端商业感，无文字无水印
```

#### #171 · `cross-border-ecommerce-course` → `assets/illustrations/cross-border-ecommerce-course/03-packaging-protection-drop.webp`（16:9 · 跨境长途运输缓冲包装对比）
- **HTML 图注 `<figcaption>`**：降低跨境长途破损与高额退货损失：预留缓冲填充并做好箱体防潮封箱与跌落保护
```text
左右双分屏工业电商包装教学插画，暖白纯色背景 #F7F5F0：左侧薄纸箱空荡无填充玻璃瓶晃动易碎裂（淡红叉）；右侧厚实五层瓦楞纸箱内嵌入饱满缓冲气泡柱/EVA泡沫牢牢固定商品四角护边防护到位（淡绿勾）；实用直观，无文字无水印
```

#### #172 · `domestic-ecommerce-course` → `assets/illustrations/domestic-ecommerce-course/01-detail-page-visual-flow.webp`（16:9 · 电商详情页长屏叙事结构概念）
- **HTML 图注 `<figcaption>`**：高转化详情页叙事节奏：痛点场景吸引 → 核心卖点 → 对比信任 → 细节品质 → 包装售后保障
```text
干净商业电商教学3D展示插画，浅暖灰白背景，横排5块倾斜悬浮的手机竖屏模块用柔和向右虚线串联（从左到右展现转化说服节奏）：①吸睛痛点开场场景 → ②核心功能拆解特写 → ③前后效果对比图 → ④材质细节工艺微距 → ⑤安心质检包装发货图；无文字无水印
```

#### #173 · `domestic-ecommerce-course` → `assets/illustrations/domestic-ecommerce-course/02-warehouse-packing-station.webp`（16:9 · 电商整洁打包发货工作台全景）
- **HTML 图注 `<figcaption>`**：小团队发货提效要点：SKU 固定库位+先进先出+打包秤检与电子面单一体流
```text
现代商业科普3D等轴测插画，干净暖白纯色背景 #F7F5F0，一间井井有条的小型电商发货工作室：蓝色周转货架整齐分区存放SKU纸箱、宽敞打包台配胶带封箱器与电子秤、热敏面单打印机、已打包贴好纯白空白面单的整齐快递箱区；温暖高效，无文字无水印
```

#### #174 · `domestic-ecommerce-course` → `assets/illustrations/domestic-ecommerce-course/03-content-to-private-domain.webp`（16:9 · 公域引流到私域复购漏斗生态）
- **HTML 图注 `<figcaption>`**：国内电商增长飞轮：公域内容获客 → 首单体验交付 → 守规沉淀私域服务与复购
```text
温和清爽现代商业概念扁平矢量插画，浅暖白背景 #F7F5F0，左侧广阔淡蓝色波浪区象征公域内容流量（短视频/搜索/直播符号图标），经过中间精致漏斗筛选转化为右侧温暖金色小花园内相互信任复购的会员客户群；简洁高级，无文字无水印
```

#### #175 · `ai-livestreaming-course` → `assets/illustrations/ai-livestreaming-course/01-ai-avatar-studio-setup.webp`（16:9 · 数字人直播与绿幕采集硬件拓扑）
- **HTML 图注 `<figcaption>`**：实时互动直播与数字人硬件底座：稳定采集画面 + 算力主机 + 双屏监控与合规审核值守
```text
现代科技3D等轴测科普插画，浅暖白纯色背景 #F7F5F0，清晰展示合规数字人直播/实拍推流工作站硬件外观连接：整洁平直绿幕背景布、专业柔光灯、桌上高清摄像头/采集盒通过简洁数据线连接双屏显示器主机电脑与监听耳机；科技专业清爽，无文字无水印
```

#### #176 · `ai-livestreaming-course` → `assets/illustrations/ai-livestreaming-course/02-ai-label-compliance-frame.webp`（16:9 · AI 直播画面合规标识预留位示意）
- **HTML 图注 `<figcaption>`**：AI 数字人直播合规红线：须取得真人肖像/声音书面授权，并按平台要求显式标注 AI 生成标识
```text
干净商业UI合规教学插画，暖白纯色背景 #F7F5F0，居中竖屏智能手机画面内一位礼貌虚拟数字人主播微笑讲解，画面顶部角落特意用一只醒目但克制的浅青色胶囊角标位提示清晰标示AI生成标识，底部干净展示商品小卡框（均无乱码文字）；传递合法透明原则，无文字无水印
```

#### #177 · `ecommerce-zero-to-pro` → `assets/illustrations/ecommerce-zero-to-pro/01-ecommerce-full-chain.webp`（16:9 · 电商选品到复购全链路立体全景）
- **HTML 图注 `<figcaption>`**：电商底层万能公式：好品打底 + 算清毛利账 + 精准流量 + 转化承接 + 履约复购
```text
现代商业科普3D等轴测插画，浅暖白纯色背景 #F7F5F0，一条柔和金色路径依次串联6座精致微缩岛屿：放大镜选品调研 → 工厂货源仓库 → 亮丽线上店铺橱窗 → 放大喇叭流量推广 → 购物车微笑下单 → 礼盒快递送达复购闭环；清新高级，无文字无水印
```

#### #178 · `ecommerce-zero-to-pro` → `assets/illustrations/ecommerce-zero-to-pro/02-unit-economics-balance.webp`（16:9 · 电商利润成本算账天平概念）
- **HTML 图注 `<figcaption>`**：新手开店防亏第一课：算净利不能只看售价减进价，必须扣净运费、佣金、推广与退货损耗
```text
干净现代商业财务扁平矢量插画，浅暖白纯色背景 #F7F5F0，一座精致金属天平左右平衡展示：左侧托盘放一枚亮金收入金币袋，右侧托盘整齐分层叠放4种柔和彩色积木（采购货值、物流打包、平台扣点与广告推广、退货损耗），旁边留出一小块闪亮绿色净利润宝石；一眼看懂赚不赚钱，无文字无水印
```

#### #179 · `product-manager-course` → `assets/illustrations/product-manager-course/01-user-journey-map-scene.webp`（16:9 · 用户旅程体验波浪曲线概念）
- **HTML 图注 `<figcaption>`**：用户旅程地图核心：抓住用户在全流程中最皱眉的痛点低谷，往往就是产品最大突破口
```text
温馨现代产品设计扁平插画，浅暖白纯色背景 #F7F5F0，从左到右5个简约场景图标沿一条平滑起伏的情绪波浪线排开（发现好奇 → 对比犹豫 → 遇到卡点皱眉低谷红色小点 → 顺畅支付开心回升 → 收到惊喜笑脸高潮）；极简优雅，无文字无水印
```

#### #180 · `product-manager-course` → `assets/illustrations/product-manager-course/02-bad-vs-good-ux-door.webp`（16:9 · 糟糕体验 vs 直观好体验生活隐喻）
- **HTML 图注 `<figcaption>`**：诺曼门启示：好产品不用写厚厚的说明书，造型本身就自然暗示该怎么用（可供性）
```text
左右双分屏幽默智慧的设计科普插画，浅暖白纯色背景 #F7F5F0：左侧一扇同时装了把手又不知道该推还是拉让人困惑的门（淡红问号警示）；右侧一扇极简清晰的玻璃门推侧只装宽扁平金属推板、拉侧才装竖把手一眼不用思考就知道怎么开门（淡绿勾）；致敬设计心理学，无文字无水印
```

#### #181 · `supply-chain-lean-qa` → `assets/illustrations/supply-chain-lean-qa/01-smart-warehouse-flow.webp`（16:9 · 现代智能仓库动线全景）
- **HTML 图注 `<figcaption>`**：仓储高效秘密：入库→上架→拣货→复核→出库尽量形成U型或直线单向流，减少无效走动
```text
高端现代供应链科普3D等轴测插画，干净浅暖白纯色背景 #F7F5F0，整洁明亮立体物流仓：左侧货车入库收货质检区 → 中央高层蓝橙色标准托盘货架配AGV搬运机器人沿着浅绿色整齐地面导引路径行驶 → 右侧拣选复核发货月台装车出库；工业美学一流，无文字无水印
```

#### #182 · `supply-chain-lean-qa` → `assets/illustrations/supply-chain-lean-qa/02-5s-workshop-compare.webp`（16:9 · 5S 整理整顿前后车间工作台对比）
- **HTML 图注 `<figcaption>`**：精益制造第一步 5S：整理、整顿、清扫、清洁、素养——一眼看出少了哪件工具、哪里异常
```text
左右双分屏现代精益制造教学插画，浅暖白背景：左侧工作台杂乱无章工具混堆电线缠绕地上油渍箱子挡道（淡红叉）；右侧推行5S后工具整齐挂在形迹看板上、地面划有清晰黄黑安全定置线、物品分类明亮洁净井然有序（淡绿勾）；效果震撼，无文字无水印
```

#### #183 · `pmp-agile-presales-course` → `assets/illustrations/pmp-agile-presales-course/01-agile-sprint-kanban.webp`（16:9 · 敏捷迭代看板团队协作场景）
- **HTML 图注 `<figcaption>`**：敏捷 Sprint 精髓：把大项目切成 1–2 周可演示的小增量，靠透明看板与高频复盘快速纠偏
```text
温暖现代职场协作扁平插画，浅暖白纯色背景 #F7F5F0，3位充满活力的团队成员围站在清爽整洁的磁吸白板看板前讨论粘贴便利贴（看板整齐分为3竖列，彩色极简无文字小卡片依次从左向右移动推进），象征小步快跑持续交付反馈，无文字无水印
```

#### #184 · `writing-ip-indie-global` → `assets/illustrations/writing-ip-indie-global/01-creator-workbench-funnel.webp`（16:9 · 独立创作者内容沉淀与出海工作台）
- **HTML 图注 `<figcaption>`**：深度写作与出海 IP 底层逻辑：从真实解决小问题出发，长期沉淀可搜索、可复利的高信噪比资产
```text
温馨精致现代极简插画，浅暖白纯色背景 #F7F5F0，阳光洒在整洁木质书桌上：一台笔记本电脑、一本打开的手写灵感笔记、一杯冒热气的咖啡、一盆小绿植，窗外隐约浮现连接全球几座柔和抽象气泡小岛的细弧线，传达安静持续输出长期复利，无文字无水印
```

## P1-CLIENT · 引擎/移动端/无线（24 张）

#### #185 · `unity-3d-course` → `assets/illustrations/unity-3d-course/01-3d-gizmo-axes.webp`（16:9 · 3D 场景移动/旋转/缩放 Gizmo 轴示意）
- **HTML 图注 `<figcaption>`**：3D 引擎通用三件套变换轴：位移（箭头）、旋转（圆环）、缩放（方块），红 X / 绿 Y / 蓝 Z
```text
横排3列干净3D游戏引擎教学插画，柔和浅暖灰纯色背景，中央同一个精致灰白立方体分别叠加红绿蓝三轴操作手柄：左列直线箭头平移手柄、中列三维圆形彩环旋转手柄、右列末端小方块缩放手柄（严格红X绿Y蓝Z清晰区分）；干净科技感，无文字无字母无水印
```

#### #186 · `unity-3d-course` → `assets/illustrations/unity-3d-course/02-baked-vs-realtime-light.webp`（16:9 · 实时光照硬阴影 vs 全局光照烘焙柔光）
- **HTML 图注 `<figcaption>`**：移动端性能优化秘诀：静态建筑优先烘焙光照贴图（Lightmapping），动态角色才走实时阴影
```text
左右双分屏高端3D游戏室内场景教学对比，同一间极简白墙带彩窗木桌的房间：左侧仅实时直射光导致阴影死黑一片、白墙毫无环境反光发冷死板；右侧开启全局光照烘焙后阳光反弹柔和染亮墙角、接触处呈现细腻温润软阴影极具沉浸质感；无文字无水印
```

#### #187 · `unity-3d-course` → `assets/illustrations/unity-3d-course/03-rigidbody-collider-wire.webp`（16:9 · 真实模型与透明绿框物理碰撞体对比）
- **HTML 图注 `<figcaption>`**：游戏物理性能黄金法则：渲染模型可以精细，物理碰撞器（Collider）一定要简化成盒/球/胶囊
```text
干净游戏开发教学3D插画，浅暖灰白背景，展示一棵精密复杂的树形游戏模型与一只木桶，外侧各自紧密包裹一层极简半透明亮绿色几何胶囊体/圆柱体线框（清晰表明物理计算只算简单几何框而不是成千上万三角面）；一眼秒懂，无文字无水印
```

#### #188 · `android-app-zero-to-pro` → `assets/illustrations/android-app-zero-to-pro/01-android-nav-patterns.webp`（16:9 · Android 底部导航栏与侧边抽屉概念）
- **HTML 图注 `<figcaption>`**：Android 现代导航选型：核心 3–5 栏放底部 NavigationBar，复杂/多层级菜单放 Drawer 或子页
```text
左右双分屏现代极简移动端UI设计教学插画，浅暖白纯色背景 #F7F5F0，两只简洁圆角现代智能手机样机：左侧清晰展示底部高亮三枚极简图标标签栏切换不同色块页面（适合3–5个高频主页面）；右侧展示从左边缘滑出的半透明简洁侧边抽屉面板（适合低频功能与设置）；干净高雅，无文字无水印
```

#### #189 · `android-app-zero-to-pro` → `assets/illustrations/android-app-zero-to-pro/02-compose-state-recomposition.webp`（16:9 · Compose 状态驱动 UI 单向数据流概念）
- **HTML 图注 `<figcaption>`**：Jetpack Compose 核心哲学：UI = f(State)——状态一变，只智能重组受影响的局部界面节点
```text
干净现代软件工程扁平科普插画，浅暖白纯色背景 #F7F5F0，形成简洁柔和循环箭头：左侧一颗闪亮橙色数据状态水晶球（State），向右发出光线刷新手机屏幕上亮起的对应蓝色局部卡片模块（只局部发光不重绘整屏），点击卡片按钮后沿底部回流箭头触发事件更新水晶球；极其直观，无文字无水印
```

#### #190 · `android-custom-view-course` → `assets/illustrations/android-custom-view-course/01-android-draw-layers.webp`（16:9 · 自定义 View 测量-布局-绘制立体叠层）
- **HTML 图注 `<figcaption>`**：自定义 View 三大流程立体直觉：Measure 定大小 → Layout 定位置 → Draw 画像素
```text
高端软件架构3D等轴测插画，浅暖白纯色背景 #F7F5F0，从下到上倾斜悬浮3张透明玻璃画板呈现Android绘制流程：底层蓝色网格标尺框（测量宽高尺寸）、中层绿色对齐坐标方块（决定摆放位置）、顶层精致彩色圆形进度条与图标渲染成片（真正画到Canvas上）；干净科技感，无文字无水印
```

#### #191 · `android-custom-view-course` → `assets/illustrations/android-custom-view-course/02-touch-dispatch-tree.webp`（16:9 · 点击事件树形传递与拦截示意）
- **HTML 图注 `<figcaption>`**：事件分发核心直觉：父容器先向下询问分发（可中途拦截），子 View 不消费再沿原路冒泡回传
```text
干净现代扁平矢量科技插画，浅暖白背景 #F7F5F0，展示一只手指轻触层层嵌套的透明彩色UI卡片叠层（外层容器→中层列表→内层按钮），一枚柔和亮橙色发光脉冲小圆点沿向下虚线箭头层层试探传入内层按钮，若未处理再沿回弹箭头向上返回；直观秒懂，无文字无水印
```

#### #192 · `apple-dev-course` → `assets/illustrations/apple-dev-course/01-ios-safe-area-island.webp`（16:9 · iOS 刘海/灵动岛与底部 Home 条安全区）
- **HTML 图注 `<figcaption>`**：iOS 全面屏适配底线：关键交互按钮和文字务必避开顶部状态栏/灵动岛与底部 Home Indicator 安全区
```text
极简高级移动端UI设计教学插画，浅暖白纯色背景 #F7F5F0，并排两只现代化全面屏圆角智能手机轮廓：顶部黑色胶囊区与底部细长横条区用柔和淡红阴影警示不可放置关键按钮，中间宽敞矩形区域用干净淡绿边界表示核心安全内容区；精致优雅，无文字无水印
```

#### #193 · `apple-dev-course` → `assets/illustrations/apple-dev-course/02-swiftui-declarative-cards.webp`（16:9 · iOS 层次感圆角卡片与毛玻璃空间视觉）
- **HTML 图注 `<figcaption>`**：现代 iOS 视觉气质：克制的层级留白、连续圆角（Continuous Corner）、轻柔阴影与磨砂玻璃层次
```text
高端现代苹果风UI设计展示3D插画，柔和浅蓝渐变背景上优雅悬浮3张圆角细腻卡片：最下层柔和色彩壁纸、中层半透明磨砂毛玻璃导航面板与精致简洁阴影按钮、顶层高清晰头像圆徽与进度微条；极简现代美学，无文字无水印
```

#### #194 · `av-ffmpeg-webrtc-course` → `assets/illustrations/av-ffmpeg-webrtc-course/01-chroma-subsampling-compare.webp`（16:9 · 色度抽样 4:4:4 vs 4:2:0 细线条边缘对比）
- **HTML 图注 `<figcaption>`**：为什么压缩视频看字幕容易边缘发糊？人眼对亮度敏感对色度迟钝，4:2:0 扔掉了 3/4 色度信息
```text
左右双分屏视频工程微距教学对比，纯深灰背景上放大显示极细亮红色斜向细线条压在纯净青蓝色底色上：左侧4:4:4无损色彩边缘极其锐利干净清晰；右侧4:2:0色度减半压缩边缘出现明显轻微锯齿模糊发虚色块渗透；视觉极具说服力，无文字无数字无水印
```

#### #195 · `av-ffmpeg-webrtc-course` → `assets/illustrations/av-ffmpeg-webrtc-course/02-ipb-frame-compression.webp`（16:9 · 视频 I 帧/P 帧/B 帧压缩概念示意）
- **HTML 图注 `<figcaption>`**：视频体积变小 100 倍的秘密：关键帧（I）存全图，中间预测帧（P/B）只存“哪里动了”的差值
```text
干净现代视频编码科普插画，浅暖白纯色背景 #F7F5F0，横排5格电影帧胶片示意一个奔跑小狗：第1格（I帧）完全清晰饱满全彩色完整画面；第2-4格（P/B帧）呈半透明淡灰背景仅高亮小狗移动腿部与耳朵的彩色差异轮廓与指向前后的微小移动箭头；第5格再次出现饱满全彩关键帧；绝妙秒懂，无文字无字母无水印
```

#### #196 · `bluetooth-wifi-wireless-course` → `assets/illustrations/bluetooth-wifi-wireless-course/01-wifi-24g-vs-5g-walls.webp`（16:9 · 2.4GHz 穿墙远 vs 5GHz 速率快距离短对比）
- **HTML 图注 `<figcaption>`**：Wi-Fi 频段选择直觉：隔墙多求稳定连 2.4GHz，客厅近距要高速低延迟连 5GHz
```text
左右双分屏现代家居网络科普3D俯斜剖面插画，浅暖白背景：左侧路由器发出柔和绿色长波信号轻松穿透两堵室内墙抵达远端卧室手机（距离远覆盖广）；右侧路由器发出明亮高密度蓝色短波信号在客厅极速明亮覆盖但穿过厚墙后明显衰减变淡（速率极高但穿墙弱）；极度直观，无文字无数字无水印
```

#### #197 · `bluetooth-wifi-wireless-course` → `assets/illustrations/bluetooth-wifi-wireless-course/02-ble-broadcast-devices.webp`（16:9 · 低功耗蓝牙 BLE 周边广播生活场景）
- **HTML 图注 `<figcaption>`**：BLE 低功耗蓝牙生态：周期性极短广播+睡眠省电，一颗纽扣电池就能让传感器工作半年到一年
```text
温暖清新现代科技扁平插画，浅暖白纯色背景 #F7F5F0，中央一只简约智能手机散发温和极细的淡蓝色环形蓝牙脉冲涟漪，轻巧连接周围几件低功耗无线小设备：智能手环、无线蓝牙耳机、家用温湿度小圆盘、体脂秤与智能门锁；清爽亲切，无文字无水印
```

#### #198 · `car-projection-dev-course` → `assets/illustrations/car-projection-dev-course/01-phone-to-car-projection.webp`（16:9 · 手机投屏车载中控双屏协同示意）
- **HTML 图注 `<figcaption>`**：车载投屏本质：算力与账号留在手机，车机负责安全大屏显示、方向盘按键与原车音响输出
```text
现代智能出行科普3D等轴测插画，浅暖灰白背景，展示驾驶台优雅宽屏中控屏与旁边架置的智能手机之间通过柔和发光无线浅蓝流光丝带实时同步简洁地图导航路径与音乐控制卡片，无复杂杂乱文字，极简现代，无文字无水印
```

#### #199 · `car-projection-dev-course` → `assets/illustrations/car-projection-dev-course/02-driver-glance-safety.webp`（16:9 · 车载交互低头分心风险与语音优先）
- **HTML 图注 `<figcaption>`**：车载 App 开发头号红线：大按键、少层级、语音优先，严禁把手机刷视频/密文字 UI 直接搬上车机
```text
左右双分屏交通安全科普扁平插画，浅暖白背景：左侧驾驶员长时间低头盯着下方手机小屏导致前方视野盲区警告（淡红警示）；右侧驾驶员双手稳握方向盘平视前方路面，通过车机简洁声波图标语音完成导航交互（淡绿安全）；温和醒目，无文字无水印
```

#### #200 · `cocos-creator-38` → `assets/illustrations/cocos-creator-38/01-9slice-sprite-scaling.webp`（16:9 · 普通拉伸变形 vs 九宫格不失真缩放对比）
- **HTML 图注 `<figcaption>`**：游戏 UI 必备「九宫格切片」：锁定四角圆角不变形，只拉伸中间平滑边条，一张图通吃多种尺寸
```text
左右双分屏干净游戏UI教学插画，浅暖灰纯色背景，展示同一个圆角带精致描边按钮从正方形拉宽成长条按钮：左侧普通粗暴拉伸导致左右圆角被压扁成难看尖椭圆形变粗变形（淡红叉）；右侧叠加浅蓝九宫格井字虚线保护四角不变形、仅平滑拉伸中间区域呈现完美圆角（淡绿勾）；极度直观，无文字无水印
```

#### #201 · `cocos-creator-38` → `assets/illustrations/cocos-creator-38/02-parallax-scrolling-layers.webp`（16:9 · 2D 横版游戏视差滚动多层景深）
- **HTML 图注 `<figcaption>`**：2D 游戏立出空间立体感的秘诀「视差滚动」：远景慢移、近景快移，瞬间产生纵深感
```text
精致优雅2D横版卷轴游戏教学3D分层插画，浅暖白背景，从后到前错落悬浮4层半透明景深平面：最远处缓慢移动的浅灰蓝雪山天空层、中远景中速移动的雾蓝森林轮廓层、中景正常速度的彩色小屋树林层、前景飞速掠过的明亮绿草丛与小路层（底部配有长短不等向右运动速度箭头）；绝美直观，无文字无水印
```

#### #202 · `harmonyos-arkts-course` → `assets/illustrations/harmonyos-arkts-course/01-harmony-multidevice-eco.webp`（16:9 · 鸿蒙一次开发多端部署生态场景）
- **HTML 图注 `<figcaption>`**：HarmonyOS 生态核心优势：一套工程架构适配手机、平板、穿戴与车机多种屏幕断点
```text
现代清爽科技产品3D展陈插画，浅暖白纯色背景 #F7F5F0，和谐摆放4台呈现同一套柔和蓝白卡片界面自适应排布的现代智能终端：智能手表圆屏（单列极简）、竖屏智能手机（双列紧凑）、横屏平板电脑（分栏舒展）、宽屏车载中控（大图标横排），中间用柔和流光细弧串联；高端干净，无文字无品牌Logo无水印
```

#### #203 · `harmonyos-arkts-course` → `assets/illustrations/harmonyos-arkts-course/02-stage-ability-lifecycle.webp`（16:9 · 应用前后台切换与内存回收概念插画）
- **HTML 图注 `<figcaption>`**：理解应用生命周期：切后台及时暂停动画/释放传感器，避免被系统杀掉或白白耗电
```text
干净现代科技扁平矢量插画，浅暖白背景 #F7F5F0，横向柔和闭环展示一个圆角应用小卡片在不同状态间平滑流转：亮丽全彩前台运行态（小太阳图标）→ 半透明淡蓝后台挂起态（月亮图标）→ 优雅收纳休眠进小型收纳盒（释放内存）→ 点击瞬间无缝唤醒恢复；简洁清晰，无文字无水印
```

#### #204 · `harmonyos-flutter-course` → `assets/illustrations/harmonyos-flutter-course/01-adaptive-breakpoints-layout.webp`（16:9 · 响应式断点布局三屏自动变换）
- **HTML 图注 `<figcaption>`**：跨端布局核心思维：忘掉写死像素，用弹性权重、安全边距与宽度断点驱动自然流式重排
```text
干净现代UI设计教学插画，暖白纯色背景 #F7F5F0，横向展示同一款极简内容App界面在窄手机（1列竖排卡片）、竖折叠屏（2列均衡网格）、宽屏平板（左侧导航+右侧主详情双栏）三种宽度下的丝滑自适应重排；高级克制配色，无文字无水印
```

#### #205 · `harmonyos-flutter-course` → `assets/illustrations/harmonyos-flutter-course/02-cross-platform-bridge-concept.webp`（16:9 · 一套 UI 代码驱动多平台渲染隐喻）
- **HTML 图注 `<figcaption>`**：跨平台开发本质权衡：共享业务与 UI 省力提效，但相机/蓝牙/推送等系统特性仍需对接各端原生能力
```text
现代软件工程3D等轴测概念插画，浅暖白背景 #F7F5F0，上方一颗精致发光统一蓝宝石模块通过优雅三条平滑导管分别浇灌向下方手机、平板与桌面显示器的画面输出端，象征统一逻辑与自绘/原生组件协同；干净专业，无文字无水印
```

#### #206 · `ios-custom-view-course` → `assets/illustrations/ios-custom-view-course/01-calayer-shadow-clip-tree.webp`（16:9 · CALayer 圆角阴影裁剪立体叠层）
- **HTML 图注 `<figcaption>`**：iOS 经典坑：同时开圆角裁剪（masksToBounds）与外部阴影会把阴影切掉，通常用外阴影容器+内裁剪双层解耦
```text
高端iOS图形学3D等轴测插画，浅暖白纯色背景 #F7F5F0，上下微距悬浮3张透明层级玻璃卡片：底层投影软阴影轮廓层、中层圆角边框底色层、顶层精致彩色图像裁剪内容层，左侧另一小对比示意把圆角图片裁剪强行套在外框上误把外部投影切掉（淡红叉）；极专业直观，无文字无水印
```

#### #207 · `ios-custom-view-course` → `assets/illustrations/ios-custom-view-course/02-vector-bezier-coregraphics.webp`（16:9 · Core Graphics 路径绘制与渐变进度环）
- **HTML 图注 `<figcaption>`**：自定义圆环/仪表核心：先设画笔线宽与圆头端点，再按百分比角度计算起止弧度绘路径
```text
极简精致现代设计教学插画，浅暖白背景 #F7F5F0，呈现一只圆润科技感半透明渐变色环形仪表进度条正在由一段柔和发光曲线逐步沿圆周绘制合拢，边缘伴随柔和圆头端点与极简刻度点；美观优雅，无文字无数字无水印
```

#### #208 · `flutter-dart-course` → `assets/illustrations/flutter-dart-course/01-flutter-widget-tree-3d.webp`（16:9 · Flutter Widget 树叠层嵌套立体概念）
- **HTML 图注 `<figcaption>`**：Flutter 一切皆 Widget：界面像搭透明乐高一样层层嵌套组合（Padding 包 Row 包 Icon）
```text
现代软件工程3D等轴测概念插画，浅暖白纯色背景 #F7F5F0，一座精致通透的积木式倒置树形嵌套结构（顶层透明外框包裹列布局，中层分叉出图标圆球卡片与彩色文字色块条，最外侧映射到一只简洁智能手机界面）；配色清爽高级，无文字无水印
```

## P1-DEV · 前端布局与视口（3 张）

#### #209 · `css-modern-layout-course` → `assets/illustrations/css-modern-layout-course/01-flexbox-axes-3d.webp`（16:9 · Flexbox 主轴与交叉轴立体概念）
- **HTML 图注 `<figcaption>`**：Flexbox 记住两条轴就够了：主轴方向用 justify-content，交叉轴对齐用 align-items
```text
极简现代前端教学3D等轴测插画，浅暖白纯色背景 #F7F5F0，一个浅灰透明矩形容器内整齐排布4颗圆润亮蓝小积木块，一根粗壮明亮橙色长箭头横向贯穿表示主轴流动方向，一根柔和细青色垂直箭头纵向穿过表示交叉轴对齐方向；极其清晰清爽，无文字无字母无水印
```

#### #210 · `css-modern-layout-course` → `assets/illustrations/css-modern-layout-course/02-css-grid-2d-bento.webp`（16:9 · CSS Grid 二维网格与 Bento 便当盒布局）
- **HTML 图注 `<figcaption>`**：Flex 管一维排队，Grid 管二维地基：跨行跨列 Bento 便当盒排版是现代响应式杀手锏
```text
高级现代UI设计教学插画，暖白纯色背景 #F7F5F0，一座优雅精致的圆角Bento便当盒二维网格排版框架：跨两列的大主打卡片、竖跨两行的修长卡片与几枚规整正方形小卡片严丝合缝卡进淡淡虚线网格线内；极简高级科技感，无文字无水印
```

#### #211 · `mobile-h5-course` → `assets/illustrations/mobile-h5-course/01-mobile-viewport-safearea.webp`（16:9 · 移动端 H5 视口与底部虚拟按键避让）
- **HTML 图注 `<figcaption>`**：移动 H5 底部悬浮按钮务必适配 env(safe-area-inset-bottom)，避免被 iPhone 底部黑条压住
```text
干净前端移动端教学扁平插画，浅暖白背景 #F7F5F0，竖屏手机浏览器界面清晰展示顶部地址栏淡灰占位区、底部手势小白条安全避让区，中间明亮舒适区域放置主页面卡片与一只恰巧贴在安全线上方悬浮不遮挡的亮橙按钮；极实用清爽，无文字无水印
```

## P1-FINANCE · 金融科普隐喻（6 张）

#### #212 · `asset-allocation-investing-basics` → `assets/illustrations/asset-allocation-investing-basics/01-asset-allocation-pyramid.webp`（16:9 · 资产配置稳健到进取金字塔隐喻）
- **HTML 图注 `<figcaption>`**：资产配置金字塔框架（纯原理科普，不构成投资建议）：先筑应急与保障底座，再按风险承受能力分层
```text
温和高级金融科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，一座优雅分层稳固的4层彩色透明金字塔：最底层最宽厚深蓝稳固基石（象征应急现金与保障）、第二层柔和青色稳健积木、第三层温润浅金均衡增长层、最顶层最小巧橙色三角形进取层；传达风险越高仓位越小、先筑底再谈增长，无文字无数字无收益率承诺无水印
```

#### #213 · `asset-allocation-investing-basics` → `assets/illustrations/asset-allocation-investing-basics/02-diversification-baskets.webp`（16:9 · 分散配置鸡蛋不放一个篮子科普插画）
- **HTML 图注 `<figcaption>`**：分散风险的本质是降低相关性：跨资产类别、跨地域、跨周期，而非买 10 只高度同质化的单一标的
```text
温暖清爽理财通识扁平插画，浅暖白纯色背景 #F7F5F0，左右对比：左侧所有浅金色小球全堆在同一个摇摇欲坠的细小木篮子里让人担心（温和警示）；右侧把小球均匀温和分散在4只风格不同、稳固摆放的浅蓝/青绿/暖灰/淡橙编织小篮子里即使一只摇晃其余依然稳妥；无文字无水印
```

#### #214 · `finance-macro-economics-course` → `assets/illustrations/finance-macro-economics-course/01-inflation-purchasing-power.webp`（16:9 · 通胀导致购买力缩水温和比喻）
- **HTML 图注 `<figcaption>`**：通胀通俗理解：钱的面额数字没变，但同样一张钱能装进购物车的真实商品慢慢变少
```text
简洁现代经济学通识扁平插画，浅暖白纯色背景 #F7F5F0，从左到右3只一模一样大小的购物车与同样一张抽象纸币图标，随着柔和向右时间箭头推移：左车堆得满满当当蔬果日用品、中车约七成满、右车只剩下大约一半物品；极直观表达通胀对现金购买力的温和侵蚀，无文字无数字货币面额无水印
```

#### #215 · `finance-macro-economics-course` → `assets/illustrations/finance-macro-economics-course/02-economic-cycle-seasons.webp`（16:9 · 经济与信贷周期四季轮回隐喻）
- **HTML 图注 `<figcaption>`**：经济与信贷周期如四季更替：没有永远的单边大牛市，也没必要在寒冬恐慌失去理性
```text
优雅高级现代科普圆环插画，浅暖白纯色背景 #F7F5F0，一条顺滑温和的浅灰圆环串联起4幅精致微缩小自然风景圆徽：嫩绿发芽春日复苏 → 翠绿繁茂盛夏繁荣 → 金黄落叶微凉秋意放缓 → 静谧白雪冬日筑底蓄力；柔和哲理高级感，无文字无水印
```

#### #216 · `company-finance-accounting-course` → `assets/illustrations/company-finance-accounting-course/01-balance-sheet-scale.webp`（16:9 · 资产负债表左右天平平衡隐喻）
- **HTML 图注 `<figcaption>`**：会计恒等式永恒天平：资产 = 负债 + 所有者权益（左边钱花哪了，右边钱从哪来）
```text
干净现代财商科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，一座精致精准绝对水平的复古现代黄铜天平：左侧宽托盘放着饱满统一的亮蓝色资产积木塔（象征公司掌握的钱与设备资源），右侧托盘整齐分层叠放淡橙色负债积木与柔和绿色股东权益积木两叠，总高度与左侧完美相等保持平衡；绝妙直观，无文字无数字无水印
```

#### #217 · `personal-finance-tax-course` → `assets/illustrations/personal-finance-tax-course/01-three-money-buckets.webp`（16:9 · 家庭现金流三水池分配比喻）
- **HTML 图注 `<figcaption>`**：实用家庭现金流三水池：先留足 3–6 个月应急备用金，再规划日常预算与长期目标（警惕高息保本骗局）
```text
温馨现代家庭财商科普扁平插画，浅暖白纯色背景 #F7F5F0，一条清爽水流（月度现金收入）通过柔和管道优雅有序分流注入3只不同大小色泽透明的玻璃水池罐：小而稳固的淡绿防护罐（短期应急备用金）、日常宽敞的浅蓝生活罐（刚需开支）、高远深邃的暖金长期储蓄罐（未来目标规划）；治愈清爽，无文字无数字无水印
```

## P1-HW · 硬件/芯片/前沿科普（18 张）

#### #218 · `bioinfo-health-ai-carbon` → `assets/illustrations/bioinfo-health-ai-carbon/01-dna-sequencing-concept.webp`（16:9 · DNA 双螺旋到基因测序片段概念）
- **HTML 图注 `<figcaption>`**：生物信息核心直觉：把生物大分子长链切成短片段高通量读取，再靠算法拼接比对
```text
高端生命科学科普3D插画，干净浅暖白纯色背景 #F7F5F0，左侧优雅旋转的柔和蓝青半透明DNA双螺旋立体模型，右侧轻柔解开拆分成一排整齐短小彩色拼图片段经由简约透明光学阅读器读取成干净规整彩色数据光点序列；纯净美观无惊悚，无文字无水印
```

#### #219 · `bioinfo-health-ai-carbon` → `assets/illustrations/bioinfo-health-ai-carbon/02-medical-ai-assist-scene.webp`（16:9 · 医疗影像 AI 辅助医生阅片场景）
- **HTML 图注 `<figcaption>`**：医疗 AI 边界：AI 只是提高医生阅片效率的辅助工具，绝不可替代执业医师临床诊断
```text
温和专业医疗科技扁平写实插画，浅暖白背景 #F7F5F0，一位友善专业穿着白大褂的医生坐在明亮电脑显示器前仔细复核一张温和简洁的抽象肺部轮廓影像，屏幕上淡淡绿色圈选提示辅助医生注意疑似关注点，传递AI只做辅助、最终诊断须由执业医生决定；温暖专业无血腥，无文字无水印
```

#### #220 · `bioinfo-health-ai-carbon` → `assets/illustrations/bioinfo-health-ai-carbon/03-dual-carbon-eco-loop.webp`（16:9 · 风光储双碳循环绿色生态全景）
- **HTML 图注 `<figcaption>`**：双碳生态全景：能源端替代（风光储）+ 需求端电气化与提效 + 生态自然碳汇
```text
清新优雅环保科技3D等轴测微缩小岛插画，干净浅暖白纯色背景 #F7F5F0，一座生机勃勃的小型绿色低碳城市微缩模型：白色简洁风力发电机叶片、蓝色屋顶光伏阵列、小型银白储能站、大片翠绿森林碳汇与轻快电动小列车和谐共存；高级治愈，无文字无水印
```

#### #221 · `embedded-course` → `assets/illustrations/embedded-course/01-mcu-ecosystem-kit.webp`（16:9 · 嵌入式开发板周边实物生态全家福）
- **HTML 图注 `<figcaption>`**：嵌入式入门常用硬件全家福：主控开发板 + 传感器 + 执行器（舵机）+ 杜邦线 + 调试/抓波形工具
```text
干净工业科技百科俯拍静物摄影，纯浅暖灰白背景，整齐美观平铺展示一套典型初学者嵌入式硬件工具包：两块精致蓝色/黑色MCU微控制器开发板、小OLED显示屏模块、温湿度传感器小板、舵机小电机、五颜六色排线杜邦线束、USB-C数据线与一台小巧白色塑料便携逻辑分析仪；真实细腻，无文字无乱码丝印无水印
```

#### #222 · `embedded-course` → `assets/illustrations/embedded-course/02-mcu-power-wiring-safe.webp`（16:9 · 低压直流供电与地线共地概念插画）
- **HTML 图注 `<figcaption>`**：嵌入式新手头号大坑「未共地」：两个独立电源给板子和外设供电时，务必将参考地线（GND）稳妥连在一起
```text
干净硬件科普3D俯斜插画，浅暖白纯色背景 #F7F5F0，左侧一块整齐绿色小电源模块输出柔和红色与黑色两根清爽导线连接中间蓝色MCU开发板与右侧小舵机模块，所有黑色参考线清晰汇入同一根稳固底轨形成直观共同基准；清爽简洁，绝不画复杂引脚号，无文字无水印
```

#### #223 · `embedded-course` → `assets/illustrations/embedded-course/03-rtos-vs-superloop-metaphor.webp`（16:9 · 裸机大循环 vs RTOS 多任务调度比喻）
- **HTML 图注 `<figcaption>`**：什么时候需要上 RTOS？业务多、实时要求不一时，把大循环拆成带优先级的可抢占小任务
```text
左右双分屏幽默智慧的工程科普扁平插画，浅暖白纯色背景 #F7F5F0：左侧一位厨师必须严格做完切菜→烧水→洗碗全部等完才能开始下一道菜显得慢半拍（裸机轮询）；右侧一位有序指挥调度员把切菜、盯汤、装盘拆成多张平行清爽小任务条错峰交替高效推进（RTOS 多任务）；秒懂，无文字无水印
```

#### #224 · `iot-internet-of-things-course` → `assets/illustrations/iot-internet-of-things-course/01-iot-4layer-overview.webp`（16:9 · 感-传-云-端物联网四层立体全景）
- **HTML 图注 `<figcaption>`**：物联网万能四层架构：感知层（采集）→ 网络层（传输）→ 平台层（存储规则）→ 应用层（手机/告警）
```text
现代科技科普3D等轴测插画，浅暖白纯色背景 #F7F5F0，从左到右4层和谐串联：最左层农田大棚与智能家居里小巧温湿度/烟雾传感器节点 → 中左层精致无线网关路由器收拢信号波 → 中右层柔和淡蓝色透明云朵服务器平台处理数据 → 最右层手机App与网页监控大屏显示清爽绿色状态卡片；精致通透，无文字无水印
```

#### #225 · `iot-internet-of-things-course` → `assets/illustrations/iot-internet-of-things-course/02-smart-home-topology.webp`（16:9 · 家庭智能家居局部联动微缩剖面）
- **HTML 图注 `<figcaption>`**：本地优先智能家居理念：关键安防与基础灯控尽量走本地网关局域网联动，断外网也不瘫痪
```text
温馨精致现代家居3D等轴测剖面插画，干净浅暖白纯色背景 #F7F5F0，一间现代一居室微缩户型剖面，柔和虚线蓝牙/无线波纹优雅串联门磁传感器、智能窗帘、玄关吸顶灯、智能温湿度计与小音箱中枢；舒适高级，无文字无水印
```

#### #226 · `iot-internet-of-things-course` → `assets/illustrations/iot-internet-of-things-course/03-iot-outdoor-enclosure.webp`（16:9 · 工业物联网设备防水防尘外壳示意）
- **HTML 图注 `<figcaption>`**：做真实户外 IoT 产品容易忽略的物理细节：密封圈、防水格兰头与防雷防冷凝水设计
```text
干净工业设计3D剖面插画，暖白纯色背景 #F7F5F0，一只安装在户外立杆上的简约灰白工业防护盒半透明打开：盒盖一圈清晰深色弹性防水橡胶密封圈、底部向下安装的黑色电缆防水格兰头锁扣、内部稳妥固定的绿色主板与防潮小包；专业细致，无文字无水印
```

#### #227 · `semiconductor-chip-dev-course` → `assets/illustrations/semiconductor-chip-dev-course/01-wafer-to-pcb-journey.webp`（16:9 · 硅晶圆到光刻切割封装再到PCB演进）
- **HTML 图注 `<figcaption>`**：一颗芯片的诞生旅程：硅砂拉晶切片（晶圆）→ 光刻蚀刻 → 切割测试 → 封装保护 → 贴片上板
```text
高端科技百科级3D横向演进插画，干净浅暖白纯色背景 #F7F5F0，从左到右5阶段精致衔接：闪亮彩虹反光圆形单晶硅晶圆片 → 细密规整方格晶粒矩阵局部放大 → 切出极小银灰裸芯片Die → 黑色精密塑封带金属引脚QFP芯片成品 → 稳妥焊接在精致绿色多层电路板PCB上；教科书级精美，无文字无水印
```

#### #228 · `semiconductor-chip-dev-course` → `assets/illustrations/semiconductor-chip-dev-course/02-fpga-asic-mcu-packages.webp`（16:9 · 常见芯片封装外观质感微距）
- **HTML 图注 `<figcaption>`**：常见芯片封装外形认知：DIP（好手焊洞洞板）、QFP（常见 MCU）、QFN（紧凑散热）、BGA（高密主控/FPGA）
```text
整齐2行2列高端电子工业微距静物摄影，浅暖灰纯色背景，展示4种真实经典黑色芯片封装形态：左上带长排双侧插脚DIP、右上四边纤细海鸥翼引脚QFP、左下底面满布金属圆点阵列的BGA翻转展示、右下紧凑无外露引脚方形QFN；真实锐利光影，无乱码丝印文字无水印
```

#### #229 · `semiconductor-chip-dev-course` → `assets/illustrations/semiconductor-chip-dev-course/03-multilayer-pcb-crosssection.webp`（16:9 · 多层 PCB 电路板横截面分层放大）
- **HTML 图注 `<figcaption>`**：多层 PCB 剖面直觉：信号层负责跑数据，完整地/电源层负责稳定供电与降低电磁干扰
```text
现代电子工程教材级3D爆炸切片插画，干净暖白纯色背景 #F7F5F0，一块四层精密绿色PCB边缘切面放大呈汉堡状清晰分离：最顶底层柔和绿漆阻焊层、亮橙色精密铜箔走线信号层、整片连续铜箔电源与接地参考平面、浅米黄玻璃纤维绝缘芯板及贯穿各层的金色竖直金属导通孔（过孔）；震撼极清，无文字无水印
```

#### #230 · `blockchain-web3-course` → `assets/illustrations/blockchain-web3-course/01-central-vs-distributed-ledger.webp`（16:9 · 中心化总账 vs 分布式共享账本隐喻）
- **HTML 图注 `<figcaption>`**：区块链底层本质（纯科普）：从“大家都信一个中心大账本”变成“多方各自留一份相互校验的共享账本”
```text
左右双分屏干净现代科普扁平矢量插画，浅暖白纯色背景 #F7F5F0：左侧中央一本巨大的棕色总账本被6名小人物围着查询依赖（单点中心节点结构）；右侧6名小人物各自手里都捧着一本完全同步发光的相同浅蓝色小账本彼此连成网状互相对账（多节点共识同步）；纯客观科普零投机，无文字无水印
```

#### #231 · `blockchain-web3-course` → `assets/illustrations/blockchain-web3-course/02-hash-linked-blocks.webp`（16:9 · 区块串联防篡改连锁隐喻）
- **HTML 图注 `<figcaption>`**：链式防篡改机制：每个区块都把前一块的“数字指纹（哈希）”打包进来，改一处后面全对不上
```text
干净科技科普3D等轴测插画，浅暖白纯色背景 #F7F5F0，横排4只晶莹剔透蓝白立方体透明积木盒通过牢固金色锁扣环依次首尾咬合相连；如果第2只盒子突然变成微红轻微变形，后续第3、第4只连接环立刻错位报警断联（表达篡改历史代价极高）；克制理性，无文字无币圈Logo无水印
```

#### #232 · `btc-eth-tron-principles-course` → `assets/illustrations/btc-eth-tron-principles-course/01-pow-vs-pos-metaphor.webp`（16:9 · 工作量证明算力竞争 vs 权益质押科普）
- **HTML 图注 `<figcaption>`**：主流共识机制通俗对比：PoW 靠算力与电力做题竞争记账；PoS 靠质押代币轮换验证（内地严禁虚拟货币业务）
```text
左右双分屏理性冷静科学科普扁平插画，浅暖白纯色背景 #F7F5F0：左侧描绘几台冒淡淡暖热气的运算电脑小房间拼命做数学拼图抢夺唯一小金钥匙记账权（比喻PoW工作量证明能耗）；右侧描绘多位理性验证者在桌前锁入柔和蓝色透明保证金水晶球轮流抽签盖章验证（比喻PoS权益证明）；绝无炒币宣传无暴富符号无文字无水印
```

#### #233 · `btc-eth-tron-principles-course` → `assets/illustrations/btc-eth-tron-principles-course/02-anti-scam-warning-shield.webp`（16:9 · 虚拟货币诈骗与资金盘风险预警插画）
- **HTML 图注 `<figcaption>`**：风险合规底线：任何承诺“稳赚不赔/保本高息/内幕带单”的加密项目高度疑似骗局或资金盘
```text
严肃克制的安全防骗教育扁平矢量插画，浅暖灰纯色背景，一只巨大的稳固深蓝色防护盾牌稳稳挡住一侧飞来诱人但虚幻的金色泡沫气球与带刺钓鱼钩（象征保本高息/杀猪盘/资金盘风险），提醒保持冷静警惕；温和理性，无文字无水印
```

#### #234 · `quantum-computing-intro` → `assets/illustrations/quantum-computing-intro/01-coin-vs-bloch-sphere.webp`（16:9 · 经典比特开关 vs 量子比特布洛赫球）
- **HTML 图注 `<figcaption>`**：量子比特直觉（去泡沫科普）：经典比特非 0 即 1，量子比特状态像球面上任意方向的指针可叠加与干涉
```text
左右双分屏极简科学科普3D插画，干净浅暖白纯色背景 #F7F5F0：左侧一枚清晰非正即反静止摆放的简洁蓝灰硬币（或者只亮或灭的拨动开关，代表经典0或1）；右侧一颗悬浮在空间中散发柔和半透明青紫微光的精致三维球体（布洛赫球），球心一根清晰金色矢量指针斜指任意立体角度（代表叠加态概念）；高级学术感，无文字无公式无水印
```

#### #235 · `quantum-computing-intro` → `assets/illustrations/quantum-computing-intro/02-cryostat-chandelier-concept.webp`（16:9 · 超导量子计算机稀释制冷机外观概念）
- **HTML 图注 `<figcaption>`**：真实超导量子计算机核心外观：那只像“金吊灯”的庞然大物其实是层层极低温制冷管道系统
```text
高端现代科学博物馆百科3D插画，干净浅暖灰纯色背景，悬吊展示一台极其精致优雅层层递减的多层金色黄铜圆盘吊灯状超导稀释制冷机内部核心结构，柔和冷调微光映衬同轴细导线逐级降温至底部小巧芯片仓；震撼精炼，无文字无水印
```

## P1-LIFE · 棋牌桌面(严禁字牌文字)与音频（11 张）

#### #236 · `mahjong-zero-to-pro` → `assets/illustrations/mahjong-zero-to-pro/01-mahjong-table-seat-order.webp`（16:9 · 麻将桌四方座位与逆时针摸打方向(无文字牌面)）
- **HTML 图注 `<figcaption>`**：纯娱乐麻将基础桌面认知：四方围坐，通常按逆时针顺序摸牌与出牌（具体万筒条牌例见正文 HTML 图示）
```text
干净温馨生活百科3D正俯视插画，浅暖白纯色背景 #F7F5F0，中央一张整洁优雅翠绿呢绒方形自动麻将桌，四边各坐一名简约抽象中性玩家轮廓并在桌面边缘各放两排纯白无文字无花纹空白玉石色麻将牌墙与一排整齐立起的纯色空白牌背，桌面中央画一条清爽柔和逆时针浅白色虚线环形箭头示意轮流出牌方向；纯娱乐整洁绝无现金筹码绝无汉字牌面无文字无水印
```

#### #237 · `mahjong-zero-to-pro` → `assets/illustrations/mahjong-zero-to-pro/02-mahjong-wall-dice-layout.webp`（16:9 · 麻将码牌牌墙与双色骰子外观示意(无字)）
- **HTML 图注 `<figcaption>`**：牌墙外观与双层码牌认知：常规开局先掷骰确定抓牌门位与起摸垛数（纯娱乐规则科普）
```text
优雅干净生活美学3D俯斜特写插画，柔和绿呢绒桌面与浅暖白背景，整齐双层码好的纯洁象牙白背面翡翠绿质感无字麻将牌墙直角转角，旁边静置两颗精致简约圆角白色骰子与一只极简圆盘庄家指示扣；纯净健康娱乐氛围绝无赌具筹码无任何文字无牌面图案无水印
```

#### #238 · `mahjong-zero-to-pro` → `assets/illustrations/mahjong-zero-to-pro/03-mahjong-tile-rack-perspective.webp`（16:9 · 立牌手牌与桌面弃牌河布局透视(无字)）
- **HTML 图注 `<figcaption>`**：上桌视角认知：自己立牌靠前仅自己可见，弃牌按序规整码在中央牌河方便观察他家舍牌
```text
第一人称清爽生活插画视角，翠绿呢绒方形桌面，前方整齐弧形立着一排13张**纯空白无任何花纹文字**的温润象牙白绿背麻将立牌，桌面中央规整横排摆放着几位玩家打出的整齐纯空白小牌列（牌河示意）；干净温馨纯娱乐无赌资无任何文字数字无水印
```

#### #239 · `paodekuai-zero-to-pro` → `assets/illustrations/paodekuai-zero-to-pro/01-paodekuai-table-3player.webp`（16:9 · 跑得快三人桌面站位与出牌顺序(无牌面字)）
- **HTML 图注 `<figcaption>`**：跑得快三人桌面站位：先搞清谁是上家、谁是下家（下家仅剩单张时需特别留意顶牌规则）
```text
清爽温馨纯娱乐桌面百科3D俯视插画，浅暖白纯色背景 #F7F5F0，一张圆形浅原木茶几上围坐3名简约抽象休闲玩家，每人手里扇形握着几张**纯蓝色几何花纹背面、完全不露任何数字点数花色**的纸牌，桌面中间用柔和绿色弧形虚线箭头串联顺时针/逆时针接牌顺序；健康阳光绝无筹码钱币无文字无水印
```

#### #240 · `paodekuai-zero-to-pro` → `assets/illustrations/paodekuai-zero-to-pro/02-card-counting-calm-scene.webp`（16:9 · 轻松休闲牌桌记牌观察氛围插画(无牌面)）
- **HTML 图注 `<figcaption>`**：跑得快核心思维是记牌与控场（如留意大牌与炸弹是否出完），严守纯娱乐、零涉赌底线
```text
温馨现代扁平插画，浅暖白背景 #F7F5F0，三位朋友在明亮客厅阳光下微笑休闲围坐木桌玩纯娱乐纸牌，桌面仅露整齐叠放的纯色空白牌背与几杯热茶，体现轻松益智、讲究概率与观察的纯娱乐氛围；绝无金钱筹码绝无烟酒绝无文字无水印
```

#### #241 · `poker-cards-zero-to-pro` → `assets/illustrations/poker-cards-zero-to-pro/01-poker-table-4player-flow.webp`（16:9 · 四人扑克桌面站位与发牌顺序俯视(无牌面)）
- **HTML 图注 `<figcaption>`**：斗地主/掼蛋/升级/五十K 通用桌面方位认知：配合队友与牵制对手先从认清左右家和出牌流转开始
```text
干净清爽纯娱乐桌游3D正俯视插画，浅暖白纯色背景 #F7F5F0，一张整洁浅蓝圆桌周围对称坐着4位简约中性玩家剪影，每人前方摆放一小叠**纯红色菱格纹背面、完全无数字字母花色**的纸牌，桌面中心画柔和顺时针虚线流转箭头指示轮流出牌；健康明快绝无筹码绝无现金无文字无水印
```

#### #242 · `poker-cards-zero-to-pro` → `assets/illustrations/poker-cards-zero-to-pro/02-hand-fanning-blank-cards.webp`（16:9 · 轻松手牌整理扇形理牌姿态(无数字花色)）
- **HTML 图注 `<figcaption>`**：上桌第一习惯「理牌」：按牌力或顺子/炸弹结构分组扇形排好，避免出牌手忙脚乱漏看
```text
温馨现代极简写实手部特写插画，浅暖白纯色背景 #F7F5F0，一双正常五指双手轻柔优雅地将一叠纸牌展开成规整美观的半圆扇形理牌姿态（纸牌全部面向观众只展示统一精致深青色几何背面花纹，绝不画易错文字点数）；柔和自然光，无文字无水印
```

#### #243 · `zipai-paohuzi-zero-to-pro` → `assets/illustrations/zipai-paohuzi-zero-to-pro/01-zipai-table-3player-draw.webp`（16:9 · 字牌/跑胡子三人桌面发牌与摸牌方向(无汉字)）
- **HTML 图注 `<figcaption>`**：字牌（跑胡子/扯胡子/长牌）纯娱乐桌面布局：细长条牌型、摸牌墩居中（大小写汉字明细见正文表格）
```text
清爽温馨传统休闲桌游3D俯视插画，浅暖白纯色背景 #F7F5F0，一张圆润原木方圆桌旁坐着3名简约中性休闲玩家轮廓，桌面中央整齐放着一叠细长条形**纯红底/纯米白背面完全无任何汉字**的传统长纸牌（底牌墩示意），每人面前整齐扇形排列几张细长无字白背长牌，柔和绿色弧形箭头示轮流摸打方向；纯娱乐健康无筹码绝对零汉字无水印
```

#### #244 · `zipai-paohuzi-zero-to-pro` → `assets/illustrations/zipai-paohuzi-zero-to-pro/02-zipai-long-tile-stack.webp`（16:9 · 传统细长条字牌物理叠放质感示意(无文字)）
- **HTML 图注 `<figcaption>`**：字牌外形科普：区别于宽扑克与厚麻将，字牌是独特的细长窄条卡纸（常见大小写各 40 张共 80 张）
```text
温馨干净微距静物美学插画，柔和浅暖米白背景，优雅摆放两排细长窄长方形圆角厚卡纸牌背叠放示意（长宽比约 3.5:1 的独特细长字牌造型，背面纯素雅复古暗红与米白几何纹样，绝不出现任何中文字数字）；方便没见过实物的新手直观认识“字牌长得像什么”，无文字无水印
```

#### #245 · `music-theory-rhythm-audio` → `assets/illustrations/music-theory-rhythm-audio/01-mic-polar-patterns-3d.webp`（16:9 · 话筒三种常见指向性立体拾音区）
- **HTML 图注 `<figcaption>`**：买麦克风必懂指向性：家庭人声录歌/口播首选「心形指向」，尽量压制背后键盘与空调噪音
```text
横排3列高端音频工程教学3D插画，浅暖白纯色背景 #F7F5F0，每格中央一支极简黑色立式电容话筒，上方用柔和半透明浅蓝色3D气泡形状清晰展示三种拾音灵敏度区域：左格全向球形（360°四周均匀收音）、中格心形苹果瓣形（正前方饱满收音背后静音抑制）、右格8字双球形（前后收音两侧静音）；精致科技感，无文字无水印
```

#### #246 · `music-theory-rhythm-audio` → `assets/illustrations/music-theory-rhythm-audio/02-room-acoustic-treatment.webp`（16:9 · 家庭小录音室吸音棉与低频陷阱摆放）
- **HTML 图注 `<figcaption>`**：房间声学入门别盲目贴满鸡蛋棉：优先处理音箱等边三角位、左右第一反射点与墙角低频驻波
```text
现代音频科普3D等轴测房间剖面插画，干净浅暖白纯色背景 #F7F5F0，一间简约整洁的小型居家录音/混音书房：书桌前一对对称朝向耳朵呈等边三角形摆放的监听音箱、墙角两处竖直深灰三角形低频陷阱吸音柱、左右第一反射点与身后墙壁规整张贴几块浅灰声学聚酯纤维吸音板；安静专业高级，无文字无水印
```

## P1-START · 电脑第一公里与通识（11 张）

#### #247 · `computer-basics-first-mile` → `assets/illustrations/computer-basics-first-mile/01-common-ports-lineup.webp`（16:9 · 电脑常用数据与视频接口实物全家福）
- **HTML 图注 `<figcaption>`**：新手装机/接外设必认 6 大接口：USB-A、Type-C、HDMI、DP、RJ45 网口与 3.5mm 音频口
```text
高端现代数码百科微距写实插画，浅暖白纯色背景 #F7F5F0，2行3列整齐微距特写展示6种最常见电脑外设接口与对应插头金属口细节：长方形USB-A、小巧对称椭圆形Type-C、梯形带切角HDMI、单侧斜角DisplayPort、宽方带弹片网线RJ45、圆形3.5mm耳机音频孔；材质锐利真实，绝无错乱英文文字无水印
```

#### #248 · `computer-basics-first-mile` → `assets/illustrations/computer-basics-first-mile/02-pc-case-internal-parts.webp`（16:9 · 台式机主机箱内部核心硬件识别）
- **HTML 图注 `<figcaption>`**：打开机箱不再两眼一抹黑：主板（骨架）、CPU（大脑）、内存（临时工作台）、SSD（仓库）、显卡（画面）、电源
```text
现代数码科普3D等轴测剖面插画，浅暖白纯色背景 #F7F5F0，一台侧透极简白色台式机打开透明侧盖，内部各核心件用不同柔和干净配色区分一目了然：整块深灰主板、中央带精致塔式风冷散热风扇的CPU、插在右侧竖槽的两根细长内存条、横向双风扇大显卡、底部黑色电源盒与左上小巧长条M.2固态硬盘；清爽规整，无文字无Logo无水印
```

#### #249 · `computer-basics-first-mile` → `assets/illustrations/computer-basics-first-mile/03-monitor-cable-gpu-vs-mobo.webp`（16:9 · 独立显卡台式机显示器线别插错主板）
- **HTML 图注 `<figcaption>`**：新装台式机点不亮屏幕第一常见乌龙：有独立显卡时，显示器线务必插在**靠下横排的显卡接口**上
```text
左右双分屏数码教学背面插画，浅暖白背景，展示一台台式电脑主机箱背面I/O接口板特写：左侧错误示范把黑色显示器视频线插进了上方竖排主板接口导致屏幕黑屏（淡红叉）；右侧正确示范把显示器视频线稳稳插进下方横向独立显卡专用接口屏幕瞬间亮起（淡绿勾）；新手救命神图，无文字无水印
```

#### #250 · `computer-basics-first-mile` → `assets/illustrations/computer-basics-first-mile/04-hdd-vs-ssd-nvme.webp`（16:9 · 机械硬盘 HDD vs 固态 SSD/NVMe 外观对比）
- **HTML 图注 `<figcaption>`**：硬盘三代外观直观对比：大块机械盘 HDD（便宜大容量慢）→ 2.5 寸 SSD → 口香糖大小 M.2 NVMe（极速）
```text
横排3列干净数码微距静物摄影，浅暖灰白背景，清晰对比三代存储硬件真实尺寸与外观差异：左为厚重带圆形银盘机械磁臂的3.5英寸HDD硬盘（内部揭盖示意机械转盘）、中为扁平简约矩形2.5英寸SATA固态硬盘、右为像口香糖一样极其小巧纤薄的M.2 NVMe固态条；尺寸比例直观真实，无文字无水印
```

#### #251 · `cybersecurity-privacy-course` → `assets/illustrations/cybersecurity-privacy-course/01-phishing-hook-scenario.webp`（16:9 · 钓鱼短信/伪造网站常见诱导警示漫画）
- **HTML 图注 `<figcaption>`**：个人安全第一铁律：任何催你“立刻点链接解冻/转账/报验证码”的消息，先停 30 秒通过官方独立渠道核实
```text
温和清晰的网络安全科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，一只智能手机屏幕上弹出一个看似诱人紧急的红感叹号信封消息，细看却是一只隐藏暗处的钓鱼钩勾着一把钥匙，提醒用户不要慌张点陌生链接或交出短信验证码；风格理性不恐怖，无文字无水印
```

#### #252 · `cybersecurity-privacy-course` → `assets/illustrations/cybersecurity-privacy-course/02-password-manager-vault.webp`（16:9 · 弱密码复用 vs 独立强密码保险箱比喻）
- **HTML 图注 `<figcaption>`**：告别全站一套密码：每个核心账号用唯一随机长密码（交由可信密码管理器记忆）并开启双因素认证（2FA）
```text
左右双分屏网络安全科普扁平插画，浅暖白背景：左侧同一把极其单薄廉价小钥匙同时连着社交、银行、邮箱、工作全部门锁（一处泄露全军覆没，淡红叉）；右侧一只厚实深蓝保险箱里整齐收藏多把造型完全不同的精致强密钥并配一枚绿色盾牌两步验证徽章（淡绿勾）；直观绝佳，无文字无水印
```

#### #253 · `learning-pkm-course` → `assets/illustrations/learning-pkm-course/01-feynman-loop-visual.webp`（16:9 · 费曼学习法输出闭环生活插画）
- **HTML 图注 `<figcaption>`**：费曼学习法四步闭环：学懂 → 试着用大白话讲给外行听 → 抓出卡壳处回查 → 简化重讲成自己的
```text
温馨现代教育科普扁平矢量插画，浅暖白纯色背景 #F7F5F0，一条清爽柔和圆环路径串联4个温暖可爱场景：阅读翻书吸收概念 → 站在白板前像给小孩讲解一样大白话复述 → 遇到卡壳皱眉立刻标记黄色疑问点回头翻查 → 重新顺畅画图讲透微笑点头；充满治愈感，无文字无水印
```

#### #254 · `learning-pkm-course` → `assets/illustrations/learning-pkm-course/02-forgetting-curve-review.webp`（16:9 · 间隔重复巩固记忆曲线温和氛围图）
- **HTML 图注 `<figcaption>`**：对抗遗忘靠科学间隔复习（第 1/3/7/30 天主动回忆），而不是考前一晚死记硬背刷 10 遍
```text
干净清爽认知科学扁平插画，浅暖白纯色背景 #F7F5F0，坐标系里一条淡红色虚线陡峭向下坠落（学完不再复习迅速遗忘），旁边叠加几道被温和绿色向上小台阶及时拉回高位的坚实蓝色波浪曲线（象征科学间隔复习后越来越平缓牢靠）；优雅简洁，无文字无数字无水印
```

#### #255 · `workplace-comm-ppt-course` → `assets/illustrations/workplace-comm-ppt-course/01-ppt-clutter-vs-clean.webp`（16:9 · PPT 密密麻麻文档墙 vs 一页一重点好例）
- **HTML 图注 `<figcaption>`**：好 PPT 不是把 Word 粘到横屏上：每页只讲 1 个核心结论，留白够大才能让老板 3 秒看懂
```text
左右双分屏现代商务演示教学插画，纯浅灰白背景，两块16:9模拟演示幻灯片（用干净抽象线条条块代替文字防乱码）：左侧塞满杂乱五颜六色长段落毫无重点让人眼花缭乱（淡红叉）；右侧清爽温暖米白底色，仅突出一个清晰醒目核心标题块、一只极简清爽柱状小图与大片高级留白（淡绿勾）；高下立判，无文字无水印
```

#### #256 · `workplace-comm-ppt-course` → `assets/illustrations/workplace-comm-ppt-course/02-ppt-alignment-four-rules.webp`（16:9 · PPT 亲密性/对齐/对比/重复四原则图示）
- **HTML 图注 `<figcaption>`**：新手瞬间变专业排版的四大黄金法则：亲密性、对齐、对比、重复
```text
极简设计教材级扁平矢量插画，暖白纯色背景 #F7F5F0，2行2列小卡片优雅展示四大排版美学原则（仅用蓝橙灰几何方块点阵演示）：左上把相关小方块聚在一起不乱散（亲密性）；右上严格靠左同一条垂直浅青虚线整齐贴合（对齐）；左下大深蓝块搭配小浅灰块（对比）；右下三枚大小圆角间距完全统一的重复小徽章（重复）；设计师私藏级，无文字无水印
```

#### #257 · `negotiation-nvc-comm` → `assets/illustrations/negotiation-nvc-comm/01-open-vs-defensive-bodylang.webp`（16:9 · 沟通中开放倾听 vs 防御抗拒肢体语言）
- **HTML 图注 `<figcaption>`**：非暴力沟通先看身体信号：对方抱胸后仰时先降温共情倾听，别急着讲大道理硬顶
```text
左右双分屏温和职场心理科普扁平插画，浅暖白纯色背景 #F7F5F0：左侧人物双臂紧紧交叉环抱胸前、身体后仰眉头微皱显防御拒绝姿态（淡红虚线）；右侧人物身体自然微前倾、双臂放松展开掌心自然朝上、柔和眼神微笑倾听显信任合作姿态（淡绿虚线）；温和大气，无文字无水印
```

## P2 · 全域总览概念图(SVG为主互补)（49 张）

#### #258 · `ai-agent-course` → `assets/illustrations/ai-agent-course/01-overview-concept.webp`（16:9 · 智能体工具调用与多步规划中枢）
- **HTML 图注 `<figcaption>`**：智能体工具调用与多步规划中枢（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代科技3D等轴测插画，中心一座透明发光AI大脑核心连接着日历、放大镜搜索、代码编辑器、文档文件夹与邮箱等极简悬浮微缩工具岛，柔和蓝橙数据光轨串联；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #259 · `ai-agent-usage-guide` → `assets/illustrations/ai-agent-usage-guide/01-overview-concept.webp`（16:9 · 人类指挥 AI 编程搭档协同工作台）
- **HTML 图注 `<figcaption>`**：人类指挥 AI 编程搭档协同工作台（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
温暖现代极简插画，开发者悠闲清晰在宽屏前写下规整清单卡片，对面可爱简约白色AI机械小助手高效在多个悬浮代码与文档窗格间有序协作执行；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #260 · `data-analysis-excel-bi` → `assets/illustrations/data-analysis-excel-bi/01-overview-concept.webp`（16:9 · 杂乱表格到可视化 BI 看板演进）
- **HTML 图注 `<figcaption>`**：杂乱表格到可视化 BI 看板演进（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清爽商业科技3D等轴测插画，左侧一堆混乱散落的灰色原始表单纸片经过一台简洁透明清洗过滤漏斗，右侧化作整洁精致立体发光的柱状/折线/饼图分析仪表大屏；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #261 · `data-engineering-warehouse` → `assets/illustrations/data-engineering-warehouse/01-overview-concept.webp`（16:9 · 海量数据管道流向分层数仓全景）
- **HTML 图注 `<figcaption>`**：海量数据管道流向分层数仓全景（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代数据工程3D等轴测插画，多条彩色溪流管道从左侧手机商店传感器源源不断汇入中间四座逐层过滤提纯的蓝色透明阶梯水池，最终供应给右侧分析大屏与AI模型；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #262 · `local-llm-vllm-sglang-course` → `assets/illustrations/local-llm-vllm-sglang-course/01-overview-concept.webp`（16:9 · 本地私有主机运行大模型并发推理）
- **HTML 图注 `<figcaption>`**：本地私有主机运行大模型并发推理（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
高端科技3D等轴测插画，一间干净安静的私有独立书房/机柜内银黑工作站发光稳定运转，向外同时用多条纤细蓝光平滑响应多台笔记本与手机请求，无外泄云线，体现私密高速；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #263 · `mcp-a2a-agent-evals-course` → `assets/illustrations/mcp-a2a-agent-evals-course/01-overview-concept.webp`（16:9 · 统一插头协议连接多智能体与测评尺）
- **HTML 图注 `<figcaption>`**：统一插头协议连接多智能体与测评尺（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
极简现代科技3D概念插画，多个造型各异的智能体小模块通过整齐标准化的通用USB风圆角金色接口卡扣互联互通，旁边立着一架精密公正的天平与放大镜质检尺；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #264 · `n8n-dify-coze-workflow-course` → `assets/illustrations/n8n-dify-coze-workflow-course/01-overview-concept.webp`（16:9 · 零代码自动化多米诺工作流传送带）
- **HTML 图注 `<figcaption>`**：零代码自动化多米诺工作流传送带（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清爽现代3D等轴测插画，一封信件落入起点触发开关后沿柔和轨道自动激活消息推送、表单写入、摘要提炼与通知铃铛4座精致圆角积木工站；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #265 · `vibe-coding-course` → `assets/illustrations/vibe-coding-course/01-overview-concept.webp`（16:9 · 灵感草图通过 AI 协作变成真实上线产品）
- **HTML 图注 `<figcaption>`**：灵感草图通过 AI 协作变成真实上线产品（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
阳光现代科技插画，一张餐巾纸上的简洁手绘草图飞入柔和发光工作台，经由几块整齐代码模块与安全盾牌质检门后变成一只亮丽精致的手机网页应用；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #266 · `android-framework-course` → `assets/illustrations/android-framework-course/01-overview-concept.webp`（16:9 · Android 系统多层架构玻璃蛋糕塔）
- **HTML 图注 `<figcaption>`**：Android 系统多层架构玻璃蛋糕塔（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
高端软件架构3D等轴测剖面插画，从上到下整齐悬浮4层半透明玻璃层：顶层精美App图标、二层系统服务框架积木、三层运行时引擎齿轮、底层稳固Linux内核基座；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #267 · `game-client-platforms-course` → `assets/illustrations/game-client-platforms-course/01-overview-concept.webp`（16:9 · 一套游戏创意适配手游/网页/PC三端）
- **HTML 图注 `<figcaption>`**：一套游戏创意适配手游/网页/PC三端（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代活力科技3D插画，同一只精致可爱的微缩奇幻浮岛游戏世界同步清晰呈现在横屏手机、桌面浏览器窗口与高刷宽屏PC显示器三件设备上；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #268 · `android-reverse-engineering-lab` → `assets/illustrations/android-reverse-engineering-lab/01-overview-concept.webp`（16:9 · 合法合规 App 安装包安全体检解剖台）
- **HTML 图注 `<figcaption>`**：合法合规 App 安装包安全体检解剖台（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
冷静克制的安全工程3D等轴测插画，一只绿色盾牌保护的实验台上摆放着一只透明打开的手机安装包盒，柔和蓝光放大镜有序检查里面分层排列的清单卡片、图标与安全锁模块；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #269 · `auth-security-iam-course` → `assets/illustrations/auth-security-iam-course/01-overview-concept.webp`（16:9 · 现代身份认证闸机与通行钥匙体系）
- **HTML 图注 `<figcaption>`**：现代身份认证闸机与通行钥匙体系（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净现代网络安全3D概念插画，一座优雅透明大门前设有清爽蓝色检票闸机，用户持有一把闪亮金色加密通行小钥匙/指纹圆徽顺畅通过进入受保护数据城堡；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #270 · `backend-business-patterns-course` → `assets/illustrations/backend-business-patterns-course/01-overview-concept.webp`（16:9 · 支付对账与异步可靠订单处理流水线）
- **HTML 图注 `<figcaption>`**：支付对账与异步可靠订单处理流水线（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代后端工程3D等轴测插画，顾客订单小包裹从入口安全经过双份核对天平、缓冲传送带排队箱、幂等防重复锁扣最终落入稳固保险金库归档；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #271 · `backend-perf-troubleshooting-course` → `assets/illustrations/backend-perf-troubleshooting-course/01-overview-concept.webp`（16:9 · 服务端性能体检听诊器与火焰图监测）
- **HTML 图注 `<figcaption>`**：服务端性能体检听诊器与火焰图监测（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净现代SRE科技3D等轴测插画，一座运转流畅的透明服务器机箱旁悬浮着温和听诊器、温度压力表与几条柔和渐变橙黄火焰峰监测曲线帮工程师定位最热瓶颈；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #272 · `backend-zero-to-first-api` → `assets/illustrations/backend-zero-to-first-api/01-overview-concept.webp`（16:9 · 前端点击按钮经互联网到达后端 API）
- **HTML 图注 `<figcaption>`**：前端点击按钮经互联网到达后端 API（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
温暖极简入门科普扁平矢量插画，左侧手机屏幕轻点按钮发出一枚可爱信封包裹飞过浅蓝数据桥进入右侧整洁小餐厅厨房窗口（后端），厨房取出精致托盘数据沿回程飞回手机；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #273 · `career-interview-ai-portfolio` → `assets/illustrations/career-interview-ai-portfolio/01-overview-concept.webp`（16:9 · 整理作品集宝石走向理想求职面试桌）
- **HTML 图注 `<figcaption>`**：整理作品集宝石走向理想求职面试桌（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
阳光现代职场科普扁平插画，一册装帧精致清爽的蓝白作品集册子旁陈列3枚代表真实项目的小勋章与一条平稳向上的成长阶梯，象征从容自信面对技术面试；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #274 · `cloud-arch-iac-finops-course` → `assets/illustrations/cloud-arch-iac-finops-course/01-overview-concept.webp`（16:9 · 云端多区域高可用负载均衡与容灾全景）
- **HTML 图注 `<figcaption>`**：云端多区域高可用负载均衡与容灾全景（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代云架构3D等轴测插画，全球各地小人请求先经过边缘蓝色加速盾牌节点，再经由中央智能分流闸门均匀送往左右两座绿色安全岛机房（一侧停摆另一侧无缝接管）；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #275 · `design-patterns-ddd-course` → `assets/illustrations/design-patterns-ddd-course/01-overview-concept.webp`（16:9 · 杂乱缠绕电线重构为清晰模块化积木）
- **HTML 图注 `<figcaption>`**：杂乱缠绕电线重构为清晰模块化积木（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
左右双分屏幽默软件工程科普插画：左侧一堆五颜六色打结缠死像意大利面的乱电线团（淡红叉）；右侧整理得规规整整边界清晰用干净插口连接的彩色模块化积木（淡绿勾）；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #276 · `desktop-binary-analysis-defense-course` → `assets/illustrations/desktop-binary-analysis-defense-course/01-overview-concept.webp`（16:9 · 跨平台桌面软件结构剖析安全实验台）
- **HTML 图注 `<figcaption>`**：跨平台桌面软件结构剖析安全实验台（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
理性克制的科技3D等轴测插画，一只简洁透明实验台陈列着整齐切分成头部信息层、逻辑模块层与资源层的蓝色玻璃盒子，旁边放大镜柔和扫描安全风险标点；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #277 · `desktop-reverse-engineering-lab` → `assets/illustrations/desktop-reverse-engineering-lab/01-overview-concept.webp`（16:9 · 合法授权沙箱内的桌面程序分析显微镜）
- **HTML 图注 `<figcaption>`**：合法授权沙箱内的桌面程序分析显微镜（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
冷静专业安全科普3D插画，密封安全的透明蓝色隔离玻璃罩沙箱内放着一只银白程序方块，外部工程师透过高倍放大镜与温和波形仪表安全观测内部运行轨迹；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #278 · `distributed-systems-consensus-course` → `assets/illustrations/distributed-systems-consensus-course/01-overview-concept.webp`（16:9 · 多台分布式节点投票达成一致共识）
- **HTML 图注 `<figcaption>`**：多台分布式节点投票达成一致共识（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净现代分布式系统3D等轴测插画，5座圆润简约服务器小岛排成圆环通过柔和虚线相连，其中4座同时亮起一致的温暖绿色确认灯并共同举起一块金色统一账本牌；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #279 · `docker-devops-course` → `assets/illustrations/docker-devops-course/01-overview-concept.webp`（16:9 · 标准集装箱跨环境零差异搬运隐喻）
- **HTML 图注 `<figcaption>`**：标准集装箱跨环境零差异搬运隐喻（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
经典绝妙3D等轴测科普插画，一排排色彩明快整齐划一的标准软件集装箱从开发笔记本码头顺畅吊装上巨大蓝白货轮平稳运往云端服务器港口，严丝合缝无需重新折腾；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #280 · `dsa-algorithms-course` → `assets/illustrations/dsa-algorithms-course/01-overview-concept.webp`（16:9 · 混乱书堆 vs 整齐索引书架快速查找）
- **HTML 图注 `<figcaption>`**：混乱书堆 vs 整齐索引书架快速查找（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
左右双分屏经典算法通俗插画：左侧地上毫无顺序堆满散落图书找一本得翻半天；右侧按规则分层编号二分排布的明亮高雅图书馆书架瞬间精准锁定目标发光书脊；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #281 · `enterprise-secops-course` → `assets/illustrations/enterprise-secops-course/01-overview-concept.webp`（16:9 · 企业纵深防御多层同心安全城堡）
- **HTML 图注 `<figcaption>`**：企业纵深防御多层同心安全城堡（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代网络安全科普3D等轴测插画，核心金色数据宝库被外围4层洁净通透的蓝色防护圈（边界网关、身份门禁、内网隔离、审计监控塔）温和严密环抱保护；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #282 · `git-maven-gradle-course` → `assets/illustrations/git-maven-gradle-course/01-overview-concept.webp`（16:9 · 代码版本时间轴分支合并与构建打包）
- **HTML 图注 `<figcaption>`**：代码版本时间轴分支合并与构建打包（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净清爽软件工程扁平矢量插画，一条优雅主干时间线优雅分叉出一条浅橙实验支流随后顺滑汇回主干，末端经过一只整洁灰色打包盒输出精致蓝色成品包；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #283 · `git-zero-to-pro` → `assets/illustrations/git-zero-to-pro/01-overview-concept.webp`（16:9 · 软件开发时光机分支穿梭存档隐喻）
- **HTML 图注 `<figcaption>`**：软件开发时光机分支穿梭存档隐喻（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
温暖极简科技科普3D等轴测插画，一条清爽轨道上均匀立着几枚发光蓝色存档水晶球节点（每次提交快照），旁边一条柔和弯曲副轨道自由尝试新想法而不破坏主轨道；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #284 · `github-tools-mastery` → `assets/illustrations/github-tools-mastery/01-overview-concept.webp`（16:9 · 开源效率工具百宝箱赋能极简桌面）
- **HTML 图注 `<figcaption>`**：开源效率工具百宝箱赋能极简桌面（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清爽现代数码极简插画，一只精致敞开的深蓝色金属工具箱内整齐陈列着开关切换器、放大镜、同步小齿轮、快捷钥匙等小巧发光效率配件环绕笔记本电脑；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #285 · `high-concurrency-net-io-course` → `assets/illustrations/high-concurrency-net-io-course/01-overview-concept.webp`（16:9 · 单线程多路复用接待员高效照看百桌）
- **HTML 图注 `<figcaption>`**：单线程多路复用接待员高效照看百桌（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
幽默智慧的软件工程扁平科普插画，一位沉稳敏锐的调度员站在大厅中心环形操作台前同时照看着四周几十盏指示灯（哪盏举手亮起就立刻优先服务哪一桌，绝不干等）；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #286 · `html-css-js-foundation` → `assets/illustrations/html-css-js-foundation/01-overview-concept.webp`（16:9 · 网页三剑客 HTML骨架/CSS外观/JS交互）
- **HTML 图注 `<figcaption>`**：网页三剑客 HTML骨架/CSS外观/JS交互（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
横排3列绝妙经典科普3D插画：左格简洁白色金属大楼骨架（HTML结构）；中格刷上柔和彩色漆装上精美玻璃窗与绿植（CSS颜值）；右格大楼电梯上下运行灯光闪烁大门自动开关（JS动态交互）；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #287 · `kubernetes-sre-course` → `assets/illustrations/kubernetes-sre-course/01-overview-concept.webp`（16:9 · K8s 自动舵手调度集装箱船队自愈）
- **HTML 图注 `<figcaption>`**：K8s 自动舵手调度集装箱船队自愈（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
高端云原生科技3D等轴测插画，一位温和沉稳的蓝色船长驾驶台统筹多艘海面整齐行驶的集装箱货船，其中一只损坏熄灭的灰色集装箱被机械臂自动温和吊走并无缝补上全新明亮集装箱；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #288 · `linux-ubuntu-course` → `assets/illustrations/linux-ubuntu-course/01-overview-concept.webp`（16:9 · 简洁高效 Linux 操作系统透明分层核心）
- **HTML 图注 `<figcaption>`**：简洁高效 Linux 操作系统透明分层核心（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代科技科普3D等轴测插画，干净暖白背景上由下至上整齐叠放硬件芯片基座、稳固银蓝内核齿轮盘、有序文件树形文件夹架与上方清爽优雅终端桌面窗口；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #289 · `mobile-app-analysis-hardening-course` → `assets/illustrations/mobile-app-analysis-hardening-course/01-overview-concept.webp`（16:9 · 移动 App 合规审计与加固护盾分层）
- **HTML 图注 `<figcaption>`**：移动 App 合规审计与加固护盾分层（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
冷静克制的安全科普3D插画，一只现代智能手机外围被三道温和通透的浅蓝色加密防护光盾层层包覆保护，旁边温和绿色认证勾徽象征合规与隐私守护；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #290 · `modern-re-ecosystem-rea-course` → `assets/illustrations/modern-re-ecosystem-rea-course/01-overview-concept.webp`（16:9 · 多形态软件与固件合规审计分析平台）
- **HTML 图注 `<figcaption>`**：多形态软件与固件合规审计分析平台（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代科技3D等轴测插画，干净实验工作台陈列着桌面程序盒、手机App盒、物联网小路由固件盒与网页脚本卷，中央一把放大镜联动AI柔和辅助连线梳理结构脉络；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #291 · `network-os-sysdesign-course` → `assets/illustrations/network-os-sysdesign-course/01-overview-concept.webp`（16:9 · 现代高可用网站系统宏观全景架构）
- **HTML 图注 `<figcaption>`**：现代高可用网站系统宏观全景架构（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净现代系统设计3D等轴测插画，左侧手机群流量经过入口大门分流进入多台整齐应用小服务器、右侧优雅配齐闪亮金色高速缓存箱、主副数据库书架与异步信箱缓冲管；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #292 · `nginx-zero-to-job` → `assets/illustrations/nginx-zero-to-job/01-overview-concept.webp`（16:9 · Nginx 优雅礼宾前台统一分流请求）
- **HTML 图注 `<figcaption>`**：Nginx 优雅礼宾前台统一分流请求（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
温暖智慧的扁平科普插画，一座明亮现代大厦大厅门口，一位高效礼貌的绿衣前台接待员把涌入的各式蓝色访客优雅快速分流引导向后面3扇不同功能的专业服务窗口；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #293 · `qt-cpp-gui-course` → `assets/illustrations/qt-cpp-gui-course/01-overview-concept.webp`（16:9 · 一套桌面原生界面横跨三大操作系统）
- **HTML 图注 `<figcaption>`**：一套桌面原生界面横跨三大操作系统（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代清爽软件设计3D插画，同一个优雅精致的灰白现代数据控制面板窗口同时流畅舒适运行在Windows、macOS与Linux风格三台极简电脑显示屏上；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #294 · `react-core-course` → `assets/illustrations/react-core-course/01-overview-concept.webp`（16:9 · React 组件化乐高积木树与单向数据流）
- **HTML 图注 `<figcaption>`**：React 组件化乐高积木树与单向数据流（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
干净现代前端科普3D等轴测插画，许多小巧色彩和谐的圆角UI积木块（按钮、头像、卡片、列表）整齐拼装出一台漂亮简洁网页画面，柔和蓝光由上而下有序传递状态；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #295 · `react-nextjs-echarts-course` → `assets/illustrations/react-nextjs-echarts-course/01-overview-concept.webp`（16:9 · 全栈现代应用与灵动数据可视化看板）
- **HTML 图注 `<figcaption>`**：全栈现代应用与灵动数据可视化看板（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
高端现代科技扁平3D插画，一幅优雅宽屏控制台左侧呈现简洁明亮卡片导航，右侧绽放立体光滑的蓝色折线趋势波浪、圆环比例环与柔和柱状统计图表；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #296 · `reverse-engineering-zero-foundation` → `assets/illustrations/reverse-engineering-zero-foundation/01-overview-concept.webp`（16:9 · 从源码编译到机器盒再逆向透视概念）
- **HTML 图注 `<figcaption>`**：从源码编译到机器盒再逆向透视概念（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
极简清晰入门科普3D插画，左侧一本摊开清爽可读的浅蓝书卷经过中间齿轮压制炉变成右侧一只密封紧凑深灰金属机械盒，上方一把柔和放大镜照亮盒子透视内部齿轮原理；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #297 · `typescript-vue3-course` → `assets/illustrations/typescript-vue3-course/01-overview-concept.webp`（16:9 · Vue 3 响应式数据连动与类型安全护栏）
- **HTML 图注 `<figcaption>`**：Vue 3 响应式数据连动与类型安全护栏（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清爽现代前端3D科普插画，几枚带清晰标准圆形/方形卡扣插槽的温和青绿色积木组件整齐拼合，卡扣严丝合缝防插错（象征类型保护），拨动一枚开关全组界面同步轻快更新；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #298 · `wasm-edge-computing-course` → `assets/illustrations/wasm-edge-computing-course/01-overview-concept.webp`（16:9 · 接近全球用户的轻量化边缘计算节点）
- **HTML 图注 `<figcaption>`**：接近全球用户的轻量化边缘计算节点（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代科技科普3D等轴测插画，一颗优雅浅蓝地球四周均匀分布着许多闪闪发光的小巧边缘微节点站点，各地小手机无需跨越半个地球就近毫秒级连入身边节点获取计算服务；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #299 · `web-security-owasp-lab-course` → `assets/illustrations/web-security-owasp-lab-course/01-overview-concept.webp`（16:9 · 合法防御视角 Web 安全常见门锁加固）
- **HTML 图注 `<figcaption>`**：合法防御视角 Web 安全常见门锁加固（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
理性克制的网络安全科普3D插画，一栋洁净明亮的现代Web应用小楼四周正逐一检查加固门锁、安装安全过滤栅栏与清晰出入登记簿（象征校验/鉴权/防注入防护）；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #300 · `wechat-miniprogram-cloud` → `assets/illustrations/wechat-miniprogram-cloud/01-overview-concept.webp`（16:9 · 轻量免安装小程序生态与云端一体化）
- **HTML 图注 `<figcaption>`**：轻量免安装小程序生态与云端一体化（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清新现代科技扁平矢量插画，手机里轻轻点开一枚轻盈圆润浅绿云朵微应用气泡无需沉重下载箱子，背后柔和虚线直接连向安全整齐的免运维云端小存储与函数齿轮；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #301 · `windows-internals-dfir-course` → `assets/illustrations/windows-internals-dfir-course/01-overview-concept.webp`（16:9 · 系统底层日志时间轴与应急取证放大镜）
- **HTML 图注 `<figcaption>`**：系统底层日志时间轴与应急取证放大镜（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
冷静严谨的应急取证3D等轴测插画，一条干净有序的蓝色事件时间轴轨道上挂着几枚清晰透明日志水晶片，调查人员持温和金色放大镜沿着时间线索还原事件完整先后顺序；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #302 · `wireshark-network-forensics-course` → `assets/illustrations/wireshark-network-forensics-course/01-overview-concept.webp`（16:9 · 网络数据包沿光纤流过透明检视镜）
- **HTML 图注 `<figcaption>`**：网络数据包沿光纤流过透明检视镜（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
现代网络科普3D等轴测插画，一条晶莹浅蓝色光纤管道内整齐流过一排排分层包裹（外层地址信封/中层端口/内层载荷）的透明彩色快递小盒，经过一只温和放大镜清晰分层展示；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #303 · `audit-zero-to-pro` → `assets/illustrations/audit-zero-to-pro/01-overview-concept.webp`（16:9 · 独立公正审计天平与财务内控抽检放大镜）
- **HTML 图注 `<figcaption>`**：独立公正审计天平与财务内控抽检放大镜（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
稳重高级商务科普扁平矢量插画，暖白纯色背景 #F7F5F0，一本规整厚实的蓝灰账册与一叠凭证旁架设着精准平衡的黄铜天平、蓝色认证盾牌与一把清晰放大镜抽检异常红点；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #304 · `business-law-ip-compliance` → `assets/illustrations/business-law-ip-compliance/01-overview-concept.webp`（16:9 · 商业合同合规印章与知识产权保护盾牌）
- **HTML 图注 `<figcaption>`**：商业合同合规印章与知识产权保护盾牌（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
庄重温和现代法务通识扁平矢量插画，浅暖白背景 #F7F5F0，整洁书桌上摆放一份规整简洁的白色契约卷轴、一枚象征公正的木质小法槌、一支钢笔与一枚保护创意灯泡的柔和蓝色盾牌；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #305 · `cli-terminal-shell-foundation` → `assets/illustrations/cli-terminal-shell-foundation/01-overview-concept.webp`（16:9 · 优雅简洁命令行终端对话窗口概念）
- **HTML 图注 `<figcaption>`**：优雅简洁命令行终端对话窗口概念（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
极简现代开发美学3D插画，一只柔和圆角深青灰磨砂玻璃终端窗口优雅悬浮在浅暖白背景上，窗口内几条简洁清爽薄荷绿与暖灰抽象水平指令短条与一枚发光小光标安静闪烁；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```

#### #306 · `cs-math-logic-foundation` → `assets/illustrations/cs-math-logic-foundation/01-overview-concept.webp`（16:9 · 离散逻辑门、集合韦恩图与思维积木桥）
- **HTML 图注 `<figcaption>`**：离散逻辑门、集合韦恩图与思维积木桥（总览概念示意；精确架构与代码请以正文图表和代码为准）
```text
清爽优雅数理通识3D等轴测插画，暖白背景上几座彩色半透明交叠韦恩圆盘、简洁优雅的逻辑分叉小滑道与整齐几何概率骰子共同搭成一座通向计算机世界的轻量彩虹小桥；统一现代教材级审美，干净暖米白纯色背景 #F7F5F0，低饱和高级配色、柔和摄影棚全局光照、清晰层次感，无文字无英文字母无数字无乱码无水印无Logo，方便后期配中文图注
```
