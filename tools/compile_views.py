#!/usr/bin/env python3
"""
Zan.Gui 编译期视图与多 CSS 降维器（零膨胀方案）：
- 用法: python3 tools/compile_views.py [views_dir] [out_dir] [namespace] [--css extra.css ...] [--no-entry]
- 多 CSS 层叠加载：内置 Themes/theme.css -> 应用 theme.css -> 应用 *.css -> CLI --css -> HTML <link rel="stylesheet"> -> <style> -> 内联 style=""
- 完整选择器（标签/.class/#id/复合/后代/直接子代/逗号并列/:hover/:active/:focus/:disabled）与 var(--token) 编译期求值
- 静态复合组件（page-header/stat/empty/result/upload）编译期直接展开为原子节点
- 预编译为紧凑 10 字节/节点二进制模板表（支持 65535 节点/槽位） + 字符串池 + 按需小 switch 工厂 + Entry.g.zan
"""

from dataclasses import replace
from html.parser import HTMLParser
from pathlib import Path
import re
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from css import CssBundle, parse_node_style_block

ROOT = SCRIPT_DIR.parent

KIND_MAP = {
    ("div", "column"): (1, "NodeKind.Column"),
    ("div", "row"): (2, "NodeKind.Row"),
    ("div", "card"): (3, "NodeKind.Card"),
    ("h2", ""): (4, "NodeKind.Heading"),
    ("p", ""): (5, "NodeKind.Text"),
    ("p", "muted"): (6, "NodeKind.Muted"),
    ("button", ""): (7, "NodeKind.Button"),
    ("button", "primary"): (8, "NodeKind.PrimaryButton"),
    ("pulse", ""): (9, "NodeKind.Pulse"),
    ("input", ""): (10, "NodeKind.Input"),
    ("list", ""): (11, "NodeKind.List"),
    ("checkbox", ""): (12, "NodeKind.Checkbox"),
    ("switch", ""): (13, "NodeKind.Switch"),
    ("progress", ""): (14, "NodeKind.Progress"),
    ("tabs", ""): (15, "NodeKind.Tabs"),
    ("badge", ""): (16, "NodeKind.Badge"),
    ("hr", ""): (17, "NodeKind.Divider"),
    ("widget", ""): (18, "NodeKind.Custom"),
    ("native-view", ""): (19, "NodeKind.NativeView"),
    ("input-box", ""): (20, "NodeKind.InputBox"),
    ("div", "input-box"): (20, "NodeKind.InputBox"),
    ("scroll", ""): (21, "NodeKind.Scroll"),
    ("split", ""): (22, "NodeKind.Split"),
    ("modal", ""): (23, "NodeKind.Modal"),
    ("spacer", ""): (24, "NodeKind.Spacer"),
    ("alert", ""): (25, "NodeKind.Alert"),
    ("toast", ""): (26, "NodeKind.Toast"),
    ("avatar", ""): (27, "NodeKind.Avatar"),
    ("image", ""): (28, "NodeKind.Image"),
    ("textarea", ""): (29, "NodeKind.Textarea"),
    ("password", ""): (30, "NodeKind.Password"),
    ("slider", ""): (31, "NodeKind.Slider"),
    ("select", ""): (32, "NodeKind.Select"),
    ("radio", ""): (33, "NodeKind.RadioGroup"),
    ("stepper", ""): (34, "NodeKind.Stepper"),
    ("table", ""): (35, "NodeKind.Table"),
    ("tree", ""): (36, "NodeKind.Tree"),
    ("menubar", ""): (37, "NodeKind.MenuBar"),
    ("wrap", ""): (38, "NodeKind.Wrap"),
    ("div", "wrap"): (38, "NodeKind.Wrap"),
    ("grid", ""): (39, "NodeKind.Grid"),
    ("div", "grid"): (39, "NodeKind.Grid"),
    ("drawer", ""): (40, "NodeKind.Drawer"),
    ("collapse", ""): (41, "NodeKind.Collapse"),
    ("tag", ""): (42, "NodeKind.Tag"),
    ("breadcrumb", ""): (43, "NodeKind.Breadcrumb"),
    ("pagination", ""): (44, "NodeKind.Pagination"),
    ("steps", ""): (45, "NodeKind.Steps"),
    ("timeline", ""): (46, "NodeKind.Timeline"),
    ("spinner", ""): (47, "NodeKind.Spinner"),
    ("skeleton", ""): (48, "NodeKind.Skeleton"),
    ("rating", ""): (49, "NodeKind.Rating"),
    ("stat", ""): (50, "NodeKind.Stat"),
    ("icon", ""): (51, "NodeKind.Icon"),
    ("context-menu", ""): (52, "NodeKind.ContextMenu"),
    ("segmented", ""): (53, "NodeKind.Segmented"),
    ("checkbox-group", ""): (54, "NodeKind.CheckboxGroup"),
    ("colorpicker", ""): (55, "NodeKind.ColorPicker"),
    ("color-picker", ""): (55, "NodeKind.ColorPicker"),
    ("datepicker", ""): (56, "NodeKind.DatePicker"),
    ("date-picker", ""): (56, "NodeKind.DatePicker"),
    ("empty", ""): (57, "NodeKind.Empty"),
    ("result", ""): (58, "NodeKind.Result"),
    ("descriptions", ""): (59, "NodeKind.Descriptions"),
    ("link", ""): (60, "NodeKind.Link"),
    ("popover", ""): (61, "NodeKind.Popover"),
    ("progress-circle", ""): (62, "NodeKind.ProgressCircle"),
    ("ribbon", ""): (63, "NodeKind.Ribbon"),
    ("statusbar", ""): (64, "NodeKind.StatusBar"),
    ("status-bar", ""): (64, "NodeKind.StatusBar"),
    ("transfer", ""): (65, "NodeKind.Transfer"),
    ("upload", ""): (66, "NodeKind.Upload"),
    ("timepicker", ""): (67, "NodeKind.TimePicker"),
    ("time-picker", ""): (67, "NodeKind.TimePicker"),
    ("calendar", ""): (68, "NodeKind.Calendar"),
    ("button-group", ""): (69, "NodeKind.ButtonGroup"),
    ("buttongroup", ""): (69, "NodeKind.ButtonGroup"),
    ("float-button", ""): (70, "NodeKind.FloatButton"),
    ("watermark", ""): (71, "NodeKind.Watermark"),
    ("input-otp", ""): (72, "NodeKind.InputOtp"),
    ("carousel", ""): (73, "NodeKind.Carousel"),
    ("countdown", ""): (74, "NodeKind.Countdown"),
    ("number-animation", ""): (75, "NodeKind.NumberAnimation"),
    ("wizard", ""): (79, "NodeKind.Wizard"),
    ("dropdown", ""): (80, "NodeKind.Dropdown"),
    ("autocomplete", ""): (81, "NodeKind.AutoComplete"),
    ("auto-complete", ""): (81, "NodeKind.AutoComplete"),
    ("daterangepicker", ""): (82, "NodeKind.DateRangePicker"),
    ("date-range-picker", ""): (82, "NodeKind.DateRangePicker"),
    ("treeselect", ""): (83, "NodeKind.TreeSelect"),
    ("tree-select", ""): (83, "NodeKind.TreeSelect"),
    ("taginput", ""): (84, "NodeKind.TagInput"),
    ("tag-input", ""): (84, "NodeKind.TagInput"),
    ("commandpalette", ""): (85, "NodeKind.CommandPalette"),
    ("command-palette", ""): (85, "NodeKind.CommandPalette"),
    ("page-header", ""): (76, "NodeKind.PageHeader"),
    ("cascader", ""): (77, "NodeKind.Cascader"),
    ("rich-text", ""): (78, "NodeKind.RichText"),
    ("titlebar", ""): (2, "NodeKind.Row"),
}

