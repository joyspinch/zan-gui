# Zan.Gui 组件与开发参考手册

`Zan.Gui` 采用单一 `Window` 基类 + 声明式 HTML/CSS 编译期视图 + 渲染/逻辑双线程 `FramePacket` 隔离架构，内置 **85 种 `NodeKind` 组件与布局节点**、**1,000+ 矢量 SVG 图标**、**7 套产品主题与 6 套兼容主题 + 运行时动态 CSS 皮肤加载**，以及跨平台原生窗口/IME/高刷/GPU 渲染管线。

---

## 尺寸与留白

工作台以逻辑像素排版。页面外沿和主面板内边距用 16，分组间距用 12，同行控件间距用 8。
同一行优先使用相同的 `size`。工具栏可以整体降低一档密度。不要给单个控件加偏移来修正基线。

| 尺寸 | 默认单行高度 | 默认字号 | 按钮和输入框单侧内边距 | 内容图标 | 图文间距 |
|---|---:|---:|---:|---:|---:|
| xs | 24 | 12 | 6 | 12 | 4 |
| sm | 28 | 13 | 8 | 14 | 4 |
| md | 32 | 14 | 12 | 16 | 8 |
| lg | 40 | 16 | 16 | 20 | 8 |

- 主题的 `--control-inset`、`--control-icon`、`--control-gap` 按 md 档定义内边距、图标尺寸和图文间距，其余档按比例派生。xs 高度取 sm 减 4。控件显式指定的左右内边距和列间距优先。
- 高度和字号取当前主题。纯图标按钮随控件高度取方形，显式宽度优先。带文字的图标按钮使用 `class="icon-only"` 时保留原文字作提示。勾选框、开关和单选按钮保留各自的标记尺寸，点击区域与同行控件等高。
- 容器的 `padding` 和 `margin` 逐边换算。可用 `row-gap`、`column-gap` 分别控制行列间距，显式的零值有效。多行输入的 `line-height` 同时参与绘制、滚动和光标命中。
- 验证码单元格的自然宽度等于该档单行高度，格间距跟随图文间距。空间不足时按可用宽度排列。清除按钮和下拉箭头共用图标尺寸，正文不足一个字号宽时隐藏清除按钮。
- 多选与标签输入将超宽标签收为剩余数量。只读或禁用时隐藏删除与清除操作，同时忽略已排队的删除与清除事件。
- 默认行对齐保留输入框下方的校验提示空间。使用 `align-items` 时遵照指定的对齐方式。
- 新增单行控件时扩充 tests/ControlSpacingTest.zan，检查内置主题、四档尺寸及 100%、125%、150%、200% 缩放。等分列的宽度差应不超过一个物理像素。

### 浮层、提示与反馈

Layer.Alert、Layer.Confirm、Layer.Prompt、Layer.Window 和 Layer.Drawer 共用标题、正文视口、底部操作区与焦点管理。标题和按钮按当前主题字号生成，正文超出可用高度时只滚动正文区域，操作区保持固定。Layer.Confirm 可传入 confirmText 和 cancelText，默认值来自 GuiLocale。模态层打开后，Tab 只在浮层内循环，Enter、Space 和 Esc 仅触发当前浮层动作，关闭后恢复进入浮层前的焦点。

Layer.Msg、Layer.Toast、Layer.Notify 和 Layer.Tips 按文字自然宽度计算尺寸，同时受窗口边界和最大宽度约束。短消息最多显示三行，发生截断时保留 Tooltip 完整文本。通知从标题栏下方按实际高度堆叠，视口没有空间时不创建画面外点击区。气泡在锚点上下方择优放置，并钳制到标题栏下沿和窗口边缘以内。消息、通知和气泡均使用 UTF-8 字符边界折行。

## 一、全部组件目录（85 个 `NodeKind`）

### 1. 布局与容器（12）
| `NodeKind` | 说明 |
|---|---|
| `Column` | 纵向弹性布局容器（支持溢出自动滚动条） |
| `Row` | 横向弹性布局容器（支持 `justify-content` / `align-items`） |
| `Card` | 卡片容器（支持玻璃/玄漆/釉面等皮肤材质与左侧色条） |
| `InputBox` | 复合输入容器（支持前后缀图标与清除按钮） |
| `Scroll` | 独立滚动容器（垂直/水平滚轮与滚动条） |
| `Split` | 可拖拽分栏容器（支持 `SplitRatio` 实时拖动与键盘调节） |
| `Modal` | 模态对话框容器（配合 `Layer` 管理遮罩与焦点） |
| `Spacer` | 弹性空白占位 |
| `Wrap` | 自动换行流式容器 |
| `Grid` | 网格布局容器 |
| `Drawer` | 四方向抽屉（左/右/上/下，支持自定义尺寸与内容托管） |
| `Collapse` | 折叠面板，标题与正文共用左右内边距，支持 `size`、`line-height` 和键盘展开/收起 |

