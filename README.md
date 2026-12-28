# Zan.Gui v2

极简原生跨平台 GUI 包（零旧框架依赖、单一 `Window` 基类、编译期二进制模板表、渲染/逻辑双线程物理隔离）。

## 核心特性
- **单一 `Window` 基类**：主窗口与子窗口完全同构，默认 `Show = true`，零 `Main()` / 零 `static` / 零 `Form`。
- **Vue 式纯实例视图**：`theme.css` + `*.html` + 纯实例 `*.zan`（字段即状态，方法即异步安全事件处理器）。
- **零膨胀编译期降维**：`tools/compile_views.py` 将静态 HTML/CSS 预编译为 8 字节/节点紧凑二进制模板表 + 按需小 `switch` 工厂（完整 Demo `-Oz` 仅 ~150 KB）。
- **渲染/逻辑物理隔离**：渲染线程（OS 主线程）只管原生事件、60fps 动画与绘制不可变 `FramePacket`，永远不跑业务代码；逻辑 Actor 线程独占 `Window` 与 `Node` 树，`RunAsync` / `Dispatch` 跨线程安全回派。
- **跨平台单点分派**：全包仅 `src/Zan/Gui/Native/PlatformHost.zan` 第 2 行一处 `#if`；`Mac/`、`Win/`、`Linux/` 目录内部零 `#if`，共同实现 `IWindowHost` 契约，支持 `PlatformHost.Use(mock)` 无头自动化测试。

## 构建与测试
```bash
bash build.sh
./build/zan_gui_demo
```