VOID_TAGS = (
    "input", "hr", "progress", "tabs", "widget", "native-view",
    "spacer", "toast", "image", "textarea", "password", "slider",
    "select", "radio", "stepper", "table", "tree", "menubar",
    "breadcrumb", "pagination", "steps", "timeline", "spinner",
    "skeleton", "rating", "icon", "context-menu",
    "segmented", "checkbox-group", "colorpicker", "color-picker", "datepicker", "date-picker",
    "empty", "result", "descriptions", "progress-circle",
    "ribbon", "statusbar", "status-bar", "transfer", "upload", "timepicker", "time-picker", "calendar",
    "button-group", "buttongroup",
    "float-button", "watermark", "input-otp", "carousel", "countdown", "number-animation", "page-header", "cascader", "rich-text", "wizard",
    "dropdown", "autocomplete", "auto-complete", "daterangepicker", "date-range-picker", "treeselect", "tree-select", "taginput", "tag-input", "commandpalette", "command-palette",
)


class ViewNode:
    def __init__(self, tag: str, kind_id: int, kind_const: str, parent_idx: int, attrs: dict[str, str]):
        self.tag = tag
        self.kind_id = kind_id
        self.kind_const = kind_const
        self.parent_idx = parent_idx
        self.attrs = attrs
        self.text_parts: list[str] = []
        self.slot_id = -1

    @property
    def text(self) -> str:
        if self.tag in ("input", "textarea", "password"):
            return self.attrs.get("placeholder", "")
        if self.tag == "icon" and "name" in self.attrs:
            return self.attrs["name"]
        if self.tag in ("modal", "drawer", "collapse", "spinner", "empty", "result", "upload") and "title" in self.attrs:
            return self.attrs["title"]
        return " ".join(p.strip() for p in self.text_parts if p.strip())


class ViewHtmlParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.win_title = "Zan Window"
        self.win_width = 520
        self.win_height = 340
        self.nodes: list[ViewNode] = []
        self.stack: list[int] = []
        self.linked_css: list[str] = []
        self.inline_styles: list[str] = []
        self._in_style = False
        self.titlebar_node_idx = -1
        self.titlebar_end_idx = -1
        self.titlebar_hide_pills = False

    def _emit(self, tag: str, cls_key: str, parent_idx: int, attrs: dict[str, str], text: str = "") -> int:
        kind_id, kind_const = KIND_MAP[(tag, cls_key)]
        idx = len(self.nodes)
        n = ViewNode(tag, kind_id, kind_const, parent_idx, attrs)
        if text:
            n.text_parts.append(text)
        self.nodes.append(n)
        return idx

    def _layout_attrs(self, attrs: dict[str, str], extra: dict[str, str]) -> dict[str, str]:
        out = dict(extra)
        for k in ("id", "flex", "height", "style", "tooltip"):
            if k in attrs and attrs[k]:
                out[k] = attrs[k]
        if attrs.get("class"):
            out["class"] = (out.get("class", "") + " " + attrs["class"]).strip()
        return out

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]):
        attrs = {k: (v or "") for k, v in attrs_list}
        if tag == "window":
            if "title" in attrs:
                self.win_title = attrs["title"]
            if "width" in attrs:
                self.win_width = int(attrs["width"])
            if "height" in attrs:
                self.win_height = int(attrs["height"])
            return
        if tag == "link" and attrs.get("rel", "").lower() == "stylesheet" and attrs.get("href"):
            self.linked_css.append(attrs["href"].strip())
            return
        if tag == "style":
            self._in_style = True
            return

        parent_idx = self.stack[-1] if self.stack else 0

        # 编译期展开 5 个静态结构组合组件
        if tag == "page-header":
            row_idx = self._emit("div", "row", parent_idx, self._layout_attrs(attrs, {"class": "row", "gap": "10"}))
            btn_attrs: dict[str, str] = {"icon": "arrow-left", "size": "sm"}
            if attrs.get("@click"):
                btn_attrs["@click"] = attrs["@click"]
            self._emit("button", "", row_idx, btn_attrs, "返回")
            col_idx = self._emit("div", "column", row_idx, {"class": "column", "flex": "1", "gap": "2"})
            h_attrs: dict[str, str] = {"bind": attrs["bind"]} if attrs.get("bind") else {}
            self._emit("h2", "", col_idx, h_attrs, attrs.get("title", ""))
            sub = attrs.get("placeholder", "") or attrs.get("desc", "")
            if sub:
                self._emit("p", "muted", col_idx, {"class": "muted"}, sub)
            return

        if tag == "stat":
            card_idx = self._emit("div", "card", parent_idx, self._layout_attrs(attrs, {"class": "card", "pad": "10", "gap": "4"}))
            lbl = attrs.get("label", "") or attrs.get("placeholder", "")
            if lbl:
                self._emit("p", "muted", card_idx, {"class": "muted"}, lbl)
            val_attrs: dict[str, str] = {"bind": attrs["bind"]} if attrs.get("bind") else {}
            val_idx = self._emit("h2", "", card_idx, val_attrs)
            self.stack.append(card_idx)
            self.stack.append(val_idx)
            return

        if tag == "empty":
            card_idx = self._emit("div", "card", parent_idx, self._layout_attrs(attrs, {"class": "card", "pad": "16", "gap": "8"}))
            row_idx = self._emit("div", "row", card_idx, {"class": "row", "gap": "8"})
            self._emit("icon", "", row_idx, {"name": attrs.get("icon", "") or "inbox"})
            t_attrs: dict[str, str] = {"class": "muted", "flex": "1"}
            if attrs.get("bind"):
                t_attrs["bind"] = attrs["bind"]
            self._emit("p", "muted", row_idx, t_attrs, attrs.get("title", "") or "暂无数据")
            return

        if tag == "result":
            card_idx = self._emit("div", "card", parent_idx, self._layout_attrs(attrs, {"class": "card", "pad": "14", "gap": "6"}))
            row_idx = self._emit("div", "row", card_idx, {"class": "row", "gap": "8"})
            var = attrs.get("variant", "")
            ico_name = attrs.get("icon", "") or ("alert-circle" if var in ("error", "danger") else "circle-check")
            self._emit("icon", "", row_idx, {"name": ico_name})
            h_attrs2: dict[str, str] = {"flex": "1"}
            if attrs.get("bind"):
                h_attrs2["bind"] = attrs["bind"]
            self._emit("h2", "", row_idx, h_attrs2, attrs.get("title", "") or "操作完成")
            desc = attrs.get("placeholder", "") or attrs.get("desc", "")
            if desc:
                self._emit("p", "muted", card_idx, {"class": "muted"}, desc)
            return

        if tag == "upload":
            card_idx = self._emit("div", "card", parent_idx, self._layout_attrs(attrs, {"class": "card", "pad": "12", "gap": "6"}))
            row_idx = self._emit("div", "row", card_idx, {"class": "row", "gap": "10"})
            self._emit("icon", "", row_idx, {"name": attrs.get("icon", "") or "upload"})
            col_idx = self._emit("div", "column", row_idx, {"class": "column", "flex": "1", "gap": "2"})
            self._emit("p", "", col_idx, {}, attrs.get("title", "") or "点击或拖拽文件到此处上传")
            self._emit("p", "muted", col_idx, {"class": "muted"}, attrs.get("placeholder", "") or "支持任意本地文件")
            btn_attrs2: dict[str, str] = {"icon": "folder", "size": "sm"}
            if attrs.get("@click"):
                btn_attrs2["@click"] = attrs["@click"]
            self._emit("button", "", row_idx, btn_attrs2, "选择文件")
            return

        cls_tokens = [c.strip() for c in attrs.get("class", "").split() if c.strip()]
        key = None
        for tok in cls_tokens:
            if (tag, tok) in KIND_MAP:
                key = (tag, tok)
                break
        if key is None:
            key = (tag, "")
        if key not in KIND_MAP:
            raise ValueError(f"Unsupported tag/class: <{tag} class='{attrs.get('class', '')}'>")

        kind_id, kind_const = KIND_MAP[key]
        idx = len(self.nodes)
        if tag == "titlebar":
            if "gap" not in attrs:
                attrs["gap"] = "6"
            self.titlebar_node_idx = idx
            if attrs.get("system-pills", "").lower() == "false":
                self.titlebar_hide_pills = True
        self.nodes.append(ViewNode(tag, kind_id, kind_const, parent_idx, attrs))
        if tag not in VOID_TAGS:
            self.stack.append(idx)

    def handle_endtag(self, tag: str):
        if tag == "style":
            self._in_style = False
            return
        if tag == "window" or tag == "link" or tag in VOID_TAGS:
            return
        if tag == "stat":
            if len(self.stack) >= 2:
                self.stack.pop()
                self.stack.pop()
            return
        if tag == "titlebar":
            self.titlebar_end_idx = len(self.nodes)
        if self.stack:
            self.stack.pop()

    def handle_data(self, data: str):
        if self._in_style:
            if data.strip():
                self.inline_styles.append(data)
            return
        if self.stack and data.strip():
            self.nodes[self.stack[-1]].text_parts.append(data)


def zan_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")


INT_FIELDS = {
    "PanelEnterMs", "PanelExitMs", "PanelOffset", "Spring", "PressDurationMs",
    "ShadowBlur", "ShadowOffsetY", "FlowBorderMs", "TransitionMs", "Radius",
    "BackdropBlur", "SpotlightRadius",
    "MotionProfile", "InteractiveFeedback", "CardMaterial", "FieldMaterial",
    "AnimBtnMs", "AnimBtnCurve", "AnimTabMs", "AnimTabCurve", "AnimSwitchMs", "AnimSwitchCurve",
}
BOOL_FIELDS = {"SurfaceHorizontal"}