### 2. 文本、媒体与状态（15）
| `NodeKind` | 说明 |
|---|---|
| `Heading` | 标题文本 |
| `Text` | 正文文本 |
| `Muted` | 次要说明文本 |
| `Pulse` | 状态脉冲指示灯 |
| `Progress` | 线性进度条 |
| `Badge` | 徽章标签（支持 `primary`/`success`/`warning`/`danger` 变体） |
| `Divider` | 分割线 |
| `Alert` | 信息/成功/警告/错误横幅提示 |
| `Toast` | 轻量悬浮提示条 |
| `Avatar` | 头像组件 |
| `Image` | 位图/图像展示组件 |
| `Tag` | 可配色标签 |
| `Spinner` | 加载旋转指示器 |
| `Skeleton` | 骨架屏占位 |
| `Stat` | 指标统计卡片 |

### 3. 表单与交互（12）
| `NodeKind` | 说明 |
|---|---|
| `Button` | 标准按钮（支持 `primary`/`success`/`warning`/`danger`/`ghost`/`outline`、图标、加载态） |
| `PrimaryButton` | 主操作按钮 |
| `Input` | 单行文本输入框（选区、双击选词、三击全选、剪贴板、撤销/重做、IME 预编辑） |
| `Checkbox` | 复选框（支持 `Space` 切换） |
| `Switch` | 开关（带平滑滑块补间动画与按压反馈） |
| `Textarea` | 多行文本输入框（上下行光标导航、多步撤销/重做） |
| `Password` | 密码输入框（掩码显示） |
| `Slider` | 滑块（支持鼠标拖拽与 `Left`/`Right`/`Home`/`End` 键盘步进） |
| `Select` | 下拉选择器（支持 `filterable`/`clearable` 与上下键选择） |
| `RadioGroup` | 单选按钮组（支持方向键切换） |
| `Stepper` | 数值步进器（支持 `Up`/`Down` 增减） |
| `Rating` | 星级评分（支持左右键调节） |

### 4. 导航与数据展示（9）
| `NodeKind` | 说明 |
|---|---|
| `List` | O(1) 虚拟滚动列表（支持 10,000+ 行、多选、拖拽重排、`PageUp`/`PageDown` 翻页） |
| `Tabs` | 选项卡（支持方向键切换与组件级切换曲线） |
| `Table` | 数据表格（列排序、列宽拖拽、水平滚动、表头交互） |
| `Tree` | 树形控件（节点展开/折叠、方向键层级导航） |
| `MenuBar` | 顶部菜单栏 |
| `Breadcrumb` | 面包屑导航 |
| `Pagination` | 分页器（支持页码跳转与左右翻页） |
| `Steps` | 步骤条 |
| `Timeline` | 时间轴，行高随 `size` 变化，支持 `line-height` 和四边独立内边距 |

#### 数据与导航组件的尺寸和交互

- `List`、`Tree`、`MenuBar` 默认使用 `md`，`Table`、`Tabs`、`Pagination` 默认使用 `sm`。设置 `Size` 或声明式 `size` 可在 `xs / sm / md / lg` 四档间切换。默认高度为 24 / 28 / 32 / 40，字号为 12 / 13 / 14 / 16，均为逻辑像素。表格表头单独使用主题的 `md` 高度。
- 列表、树、表格正文、菜单行与标签页接受 `line-height` 覆盖，并为文字至少保留 4 个逻辑像素的上下总留白。列表和树默认四边内距为 8，单边 `padding` 可显式设为 0。表格列宽按逻辑像素存储，未指定的列继续自动分配。
- 树的 `SelectedIndex` 始终是原始下标。上下键只移动选择，左右键收起或展开。调用 `SetTreeCollapsed(index, true)` 折叠分支，用 `TreeCollapsed(index)` 查询。前 31 项兼容 `Value` 位图，之后的折叠状态按原始下标单独保存。
- 分页从第 1 页开始，`MaxValue` 表示总页数，`Value` 表示当前页。总页数小于 1 时显示单页。最多同时显示 8 个数字按钮，窄窗口优先保留当前页与前后翻页。鼠标与键盘共用 `OnSelect`，`Home` 和 `End` 可直达首尾。翻页提示可用 `GuiLocale.PreviousPage` 和 `NextPage` 修改。
- 标签页按选中时的字重测宽。菜单栏空间不足时均分可用宽度，超高菜单可滚动。标题、快捷键及表格单元格按 UTF-8 字符边界截断。

