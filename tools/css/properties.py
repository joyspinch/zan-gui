"""CSS 主题块与节点样式属性解析器。"""

import re

from .values import (
    COLOR_TOKEN_RE,
    parse_border_shorthand,
    parse_box_4,
    parse_css_color,
    parse_css_gradient_or_color,
    parse_pct,
    parse_px,
    resolve_vars,
)

SIMPLE_COLOR_MAP = {
    "--bg-end": "BgEnd",
    "--surface-end": "SurfaceEnd",
    "--surface-border": "SurfaceBorder",
    "--input-bg": "InputBg",
    "--text": "Text",
    "--muted": "Muted",
    "--accent": "Accent",
    "--accent-secondary": "AccentEnd",
    "--accent-hover": "AccentHover",
    "--accent-active": "AccentActive",
    "--accent-text": "AccentText",
    "--btn-bg": "BtnBg",
    "--btn-hover": "BtnHover",
    "--btn-active": "BtnActive",
    "--btn-rim-hover": "BtnRimHover",
    "--btn-rim-active": "BtnRimActive",
    "--btn-glint": "BtnGlint",
    "--btn-disabled": "BtnDisabled",
    "--row-selected": "RowSelected",
    "--row-hover": "RowHover",
    "--track-bg": "TrackBg",
    "--switch-bg": "SwitchBg",
    "--switch-hover": "SwitchHover",
    "--badge-bg": "BadgeBg",
    "--badge-text": "BadgeText",
    "--success": "Success",
    "--success-hover": "SuccessHover",
    "--success-active": "SuccessActive",
    "--warning": "Warning",
    "--warning-hover": "WarningHover",
    "--warning-active": "WarningActive",
    "--danger": "Danger",
    "--danger-hover": "DangerHover",
    "--danger-active": "DangerActive",
    "--danger-text": "DangerText",
    "--win-close": "WinClose",
    "--win-min": "WinMin",
    "--win-max": "WinMax",
    "--overlay-backdrop": "OverlayBackdrop",
    "--overlay-backdrop-strong": "OverlayBackdropStrong",
    "--overlay-shadow": "OverlayShadow",
    "--card-shadow": "CardShadow",
    "--specular-rim": "SpecularRim",
    "--glaze-light": "GlazeLight",
    "--glaze-shade": "GlazeShade",
    "--bokeh-a": "BokehA",
    "--bokeh-b": "BokehB",
    "--bokeh-c": "BokehC",
    "--card-accent-left": "CardAccentLeft",
}