def emit_theme_assignments(target_var: str, tokens: dict[str, object], indent: str) -> str:
    lines: list[str] = []
    for prop, val in tokens.items():
        if prop == "Name":
            lines.append(f'{indent}{target_var}.Name = "{zan_escape(str(val))}";')
        elif prop == "PreviewColors":
            colors = ", ".join(f"unchecked((int)0x{c:08X}U)" for c in val)
            lines.append(f"{indent}{target_var}.PreviewColors = new int[] {{ {colors} }};")
        elif prop in BOOL_FIELDS:
            lines.append(f"{indent}{target_var}.{prop} = {'true' if val else 'false'};")
        elif prop in INT_FIELDS:
            lines.append(f"{indent}{target_var}.{prop} = {int(val)};")
        else:
            lines.append(f"{indent}{target_var}.{prop} = unchecked((int)0x{int(val):08X}U);")
    return "\n".join(lines)


def emit_resolve_css_theme(root_tokens: dict[str, object], named_themes: dict[str, dict[str, object]]) -> str:
    if not named_themes and not root_tokens:
        return ""
    blocks: list[str] = []
    keys_list: list[str] = []
    names_list: list[str] = []
    root_name = str(root_tokens.get("Name", "default"))
    if root_tokens:
        keys_list.append("obsidian")
        names_list.append(root_name)
        assigns = emit_theme_assignments("t", root_tokens, "            ")
        blocks.append(
            f'        if (k == "default" || k == "obsidian" || k == "{zan_escape(root_name.lower())}") {{\n'
            f"            Theme t = new Theme();\n{assigns}\n            return t;\n        }}"
        )
    for key, tokens in named_themes.items():
        tokens = tokens.copy()
        display_name = str(tokens.get("Name", key))
        if tokens.pop("_listed", True):
            keys_list.append(key)
            names_list.append(display_name)
        cond = f'k == "{zan_escape(key.lower())}"'
        if display_name.lower() != key.lower():
            cond += f' || k == "{zan_escape(display_name.lower())}"'
        assigns = emit_theme_assignments("t", tokens, "            ")
        blocks.append(f"        if ({cond}) {{\n            Theme t = new Theme();\n{assigns}\n            return t;\n        }}")
    keys_lit = ", ".join(f'"{zan_escape(k)}"' for k in keys_list)
    names_lit = ", ".join(f'"{zan_escape(n)}"' for n in names_list)
    return (
        "\n    public override string[] GetCssThemeKeys() {\n"
        f"        return new string[] {{ {keys_lit} }};\n    }}\n"
        "\n    public override string[] GetCssThemeNames() {\n"
        f"        return new string[] {{ {names_lit} }};\n    }}\n"
        "\n    protected override Theme? ResolveCssTheme(string name) {\n"
        "        if (name == null) { return null; }\n        string k = name.ToLower();\n"
        + "\n".join(blocks)
        + "\n        return null;\n    }\n"
    )


NODE_STYLE_INT_FIELDS = {
    "BorderWidth", "BorderLeftWidth", "Radius", "FontSize", "Bold", "TextAlign",
    "LineHeight", "TextDecoration", "BackdropBlur", "ShadowBlur", "ShadowOffsetY", "Opacity",
    "WidthPx", "WidthPct", "MinWidthPx", "MaxWidthPx", "HeightPct", "MinHeightPx", "MaxHeightPx",
    "PadTop", "PadRight", "PadBottom", "PadLeft",
    "MarginTop", "MarginRight", "MarginBottom", "MarginLeft",
    "FlexDirection", "JustifyContent", "AlignItems", "PosMode", "PosTop", "PosRight", "PosBottom", "PosLeft",
    "OffsetX", "OffsetY", "ZIndex", "TransitionMs",
}
NODE_STYLE_BOOL_FIELDS = {"BgHorizontal", "NoWrap", "TextOverflowEllipsis", "HasPosRight", "HasPosBottom", "Hidden", "Invisible", "OverflowHidden"}


def emit_node_style_lines(sid: int, merged_style: dict[str, object]) -> list[str]:
    props = {k: v for k, v in merged_style.items() if not k.startswith("_")}
    if not props:
        return []
    lines = [f"        Node? stn{sid} = this.Slots[{sid}]; if (stn{sid} != null) {{ NodeStyle ns{sid} = new NodeStyle();"]
    for prop, val in props.items():
        if prop in NODE_STYLE_BOOL_FIELDS:
            lines.append(f"            ns{sid}.{prop} = {'true' if val else 'false'};")
        elif prop in NODE_STYLE_INT_FIELDS:
            lines.append(f"            ns{sid}.{prop} = {int(val)};")
        else:
            lines.append(f"            ns{sid}.{prop} = unchecked((int)0x{int(val):08X}U);")
    lines.append(f"            stn{sid}.Style = ns{sid}; }}")
    return lines


def clone_bundle(src: CssBundle) -> CssBundle:
    return CssBundle(
        root_tokens=dict(src.root_tokens),
        named_themes={k: dict(v) for k, v in src.named_themes.items()},
        css_vars=dict(src.css_vars),
        rules=list(src.rules),
        loaded_files=list(src.loaded_files),
    )