### 5. 扩展与桌面进阶组件（21）
| `NodeKind` | 说明 |
|---|---|
| `Custom` | 自定义自绘组件（继承 `CustomWidget`，支持 `OnPaint`/`OnClick`/`OnTick`） |
| `NativeView` | 原生子视图嵌入宿主（如 WebView / 视频渲染面） |
| `Icon` | 矢量 SVG 图标（内置 1,000+ 图标，构建期自动按需裁剪） |
| `ContextMenu` | 右键上下文菜单 |
| `Segmented` | 分段控制器 |
| `CheckboxGroup` | 复选框组 |
| `ColorPicker` | 颜色选择器 |
| `DatePicker` | 日期选择器 |
| `Empty` | 空状态占位 |
| `Result` | 结果页反馈 |
| `Descriptions` | 描述列表 |
| `Link` | 超链接 |
| `Popover` | 气泡弹层 |
| `ProgressCircle` | 环形进度条 |
| `Ribbon` | Office 风格多标签功能区 |
| `StatusBar` | 底部状态栏 |
| `Transfer` | 穿梭框 |
| `Upload` | 文件上传区域（配合拖放与原生文件对话框） |
| `TimePicker` | 时间选择器 |
| `Calendar` | 月历视图 |
| `ButtonGroup` | 按钮组 |

### 6. 高级业务与状态组件（10）
| `NodeKind` | 说明 |
|---|---|
| `FloatButton` | 悬浮操作按钮 |
| `Watermark` | 平铺水印层 |
| `InputOtp` | 验证码分段输入框 |
| `Carousel` | 轮播图 |
| `Countdown` | 自动倒计时（启动/暂停/重启、自定义格式化与完成回调） |
| `NumberAnimation` | 数值滚动动画（起止值、时长、缓动、精度与完成回调） |
| `PageHeader` | 页头（返回按钮、标题与副标题） |
| `Cascader` | 级联选择器 |
| `RichText` | 富文本展示 |
| `Wizard` | 多步骤向导（步骤内容托管、上一步/下一步/完成事件） |

### 7. 菜单与高级输入（6）
| `NodeKind` | 说明 |
|---|---|
| `Dropdown` | 下拉菜单 |
| `AutoComplete` | 按输入内容筛选候选项 |
| `DateRangePicker` | 选择起止日期 |
| `TreeSelect` | 展开分支并选择层级节点 |
| `TagInput` | 输入、确认和移除标签 |
| `CommandPalette` | 按名称或快捷键搜索命令 |

---

## 二、数据绑定（实例字段 + 嵌套模型路径）

1. **声明式模板绑定**：在 HTML 中使用 `bind="FieldName"` 与 `@click="OnSave"` 直接绑定 `Window` 子类的实例字段与方法。
2. **类型化 `Bindable<T>` 与 `ModelBinder`**：支持深层嵌套路径（如 `user.profile.name`）、双向同步、路径变更订阅及类型安全读写，适用于表单状态与复杂领域模型同步。

---

## 三、皮肤、材质与动态 CSS 主题体系

