# Zan.Gui

原生跨平台桌面 GUI 框架（单一 `Window` 基类、声明式 HTML+CSS 编译期视图、渲染/逻辑双线程 `FramePacket` 物理隔离、85 种组件与布局节点、0 ARC 泄漏）。

## 核心特性
- **单一 `Window` 基类**：主窗口与子窗口完全同构，默认 `Show = true`，零 `Main()` / 零 `static` / 零 `Form`。
- **Vue 式纯实例视图 + 模型绑定**：`theme.css` + `*.html` + 纯实例 `*.zan`（字段即状态，方法即异步安全事件处理器），并支持 `Bindable<T>` 与嵌套路径 `ModelBinder`。
- **零膨胀编译期降维**：纯 Zan 原生包级生成器 `zan-gui-gen`（`tools/gui_gen/`，由 `zanc` 自动触发，零 Python/脚本依赖）将静态 HTML/CSS 预编译为紧凑二进制模板表 + 按需裁剪 SVG 图标。
- **组件级材质与运行时动态皮肤**：默认展示浅色、极夜、松烟竹影、玄漆描金、绢白朱砂、岩灰和青瓷开片七套 CSS 皮肤，另保留 6 套兼容皮肤与组件级材质/动效曲线配置，同时支持 `LoadThemeCss` / `LoadThemeCssFile` 运行时热加载第三方 CSS 主题。
- **渲染/逻辑物理隔离与高刷自适应**：渲染线程（OS 主线程）基于 `DisplayMetrics` 自动适配高刷显示器，仅负责事件、动画与不可变 `FramePacket` 绘制（CPU / Metal / D3D12 / Vulkan 自适应呈现）；逻辑 Actor 线程独占 `Window` 与 `Node` 树。
- **跨平台完整原生体验**：三端统一 `IWindowHost` 契约，覆盖 macOS / Windows（含 IMM32 候选框跟随）/ Linux（含 XIM/XIC 输入法）、全组件键盘导航与无障碍树，支持 `PlatformHost.Use(mock)` 无头自动化测试。

## 共享布局与皮肤

工作台默认采用 16 的页面内边距、12 的分组间距和 8 的同行间距。先用 [组件尺寸表](docs/COMPONENTS.md#尺寸与留白) 对齐测量、绘制和命中范围，再通过 [主题 CSS](src/Zan/Gui/Themes/theme.css) 调整表面材质。修改内置主题后运行 `bash build.sh` 更新生成表并执行回归。

用 `win.SetTheme("qijin")` 查看玄漆描金。用 `win.SetAnimatedBackdrop(false)` 比较静止高光和流光，检查文字、焦点、边距与点击范围。局部样式可用 `--flow-border: none` 关闭边缘流光。验收时保留相同窗口、数据和缩放比例，分别记录像素回放和实机结果。

## 节点右键事件

给布局容器、按钮或自定义组件的宿主节点绑定 `OnContextMenu`。事件从命中节点 `Target` 依次传到父节点。`CurrentTarget` 是当前监听节点，`X/Y` 是窗口物理像素坐标，`LocalX/LocalY` 相对当前监听节点。设置 `Handled` 后停止冒泡。未处理的右键沿用原有行为，普通节点交给 `Window.OnRightClick`，自定义组件交给 `OnMouseDown`。

```csharp
Node popup = new Node(NodeKind.ContextMenu);
popup.Visible = false;
popup.AddMenuItem(new MenuItem("刷新", "refresh", "", Refresh));
row.OnContextMenu = (ContextMenuEvent e) => {
    popup.PopupX = e.X;
    popup.PopupY = e.Y;
    popup.Visible = true;
    e.Handled = true;
};
root.Add(popup);
```

## 构建、测试与性能基准

使用与包版本匹配的 `zan-gui-gen`。编译器优先搜索可执行文件所在目录，升级时检查那里是否仍有旧版生成器。包外应用可参照 `tests/fixtures/css/CssProbe.zan`，用独立命名空间中的 `Window` 子类、同名 HTML 和 CSS 验证生成结果。遇到生成代码访问内部主题字段或局部流光周期不生效时，先核对实际调用版本。

```bash
# 完整严格空检查 + ARC 零泄漏无头回归（含 13 套内置主题及 1 套运行时主题的代表性场景）+ Demo 编译
bash build.sh
./build/zan_gui_demo

# -O2 同条件性能基准测试
bash benchmarks/run_bench.sh
```

## 文档
- [组件与开发参考手册（85 种节点目录、数据绑定、动态皮肤与性能基线）](docs/COMPONENTS.md)