def generate_view(html_path: Path, base_bundle: CssBundle, ns: str) -> str:
    class_name = html_path.stem
    parser = ViewHtmlParser()
    parser.feed(html_path.read_text(encoding="utf-8"))

    # 若 <titlebar> 写在 <window> 内最前面（位于主内容根之前），将其子树移到末尾并挂到主内容根下，构建时再自动拆离至 this.TitleBarNode
    if parser.titlebar_node_idx == 0 and parser.titlebar_end_idx > 0 and parser.titlebar_end_idx < len(parser.nodes):
        tb_end = parser.titlebar_end_idx
        main_indices = list(range(tb_end, len(parser.nodes)))
        tb_indices = list(range(0, tb_end))
        order = main_indices + tb_indices
        old_to_new = {old_i: new_i for new_i, old_i in enumerate(order)}
        new_nodes: list[ViewNode] = []
        for new_i, old_i in enumerate(order):
            nd = parser.nodes[old_i]
            if old_i == main_indices[0] or old_i == 0:
                nd.parent_idx = 0
            else:
                nd.parent_idx = old_to_new[nd.parent_idx]
            new_nodes.append(nd)
        parser.nodes = new_nodes
        parser.titlebar_node_idx = old_to_new[0]

    # 视图级多 CSS 层叠（<link rel="stylesheet"> + <style>）
    view_bundle = clone_bundle(base_bundle) if (parser.linked_css or parser.inline_styles) else base_bundle
    if parser.linked_css or parser.inline_styles:
        seen = {Path(p).resolve() for p in view_bundle.loaded_files}
        for href in parser.linked_css:
            view_bundle.load_file(html_path.parent / href, seen)
        for style_text in parser.inline_styles:
            view_bundle.load_text(style_text, html_path.parent, seen)

    strings: list[str] = []
    string_map: dict[str, int] = {}

    def intern(s: str) -> int:
        if not s:
            return 0
        if s not in string_map:
            strings.append(s)
            string_map[s] = len(strings)
        return string_map[s]

    slot_count = 0
    used_kinds: dict[int, str] = {}
    bind_lines: list[str] = []
    sync_lines: list[str] = []
    table_bytes: list[int] = []

    for node_idx, node in enumerate(parser.nodes):
        used_kinds[node.kind_id] = node.kind_const
        bind_prop = node.attrs.get("bind", "").strip()
        disabled_prop = node.attrs.get(":disabled", "").strip()
        loading_prop = node.attrs.get(":loading", "").strip()
        click_method = node.attrs.get("@click", "").strip()
        change_method = node.attrs.get("@change", "").strip()
        toggle_method = node.attrs.get("@toggle", "").strip()
        submit_method = node.attrs.get("@submit", "").strip()
        select_method = node.attrs.get("@select", "").strip()
        items_attr = node.attrs.get("items", "").strip()
        cols_attr = node.attrs.get("cols", "").strip() or node.attrs.get("label", "").strip() or node.attrs.get("tabs", "").strip() or (node.attrs.get("title", "").strip() if node.tag == "popover" else "")
        min_attr = node.attrs.get("min", "").strip()
        max_attr = node.attrs.get("max", "").strip()
        tooltip_attr = node.attrs.get("tooltip", "").strip()
        icon_attr = node.attrs.get("icon", "").strip()
        icon_pos_attr = node.attrs.get("icon-pos", "").strip()
        prefix_icon_attr = node.attrs.get("prefix-icon", "").strip()
        suffix_icon_attr = node.attrs.get("suffix-icon", "").strip()
        variant_attr = node.attrs.get("variant", "").strip()
        size_attr = node.attrs.get("size", "").strip()
        round_attr = "round" in node.attrs and node.attrs.get("round", "").lower() != "false"
        vertical_attr = "vertical" in node.attrs and node.attrs.get("vertical", "").lower() != "false"
        loading_attr = "loading" in node.attrs and node.attrs.get("loading", "").lower() != "false"
        clearable_attr = "clearable" in node.attrs and node.attrs.get("clearable", "").lower() != "false"
        filterable_attr = "filterable" in node.attrs and node.attrs.get("filterable", "").lower() != "false"
        readonly_attr = "readonly" in node.attrs and node.attrs.get("readonly", "").lower() != "false"
        closable_attr = "closable" in node.attrs and node.attrs.get("closable", "").lower() != "false"
        show_count_attr = "show-count" in node.attrs and node.attrs.get("show-count", "").lower() != "false"
        maxlength_attr = node.attrs.get("maxlength", "").strip()
        desc_attr = node.attrs.get("desc", "").strip() or node.attrs.get("content", "").strip() or (node.attrs.get("placeholder", "").strip() if node.tag in ("select", "upload", "empty", "result", "popover") else "")
        inline_style = node.attrs.get("style", "").strip()
        cls_tokens = [c.strip() for c in node.attrs.get("class", "").split() if c.strip()]

        merged_style = view_bundle.match_node(parser.nodes, node_idx)
        if inline_style:
            merged_style.update(parse_node_style_block(inline_style, view_bundle.css_vars))

        fixed_h = int(node.attrs.get("height", "0"))
        if fixed_h == 0 and "_NodeFixedHeight" in merged_style:
            fixed_h = int(merged_style["_NodeFixedHeight"])
        if not cols_attr and "_NodeColumns" in merged_style:
            cols_attr = str(merged_style["_NodeColumns"])

        has_node_style = any(not k.startswith("_") for k in merged_style)
        is_scrollable_container = (
            node.tag in ("scroll", "wrap", "grid", "drawer", "collapse", "timeline", "context-menu", "colorpicker", "color-picker", "datepicker", "date-picker", "popover", "timepicker", "time-picker", "calendar", "ribbon", "transfer", "upload", "split", "cascader", "carousel", "input-otp", "float-button")
            or (node.tag == "div" and any(c in ("column", "card", "wrap", "grid") for c in cls_tokens))
        )
        has_declarative = bool(
            icon_attr or icon_pos_attr or prefix_icon_attr or suffix_icon_attr or variant_attr or size_attr
            or round_attr or vertical_attr or loading_attr or loading_prop or clearable_attr or filterable_attr or readonly_attr
            or closable_attr or show_count_attr or maxlength_attr or desc_attr
        )
        is_dynamic = bool(
            bind_prop or disabled_prop or click_method or change_method or toggle_method
            or submit_method or select_method or items_attr or cols_attr or min_attr or max_attr
            or tooltip_attr or has_node_style or fixed_h > 0 or is_scrollable_container or has_declarative
            or node.tag == "titlebar"
        )
        if is_dynamic:
            node.slot_id = slot_count
            slot_count += 1
            sid = node.slot_id
            if fixed_h > 0:
                bind_lines.append(f"        Node? fh{sid} = this.Slots[{sid}]; if (fh{sid} != null) {{ fh{sid}.FixedHeight = {fixed_h}; }}")
            if tooltip_attr:
                bind_lines.append(f'        Node? tt{sid} = this.Slots[{sid}]; if (tt{sid} != null) {{ tt{sid}.Tooltip = "{zan_escape(tooltip_attr)}"; }}')
            if has_declarative:
                props_parts: list[str] = []
                if icon_attr: props_parts.append(f'dc{sid}.Icon = "{zan_escape(icon_attr)}";')
                if icon_pos_attr: props_parts.append(f'dc{sid}.IconPos = "{zan_escape(icon_pos_attr)}";')
                if prefix_icon_attr: props_parts.append(f'dc{sid}.PrefixIcon = "{zan_escape(prefix_icon_attr)}";')
                if suffix_icon_attr: props_parts.append(f'dc{sid}.SuffixIcon = "{zan_escape(suffix_icon_attr)}";')
                if variant_attr: props_parts.append(f'dc{sid}.Variant = "{zan_escape(variant_attr)}";')
                if size_attr: props_parts.append(f'dc{sid}.Size = "{zan_escape(size_attr)}";')
                if round_attr: props_parts.append(f"dc{sid}.Round = true;")
                if vertical_attr: props_parts.append(f"dc{sid}.Vertical = true;")
                if loading_attr: props_parts.append(f"dc{sid}.Loading = true;")
                if clearable_attr: props_parts.append(f"dc{sid}.Clearable = true;")
                if filterable_attr: props_parts.append(f"dc{sid}.Filterable = true;")
                if readonly_attr: props_parts.append(f"dc{sid}.ReadOnly = true;")
                if closable_attr: props_parts.append(f"dc{sid}.Closable = true;")
                if show_count_attr: props_parts.append(f"dc{sid}.ShowCount = true;")
                if maxlength_attr: props_parts.append(f"dc{sid}.MaxLength = {int(maxlength_attr)};")
                if desc_attr: props_parts.append(f'dc{sid}.Placeholder = "{zan_escape(desc_attr)}";')
                if props_parts:
                    bind_lines.append(f"        Node? dc{sid} = this.Slots[{sid}]; if (dc{sid} != null) {{ {' '.join(props_parts)} }}")
            if has_node_style:
                bind_lines.extend(emit_node_style_lines(sid, merged_style))
            if cols_attr:
                bind_lines.append(f'        Node? cl{sid} = this.Slots[{sid}]; if (cl{sid} != null) {{ cl{sid}.Columns = "{zan_escape(cols_attr)}"; }}')
            if min_attr:
                bind_lines.append(f"        Node? mn{sid} = this.Slots[{sid}]; if (mn{sid} != null) {{ mn{sid}.MinValue = {int(min_attr)}; }}")
            if max_attr:
                bind_lines.append(f"        Node? mx{sid} = this.Slots[{sid}]; if (mx{sid} != null) {{ mx{sid}.MaxValue = {int(max_attr)}; }}")
            if items_attr == "@themes":
                bind_lines.append(f"        Node? it{sid} = this.Slots[{sid}]; if (it{sid} != null) {{ string[] _tn{sid} = this.GetCssThemeNames(); for (int _ti{sid} = 0; _ti{sid} < _tn{sid}.Length; _ti{sid} = _ti{sid} + 1) {{ it{sid}.Items.Add(_tn{sid}[_ti{sid}]); }} }}")
            elif items_attr:
                parts = [p.strip() for p in items_attr.split("|") if p.strip()]
                add_stmts = " ".join(f'it{sid}.Items.Add("{zan_escape(p)}");' for p in parts)
                bind_lines.append(f"        Node? it{sid} = this.Slots[{sid}]; if (it{sid} != null) {{ {add_stmts} }}")
            if click_method:
                bind_lines.append(f"        Node? ck{sid} = this.Slots[{sid}]; if (ck{sid} != null) {{ ck{sid}.OnClick = () => {{ this.{click_method}(); }}; }}")
            if change_method:
                bind_lines.append(f"        Node? cg{sid} = this.Slots[{sid}]; if (cg{sid} != null) {{ cg{sid}.OnChange = (string v) => {{ this.{change_method}(v); }}; }}")
            if toggle_method:
                bind_lines.append(f"        Node? tg{sid} = this.Slots[{sid}]; if (tg{sid} != null) {{ tg{sid}.OnToggle = (bool v) => {{ this.{toggle_method}(v); }}; }}")
            if submit_method:
                bind_lines.append(f"        Node? sb{sid} = this.Slots[{sid}]; if (sb{sid} != null) {{ sb{sid}.OnSubmit = () => {{ this.{submit_method}(); }}; }}")
            if select_method:
                bind_lines.append(f"        Node? sl{sid} = this.Slots[{sid}]; if (sl{sid} != null) {{ sl{sid}.OnSelect = (int idx) => {{ this.{select_method}(idx); }}; }}")
            if bind_prop or disabled_prop or loading_prop:
                sync_lines.append(f"        Node? s{sid} = this.Slots[{sid}];")

                def _emit_path_assign(target_expr: str, raw_path: str) -> str:
                    parts = [p.strip() for p in raw_path.split(".") if p.strip()]
                    if len(parts) <= 1:
                        return f"        if (s{sid} != null) {{ {target_expr} = this.{raw_path}; }}"
                    guards = [f"s{sid} != null"]
                    prefix = "this"
                    for seg in parts[:-1]:
                        prefix = f"{prefix}.{seg}"
                        guards.append(f"{prefix} != null")
                    return f"        if ({' && '.join(guards)}) {{ {target_expr} = this.{'.'.join(parts)}; }}"

                if bind_prop:
                    if node.tag in ("list", "table", "tree", "timeline", "descriptions", "statusbar", "status-bar") or (node.tag in ("ribbon", "transfer") and not items_attr):
                        sync_lines.append(_emit_path_assign(f"s{sid}.Items", bind_prop))
                    elif node.tag in ("checkbox", "switch", "collapse"):
                        sync_lines.append(_emit_path_assign(f"s{sid}.Checked", bind_prop))
                    elif node.tag in ("modal", "drawer", "context-menu"):
                        sync_lines.append(_emit_path_assign(f"s{sid}.Visible", bind_prop))
                    elif node.tag in ("progress", "progress-circle", "slider", "stepper", "pagination", "rating", "checkbox-group", "transfer", "calendar", "ribbon", "countdown", "number-animation"):
                        sync_lines.append(_emit_path_assign(f"s{sid}.Value", bind_prop))
                    elif node.tag in ("tabs", "select", "radio", "menubar", "breadcrumb", "steps", "segmented", "button-group", "buttongroup", "carousel", "cascader", "wizard"):
                        sync_lines.append(_emit_path_assign(f"s{sid}.SelectedIndex", bind_prop))
                    elif node.tag == "image":
                        sync_lines.append(_emit_path_assign(f"s{sid}.Image", bind_prop))
                    elif node.tag == "widget":
                        sync_lines.append(_emit_path_assign(f"s{sid}.Widget", bind_prop))
                    elif node.tag == "native-view":
                        sync_lines.append(_emit_path_assign(f"s{sid}.Embed", bind_prop))
                    else:
                        sync_lines.append(_emit_path_assign(f"s{sid}.Text", bind_prop))
                if disabled_prop:
                    sync_lines.append(_emit_path_assign(f"s{sid}.Disabled", disabled_prop))
                if loading_prop:
                    sync_lines.append(_emit_path_assign(f"s{sid}.Loading", loading_prop))

        pad = int(node.attrs["pad"]) if "pad" in node.attrs and node.attrs["pad"] else int(merged_style.get("_NodePadding", 0))
        gap = int(node.attrs["gap"]) if "gap" in node.attrs and node.attrs["gap"] else int(merged_style.get("_NodeGap", 12))
        flex = int(node.attrs["flex"]) if "flex" in node.attrs and node.attrs["flex"] else int(merged_style.get("_NodeFlex", 0))
        str_idx = intern(node.text)
        slot_enc = (node.slot_id + 1) if node.slot_id >= 0 else 0
        table_bytes.extend([
            node.kind_id & 0xFF,
            (node.parent_idx >> 8) & 0xFF,
            node.parent_idx & 0xFF,
            (slot_enc >> 8) & 0xFF,
            slot_enc & 0xFF,
            pad & 0xFF,
            gap & 0xFF,
            (str_idx >> 8) & 0xFF,
            str_idx & 0xFF,
            flex & 0xFF,
        ])

    bytes_lit = ", ".join(f"(byte){b}" for b in table_bytes)
    strings_lit = ", ".join(f'"{zan_escape(s)}"' for s in strings)
    switch_cases = "\n".join(
        f"            if (kind == {kid}) {{ return new Node({kconst}); }}"
        for kid, kconst in sorted(used_kinds.items())
    )
    theme_lines = emit_theme_assignments("this.Theme", view_bundle.root_tokens, "        ")
    resolve_css_block = emit_resolve_css_theme(view_bundle.root_tokens, view_bundle.named_themes)
    if parser.titlebar_node_idx >= 0:
        tb_sid = parser.nodes[parser.titlebar_node_idx].slot_id
        if tb_sid >= 0:
            bind_lines.append(
                f"        Node? _tb = this.Slots[{tb_sid}]; if (_tb != null) {{ "
                f"this.TitleBarNode = _tb; "
                f"Node? _rn = this.RootNode; "
                f"if (_rn != null) {{ for (int _tbi = _rn.Children.Count - 1; _tbi >= 0; _tbi = _tbi - 1) {{ if (_rn.Children[_tbi] == _tb) {{ _rn.Children.RemoveAt(_tbi); break; }} }} }} "
                f"}}"
            )
        if parser.titlebar_hide_pills:
            bind_lines.append("        this.ShowSystemTitleBarPills = false;")
    bind_block = "\n".join(bind_lines)
    sync_block = "\n".join(sync_lines) if sync_lines else "        // 无动态绑定槽位"

    return f"""// 自动生成文件（由 tools/compile_views.py 预编译 {html_path.name}），请勿手动修改。
using Zan.Gui;
using Zan.Gui.Core;

namespace {ns};

public partial class {class_name} {{
    static byte[] _tplBytes = new byte[] {{ {bytes_lit} }};
    static string[] _tplStrings = new string[] {{ {strings_lit} }};

    static Node _createNode(int kind) {{
{switch_cases}
        return new Node(NodeKind.Column);
    }}

    protected override void BuildGeneratedView() {{
        if (this.Title == "Zan Window") {{ this.Title = "{zan_escape(parser.win_title)}"; }}
        this.Width = {parser.win_width};
        this.Height = {parser.win_height};
{theme_lines}
        Node?[] slots;
        this.RootNode = TemplateTable.Instantiate({class_name}._tplBytes, {class_name}._tplStrings, {class_name}._createNode, {slot_count}, out slots);
        this.Slots = slots;
{bind_block}
    }}

    protected override void SyncGeneratedState() {{
{sync_block}
    }}{resolve_css_block}}}
"""