- 默认列表显示 `porcelain`、`obsidian`、`songyan`、`qijin`、`zhusha`、`slate`、`qingci` 七套产品皮肤。兼容主题 `liquid`、`frosted`、`yueteng`、`shanmo`、`jilan`、`xingwu` 保留旧键名和中文名，可用 `SetTheme` 直接切换。切换内置皮肤时，输入值、编辑焦点、四档字号和控件高度保持一致。应用可在 CSS 中设置 `--theme-listed`，重新生成视图后生效。
- 青瓷开片以 `--card-material: crackle` 启用低对比裂纹和釉面反光。输入区和按钮使用 `ceramic`，不铺裂纹。编译期和运行时主题均可选该卡片材质。
- `stat`、`empty`、`result`、`upload` 生成卡片默认内距 12，内容间距分别为 4、8、8、8。它们和 `page-header` 都保留显式 `pad`、`gap`，包括零值。更新后请确保使用与包版本匹配的 `zanc`（视图预编译已内置于编译器进程内）。
- `PaletteTest` 对七套可选皮肤检查正文、辅助文字、徽标和按钮常用状态的前景与背景色。文字对比度至少 4.5∶1，进度条和滑块的渐变两端与轨道对比度至少 3∶1。
- **组件级材质与动效配置**：支持在 CSS 主题中独立指定 `--card-material`、`--field-material`、`--interactive-feedback`（如 `liquid`/`lacquer`/`glass`）、`--anim-btn`、`--anim-tab`、`--anim-switch` 与缓动曲线（`ease-out` / `spring-smooth` 等）。
- 材质与尺寸分开配置。松烟竹影使用纵向墨纹，绢白朱砂使用经纬纹，岩灰使用横向拉丝。玄漆描金在卡片内侧保留静态金线，主按钮有上下明暗反射。卡片与主按钮外缘使用 `--flow-border: #C38739 #FFF2BF 6200ms`。省略周期时为 3600ms，局部 `--flow-border: none` 可关闭。显式背景或边框优先于主题流光。禁用与加载中的按钮不播放流光。CSS 八位色写作 `#RRGGBBAA`，Zan 颜色整数为 `0xAARRGGBB`。
- `win.OpenSkinDrawer()` 打开换肤抽屉。标题与关闭按钮固定，正文包含动效开关和皮肤列表。可用宽度不足时双列变单列，超高时滚动。Tab 和 Shift+Tab 在关闭、开关与列表间循环，方向键、Home、End、PageUp 和 PageDown 移动焦点，回车或空格确认，Esc 关闭。焦点边框和当前选中标记分开显示。标题和动效文案可在 `GuiLocale` 配置。
- 调用 `win.SetAnimatedBackdrop(false)` 会冻结装饰流光，保留静态高光。加载器和骨架屏仍指示操作状态。
- **运行时动态加载第三方 CSS 皮肤**：
  ```zan
  // 从 CSS 字符串或磁盘文件热加载第三方主题
  string key = win.LoadThemeCss(cssText);
  win.SetTheme(key);

  string fileKey = win.LoadThemeCssFile("/path/to/custom-theme.css");
  win.SetTheme(fileKey);
  ```
  支持注释、`:root` 全局变量、多 `[data-theme="..."]` 区块、`var(--x)` 展开、`#RGB/#RRGGBB/#RRGGBBAA`、`rgb()/rgba()`、`linear-gradient()`、`box-shadow` 与 `backdrop-filter`。

---

## 四、底层原生能力与架构约束

- **高刷自适应调度（`Native/DisplayMetrics.zan`）**：自动探测当前显示器刷新率（macOS `NSScreen.maximumFramesPerSecond` / Windows `EnumDisplaySettingsW` / Linux XRandR，支持 `ZAN_GUI_REFRESH_HZ` 覆盖，默认兜底 60Hz），动态计算帧间隔驱动 `WindowRuntime`。
- **三端输入法与 Linux Wayland 原生支持**：macOS 原生 `NSTextInputClient`、Windows `ImmSetCompositionWindow` / `ImmSetCandidateWindow`（`Native/Win/ImeBridge.zan`）、Linux XIM/XIC `Xutf8LookupString`（`Native/Linux/XimBridge.zan`），以及 Linux 原生 Wayland SHM 窗口宿主（`Native/Linux/WaylandHost.zan`，按 `WAYLAND_DISPLAY` / `ZAN_GUI_BACKEND=wayland` 自动启用并在缺失合成器时无缝回退 X11）。
- **Vulkan 自适应呈现（`Gpu/VulkanPresentMode.zan`）**：自动探测表面支持的呈现模式，按 `MAILBOX > FIFO_RELAXED > FIFO` 择优。
- **键盘导航与原生无障碍协议桥接（`Native/AccessibilityBridge.zan`）**：全组件支持 `Tab`/`Shift+Tab`/方向键/`Home`/`End`/`PageUp`/`PageDown`/`Space`/`Enter`，提供 `Window.BuildAccessibilityTree()`、`AccessibilityNodeAt(x, y)`、`ExportAccessibilityJson()`，并桥接 macOS `NSAccessibility`、Windows `NotifyWinEvent`/UIA 与 Linux AT-SPI2。
- **多样式富文本、BiDi/RTL 与连字引擎（`Core/RichTextEngine.zan`）**：支持 `RichDocument` 内联编辑（插入/删除/范围套用样式与自动合并）、多色/字号/粗斜体/下划线/删除线/代码/超链接标记解析与往返序列化、UTF-8 码点级 UAX#9 双向 RTL 段落与镜像重排，以及常见拉丁与代码连字整形。