def parse_theme_block(body: str, css_vars: dict[str, str]) -> dict[str, object]:
    props: dict[str, object] = {}
    # 主题色带可复用本块的颜色，变量不能泄漏到下一套皮肤。
    local_vars = css_vars.copy()
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body):
        local_vars[name.lower()] = value.strip()
    for m in re.finditer(r"([a-zA-Z0-9_-]+)\s*:\s*([^;]+);", body):
        key = m.group(1).strip().lower()
        val = resolve_vars(m.group(2).strip(), local_vars)
        if key == "--theme-name":
            props["Name"] = val.strip('"').strip("'")
        elif key == "--theme-listed" and val.lower() in ("true", "false"):
            props["_listed"] = val.lower() == "true"
        elif key == "--preview-colors":
            colors = [parse_css_color(c) for c in re.findall(COLOR_TOKEN_RE, val)]
            if colors and all(c is not None for c in colors):
                props["PreviewColors"] = colors
        elif key == "--bg":
            g = parse_css_gradient_or_color(val)
            if g:
                props["Bg"], props["BgEnd"] = g[0], g[1]
        elif key == "--surface":
            g = parse_css_gradient_or_color(val)
            if g:
                props["Surface"], props["SurfaceEnd"], props["SurfaceHorizontal"] = g[0], g[1], g[2]
        elif key in SIMPLE_COLOR_MAP:
            c = parse_css_color(val)
            if c is not None:
                props[SIMPLE_COLOR_MAP[key]] = c
        elif key in ("box-shadow", "--box-shadow"):
            if val.lower() == "none":
                props["ShadowOffsetY"], props["ShadowBlur"], props["ShadowColor"] = 0, 0, 0
            else:
                nums = [int(n) for n in re.findall(r"(-?\d+)px", val)]
                col_m = re.search(COLOR_TOKEN_RE, val)
                if len(nums) >= 3:
                    props["ShadowOffsetY"], props["ShadowBlur"] = nums[1], nums[2]
                elif len(nums) == 2:
                    props["ShadowOffsetY"], props["ShadowBlur"] = nums[0], nums[1]
                if col_m:
                    c = parse_css_color(col_m.group(0))
                    if c is not None:
                        props["ShadowColor"] = c
        elif key == "--flow-border":
            if val.lower() == "none":
                props["FlowBorderA"], props["FlowBorderB"], props["FlowBorderMs"] = 0, 0, 0
            else:
                cols = [c for c in (parse_css_color(t) for t in re.findall(COLOR_TOKEN_RE, val)) if c is not None]
                ms_m = re.search(r"(\d+)\s*ms", val)
                if len(cols) >= 2:
                    props["FlowBorderA"], props["FlowBorderB"] = cols[0], cols[1]
                    props["FlowBorderMs"] = int(ms_m.group(1)) if ms_m else 3600
        elif key in ("--radius", "border-radius"):
            px = parse_px(val)
            if px is not None:
                props["Radius"] = px
        elif key == "--spring" and val in ("0", "1"):
            props["Spring"] = int(val)
        elif key in ("--panel-enter", "--panel-exit", "--press-duration"):
            tm = re.fullmatch(r"(\d+)\s*ms", val)
            if tm:
                field = {"--panel-enter": "PanelEnterMs", "--panel-exit": "PanelExitMs", "--press-duration": "PressDurationMs"}[key]
                props[field] = int(tm.group(1))
        elif key == "--panel-offset":
            props["PanelOffset"] = parse_px(val) or 0
        elif key in ("--transition", "transition"):
            tm = re.search(r"(\d+)\s*ms", val)
            if tm:
                props["TransitionMs"] = int(tm.group(1))
        elif key in ("backdrop-filter", "--backdrop-blur"):
            props["BackdropBlur"] = 0 if val.lower() == "none" else (parse_px(val) or 0)
        elif key == "--interactive-spotlight":
            if val.lower() == "none":
                props["SpotlightRadius"], props["SpotlightColor"] = 0, 0
            else:
                px = parse_px(val)
                cm = re.search(COLOR_TOKEN_RE, val)
                if px is not None:
                    props["SpotlightRadius"] = px
                if cm:
                    c = parse_css_color(cm.group(0))
                    if c is not None:
                        props["SpotlightColor"] = c
        elif key == "--motion-profile":
            if re.fullmatch(r"\d+", val):
                props["MotionProfile"] = int(val)
        elif key in ("--interactive-feedback", "--card-material", "--field-material"):
            mat_map = {
                "standard": 0, "flat": 0, "none": 0, "default": 0,
                "liquid": 1, "glass": 1, "frosted": 1,
                "lacquer": 2,
                "ceramic": 3, "crisp": 3, "porcelain": 3,
                "paper": 4, "ink": 4, "matte": 4,
            }
            code = mat_map.get(val.lower(), int(val) if val.isdigit() else None)
            if code is not None:
                field = {
                    "--interactive-feedback": "InteractiveFeedback",
                    "--card-material": "CardMaterial",
                    "--field-material": "FieldMaterial",
                }[key]
                props[field] = code
        elif key in ("--anim-btn", "--anim-tab", "--anim-switch"):
            ms_field, curve_field = {
                "--anim-btn": ("AnimBtnMs", "AnimBtnCurve"),
                "--anim-tab": ("AnimTabMs", "AnimTabCurve"),
                "--anim-switch": ("AnimSwitchMs", "AnimSwitchCurve"),
            }[key]
            tm = re.search(r"(\d+)\s*ms", val)
            if tm:
                props[ms_field] = int(tm.group(1))
            vl = val.lower()
            if "spring-snappy" in vl:
                props[curve_field] = 2
            elif "spring" in vl:
                props[curve_field] = 1
            elif "linear" in vl:
                props[curve_field] = 3
            elif "ease-in-out" in vl:
                props[curve_field] = 4
            elif "ease" in vl:
                props[curve_field] = 0
    return props