def load_icon_catalog() -> dict[str, str]:
    cat_path = ROOT / "src" / "Zan" / "Gui" / "Render" / "IconCatalog.zan"
    if not cat_path.exists():
        return {}
    text = cat_path.read_text(encoding="utf-8")
    icons: dict[str, str] = {}
    for m in re.finditer(r'private\s+static\s+string\s+Chunk\d+\(\)\s*\{\s*return\s+"([^"]+)";', text):
        chunk = m.group(1)
        for entry in chunk.split("\\n"):
            if "|" in entry:
                name, path = entry.split("|", 1)
                if name and path:
                    icons[name] = path
    for m in re.finditer(r'if\s*\(name\s*==\s*"([^"]+)"\)\s*\{\s*return\s*"([^"]+)";\s*\}', text):
        alias, target = m.group(1), m.group(2)
        if target in icons:
            icons[alias] = icons[target]
    return icons


def collect_used_icons(views_dir: Path, catalog: dict[str, str]) -> list[str]:
    used: set[str] = set()
    builtin_icons = {
        "check", "close", "x", "plus", "minus", "search", "chevron-down", "chevron-up",
        "chevron-left", "chevron-right", "arrow-left", "arrow-right", "info", "alert-circle",
        "alert-triangle", "circle-check", "sparkles", "palette", "star", "calendar", "clock",
        "folder", "upload", "inbox", "copy", "sun", "moon", "settings", "bell", "layers",
    }
    used.update(k for k in builtin_icons if k in catalog)

    def scan_quoted(txt: str) -> None:
        for m in re.finditer(r'["\']([^"\']+)["\']', txt):
            raw = m.group(1)
            if raw in catalog:
                used.add(raw)
            elif ":" in raw or "|" in raw:
                for tok in re.findall(r'[a-z0-9]+(?:-[a-z0-9]+)*', raw):
                    if tok in catalog:
                        used.add(tok)

    for zan_path in (ROOT / "src" / "Zan" / "Gui").rglob("*.zan"):
        if zan_path.name == "IconCatalog.zan":
            continue
        scan_quoted(zan_path.read_text(encoding="utf-8", errors="ignore"))
    for app_path in list(views_dir.rglob("*.html")) + list(views_dir.rglob("*.zan")):
        scan_quoted(app_path.read_text(encoding="utf-8", errors="ignore"))
    return sorted(used)