---

## 五、质量验证与实测性能基线

### 自动化回归
```bash
bash build.sh
```
包含严格空检查（`--strict-null`）、ARC 零泄漏检测（`--arc-guard --check-leaks`）、无头回归、皮肤交互测试与 **13 套内置主题和 1 套运行时 CSS 主题的代表性场景回放**（100% 和 150% 缩放）（`tests/VisualRegressionMatrixTest.zan`）。

`tests/fixtures/atlas/ComponentAtlasTest.zan` 在 macOS 上切换到模拟宿主前运行。85 种节点 × 7 套产品皮肤 × 两组输入 × 四档缩放共 4,760 组，核对外框尺寸跨主题一致、命中区域有效。100% 下另回放 1,190 张 CPU 样本，检查非空和成对差异。输入可能只改变文案或配置。Spacer 观察所在行，NativeView 观察占位与嵌入记录。兼容主题不参加逐项矩阵。

从包根导出原始样本（其他平台需可用的平台字体）。每条 `ATLAS` 记录依次为样本名、节点宽高、命令数、命中数、背景色。文件为逐行 RGB8，宽高各加 32 像素，四边各留 16 像素。

```bash
mkdir -p build/atlas
ZAN_GUI_ATLAS=1 build/gui_headless_test > build/atlas.tsv
```

`tests/ShadowTransitionTest.zan` 检查按钮、卡片和 Custom 宿主阴影纵向偏移、反向恢复、零值和脏区边界，并验证只配按下色的渐变容器。宿主 CSS 在内容裁剪前绘制，外阴影不扩大命中范围。自绘内容仍受裁剪，祖先裁剪依旧有效。共享间距和字号按物理像素就近舍入，等分轨道按累计边界分配。当前字重绘制仍为常规和粗体两档。

`tests/DataNavigationTest.zan` 检查六类数据和导航组件在七套可选主题、四档尺寸、四种缩放下的 672 组尺寸与字号组合。另测步骤条余数像素、时间轴末行和组合控件重新展开后的显式配置。同时检查表头分界像素、滚动末行、折叠分支、窄窗菜单、分页上限和连续翻页时的事件槽回收。

另对 `ControlSpacingTest.LineKinds()` 中 20 种单行控件逐个回放。七套可选主题各跑四档尺寸及 100%、125%、150%、200% 缩放，共 2,240 组。每组检查正常态非空、重复绘制一致、禁用态有差异且无光标或删除图标。该检查只比较同次运行的输出，仍需人工检查排版和对比度。

### 性能基准（`-O2`）
```bash
bash benchmarks/run_bench.sh
```
Apple Silicon 本机实测基线（`Zan.Gui` `-O2`）：

| 基准项 | 规模 | 实测耗时 | 吞吐 / 帧率 |
|---|---|---:|---:|
| 仪表盘布局计算 (`LayoutEngine.Layout`) | 505 节点 × 1,000 次 | 693.0 μs/frame | ~1,443 frames/s |
| 不可变帧包构建 (`FramePacket.Build`) | 505 节点 / 283 Cmds × 1,000 次 | 118.0 μs/frame | ~8,474 frames/s |
| 10,000 行虚拟列表高速滚动（CPU 全链路） | 1280×720, +45 行/帧 × 300 帧 | 2.04 ms/frame | **488 FPS** |
| 复杂多组件场景 CPU 光栅化 | 1280×720, 283 Cmds × 200 帧 | 1.95 ms/frame | **512 FPS** |
| GPU Quad 零分配合批 | 250 Quads × 1,000 帧 | 11.0 μs/frame | ~90,909 frames/s |
| 运行时动态 CSS 皮肤解析 (`RuntimeThemeLoader`) | 单套完整主题 × 1,000 次 | 15.0 μs/parse | ~66,666 parses/s |