def parse_node_style_block(body: str, css_vars: dict[str, str], pseudo: str = "") -> dict[str, object]:
    st: dict[str, object] = {}
    for m in re.finditer(r"([a-zA-Z0-9_-]+)\s*:\s*([^;]+);?", body):
        key = m.group(1).strip().lower()
        val = resolve_vars(m.group(2).strip(), css_vars)
        if pseudo in ("hover", "active", "focus", "disabled", "checked"):
            prefix = pseudo.capitalize()
            if key in ("background", "background-color"):
                g = parse_css_gradient_or_color(val)
                if g:
                    st[f"{prefix}Bg"] = g[0]
            elif key == "color" and pseudo in ("hover", "disabled", "checked"):
                c = parse_css_color(val)
                if c is not None:
                    st[f"{prefix}Color"] = c
            elif key in ("border-color", "border", "outline-color", "outline") and pseudo in ("hover", "focus", "disabled", "checked"):
                _, c = parse_border_shorthand(val)
                if c is not None:
                    st[f"{prefix}BorderColor"] = c
            continue

        if key in ("background", "background-color"):
            g = parse_css_gradient_or_color(val)
            if g:
                st["Bg"] = g[0]
                if g[1] != g[0]:
                    st["BgEnd"], st["BgHorizontal"] = g[1], g[2]
        elif key == "color":
            c = parse_css_color(val)
            if c is not None:
                st["Color"] = c
        elif key == "border":
            bw, col = parse_border_shorthand(val)
            if bw is not None: st["BorderWidth"] = bw
            if col is not None: st["BorderColor"] = col
        elif key == "border-left":
            bw, col = parse_border_shorthand(val)
            if bw is not None: st["BorderLeftWidth"] = bw
            if col is not None: st["BorderLeftColor"] = col
        elif key == "border-right":
            _, col = parse_border_shorthand(val)
            if col is not None: st["BorderRightColor"] = col
        elif key == "border-top":
            _, col = parse_border_shorthand(val)
            if col is not None: st["BorderTopColor"] = col
        elif key == "border-bottom":
            _, col = parse_border_shorthand(val)
            if col is not None: st["BorderBottomColor"] = col
        elif key == "border-width":
            px = parse_px(val)
            if px is not None: st["BorderWidth"] = px
        elif key in ("border-color", "outline-color"):
            c = parse_css_color(val)
            if c is not None: st["BorderColor"] = c
        elif key == "border-radius":
            px = parse_px(val)
            if px is not None: st["Radius"] = min(px, 64)
        elif key == "font-size":
            px = parse_px(val)
            if px is not None: st["FontSize"] = px
        elif key == "font-weight":
            st["Bold"] = 1 if (val.lower() == "bold" or (val.isdigit() and int(val) >= 600)) else 0
        elif key == "text-align":
            al = val.lower()
            st["TextAlign"] = 1 if al == "center" else (2 if al == "right" else 0)
        elif key == "line-height":
            if re.fullmatch(r"[0-9.]+", val.strip()):
                st["LineHeight"] = int(round(float(val.strip()) * 14.0))
            else:
                px = parse_px(val)
                if px is not None: st["LineHeight"] = px
        elif key == "text-decoration":
            dl = val.lower()
            st["TextDecoration"] = 1 if "underline" in dl else (2 if "line-through" in dl else 0)
        elif key == "white-space":
            st["NoWrap"] = "nowrap" in val.lower()
        elif key == "text-overflow":
            st["TextOverflowEllipsis"] = "ellipsis" in val.lower()
        elif key == "opacity":
            try:
                st["Opacity"] = int(round(max(0.0, min(1.0, float(val))) * 255.0))
            except ValueError:
                pass
        elif key == "display":
            st["Hidden"] = (val.lower() == "none")
        elif key == "visibility":
            st["Invisible"] = (val.lower() == "hidden")
        elif key == "overflow":
            st["OverflowHidden"] = (val.lower() == "hidden")
        elif key == "flex-direction":
            fl = val.lower()
            st["FlexDirection"] = 1 if fl.startswith("row") else (2 if fl.startswith("column") else 0)
        elif key == "width":
            pct = parse_pct(val)
            if pct is not None:
                st["WidthPct"] = pct
            else:
                px = parse_px(val)
                if px is not None: st["WidthPx"] = px
        elif key == "min-width":
            px = parse_px(val)
            if px is not None: st["MinWidthPx"] = px
        elif key == "max-width":
            px = parse_px(val)
            if px is not None: st["MaxWidthPx"] = px
        elif key == "height":
            pct = parse_pct(val)
            if pct is not None:
                st["HeightPct"] = pct
            else:
                px = parse_px(val)
                if px is not None: st["_NodeFixedHeight"] = px
        elif key == "min-height":
            px = parse_px(val)
            if px is not None: st["MinHeightPx"] = px
        elif key == "max-height":
            px = parse_px(val)
            if px is not None: st["MaxHeightPx"] = px
        elif key == "padding":
            box = parse_box_4(val)
            if box:
                st["PadTop"], st["PadRight"], st["PadBottom"], st["PadLeft"] = box
                st["_NodePadding"] = max(box)
        elif key == "padding-top":
            px = parse_px(val)
            if px is not None: st["PadTop"] = px
        elif key == "padding-right":
            px = parse_px(val)
            if px is not None: st["PadRight"] = px
        elif key == "padding-bottom":
            px = parse_px(val)
            if px is not None: st["PadBottom"] = px
        elif key == "padding-left":
            px = parse_px(val)
            if px is not None: st["PadLeft"] = px
        elif key in ("gap", "row-gap", "column-gap"):
            px = parse_px(val)
            if px is not None: st["_NodeGap"] = px
        elif key in ("flex", "flex-grow"):
            px = parse_px(val)
            if px is not None: st["_NodeFlex"] = px
        elif key == "grid-template-columns":
            rm = re.search(r"repeat\(\s*(\d+)", val)
            if rm:
                st["_NodeColumns"] = rm.group(1)
            else:
                cols = len(val.split())
                if cols > 0: st["_NodeColumns"] = str(cols)
        elif key == "justify-content":
            jl = val.lower()
            st["JustifyContent"] = 1 if "center" in jl else (2 if "end" in jl else (3 if "between" in jl else (4 if "around" in jl else 0)))
        elif key == "align-items":
            al = val.lower()
            st["AlignItems"] = 1 if "start" in al else (2 if "center" in al else (3 if "end" in al else 0))
        elif key == "position":
            pl = val.lower()
            st["PosMode"] = 1 if pl == "relative" else (2 if pl in ("absolute", "fixed") else 0)
        elif key == "top":
            px = parse_px(val)
            if px is not None: st["PosTop"] = px
        elif key == "right":
            px = parse_px(val)
            if px is not None:
                st["PosRight"] = px
                st["HasPosRight"] = True
        elif key == "bottom":
            px = parse_px(val)
            if px is not None:
                st["PosBottom"] = px
                st["HasPosBottom"] = True
        elif key == "left":
            px = parse_px(val)
            if px is not None: st["PosLeft"] = px
        elif key == "z-index":
            px = parse_px(val)
            if px is not None: st["ZIndex"] = px
        elif key == "transform":
            tm = re.search(r"translate\(\s*([^,)]+)(?:,\s*([^)]+))?\)", val)
            if tm:
                ox = parse_px(tm.group(1))
                oy = parse_px(tm.group(2)) if tm.group(2) else 0
                if ox is not None: st["OffsetX"] = ox
                if oy is not None: st["OffsetY"] = oy
            tx = re.search(r"translateX\(\s*([^)]+)\)", val)
            if tx:
                ox = parse_px(tx.group(1))
                if ox is not None: st["OffsetX"] = ox
            ty = re.search(r"translateY\(\s*([^)]+)\)", val)
            if ty:
                oy = parse_px(ty.group(1))
                if oy is not None: st["OffsetY"] = oy
        elif key == "margin":
            box = parse_box_4(val)
            if box:
                st["MarginTop"], st["MarginRight"], st["MarginBottom"], st["MarginLeft"] = box
        elif key == "margin-top":
            px = parse_px(val)
            if px is not None: st["MarginTop"] = px
        elif key == "margin-right":
            px = parse_px(val)
            if px is not None: st["MarginRight"] = px
        elif key == "margin-bottom":
            px = parse_px(val)
            if px is not None: st["MarginBottom"] = px
        elif key == "margin-left":
            px = parse_px(val)
            if px is not None: st["MarginLeft"] = px
        elif key in ("backdrop-filter", "--backdrop-blur"):
            st["BackdropBlur"] = 0 if val.lower() == "none" else (parse_px(val) or 0)
        elif key in ("box-shadow", "--box-shadow"):
            if val.lower() == "none":
                st["ShadowBlur"], st["ShadowOffsetY"], st["ShadowColor"] = 0, 0, 0
            else:
                nums = [int(n) for n in re.findall(r"(-?\d+)px", val)]
                col_m = re.search(COLOR_TOKEN_RE, val)
                if len(nums) >= 3:
                    st["ShadowOffsetY"], st["ShadowBlur"] = nums[1], nums[2]
                if col_m:
                    c = parse_css_color(col_m.group(0))
                    if c is not None: st["ShadowColor"] = c
        elif key == "--flow-border":
            cols = [c for c in (parse_css_color(t) for t in re.findall(COLOR_TOKEN_RE, val)) if c is not None]
            if len(cols) >= 2:
                st["FlowBorderA"], st["FlowBorderB"] = cols[0], cols[1]
        elif key == "transition":
            tm = re.search(r"(\d+)\s*ms", val)
            if tm: st["TransitionMs"] = int(tm.group(1))
    return st