def generate_pruned_icons(used_names: list[str], catalog: dict[str, str]) -> str:
    cases = "\n".join(
        f'        if (name == "{zan_escape(k)}") {{ return "{zan_escape(catalog[k])}"; }}'
        for k in used_names
    )
    return f"""// 自动生成的按需 SVG 图标表（编译期裁剪：仅保留当前应用与框架实际引用的 {len(used_names)} 枚图标，其余死代码剥离）。
namespace Zan.Gui.Generated;

public static class PrunedIcons {{
    public static string TryGetPath(string name) {{
{cases}
        return "";
    }}
}}
"""


def generate_entry(entry_view: str, ns: str, full_icons: bool) -> str:
    reg_line = "IconCatalog.RegisterAll();" if full_icons else "VectorPath.SetIconResolver(PrunedIcons.TryGetPath);"
    return f"""// 自动合成程序入口（零手写 Main / 零 new Xxx().Show()）。
using Zan.Gui;
using Zan.Gui.Render;
using {ns};

namespace Zan.Gui.Generated;

public static class Entry {{
    public static void Main() {{
        {reg_line}
        WindowRuntime.Run(new {entry_view}());
    }}
}}
"""


def main() -> int:
    pos_args: list[str] = []
    extra_css: list[Path] = []
    emit_entry = True
    full_icons = False
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "--no-entry":
            emit_entry = False
        elif arg == "--full-icons":
            full_icons = True
        elif arg == "--css" and i + 1 < len(sys.argv):
            i += 1
            extra_css.append(Path(sys.argv[i]).resolve())
        elif not arg.startswith("-"):
            pos_args.append(arg)
        i += 1

    views_dir = Path(pos_args[0]).resolve() if len(pos_args) > 0 else (ROOT / "examples" / "demo")
    gen_dir = Path(pos_args[1]).resolve() if len(pos_args) > 1 else (ROOT / "build" / "generated" / "demo")
    ns = pos_args[2] if len(pos_args) > 2 else "Zan.Gui.Demo"

    gen_dir.mkdir(parents=True, exist_ok=True)
    bundle = CssBundle()
    seen: set[Path] = set()
    # 1. 框架内置主题库（唯一真源）
    bundle.load_file(ROOT / "src" / "Zan" / "Gui" / "Themes" / "theme.css", seen)
    # 2. 应用目录多 CSS 层叠（theme.css 优先，其次其余 *.css 按文件名顺序）
    app_theme = views_dir / "theme.css"
    if app_theme.exists():
        bundle.load_file(app_theme, seen)
    for css_file in sorted(views_dir.glob("*.css")):
        if css_file.name != "theme.css":
            bundle.load_file(css_file, seen)
    # 3. 命令行显式追加的 --css 文件
    for css_file in extra_css:
        bundle.load_file(css_file, seen)

    html_files = sorted(views_dir.glob("*.html"))
    if not html_files:
        print(f"No .html views found in {views_dir}", file=sys.stderr)
        return 1

    for html_path in html_files:
        out_path = gen_dir / f"{html_path.stem}.g.zan"
        out_path.write_text(generate_view(html_path, bundle, ns), encoding="utf-8")
        print(f"Generated {out_path.relative_to(ROOT)}")

    if emit_entry:
        if not full_icons:
            catalog = load_icon_catalog()
            used_icons = collect_used_icons(views_dir, catalog)
            icons_path = gen_dir / "PrunedIcons.g.zan"
            icons_path.write_text(generate_pruned_icons(used_icons, catalog), encoding="utf-8")
            print(f"Generated {icons_path.relative_to(ROOT)} ({len(used_icons)}/{len(catalog)} icons)")
        entry_view = "MainWindow" if (views_dir / "MainWindow.html").exists() else html_files[0].stem
        entry_path = gen_dir / "Entry.g.zan"
        entry_path.write_text(generate_entry(entry_view, ns, full_icons), encoding="utf-8")
        print(f"Generated {entry_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
