"""CSS 颜色、变量、长度单位、calc()、盒模型四向与边框简写求值器。"""

import colorsys
import re

NAMED_COLORS = {
    "transparent": 0x00000000,
    "none": 0x00000000,
    "white": 0xFFFFFFFF,
    "black": 0xFF000000,
    "red": 0xFFEF4444,
    "green": 0xFF10B981,
    "blue": 0xFF3B82F6,
    "yellow": 0xFFF59E0B,
    "orange": 0xFFF97316,
    "purple": 0xFF8B5CF6,
    "pink": 0xFFEC4899,
    "cyan": 0xFF06B6D4,
    "teal": 0xFF14B8A6,
    "indigo": 0xFF6366F1,
    "amber": 0xFFF59E0B,
    "lime": 0xFF84CC16,
    "emerald": 0xFF10B981,
    "sky": 0xFF0EA5E9,
    "slate": 0xFF64748B,
    "gray": 0xFF6B7280,
    "grey": 0xFF6B7280,
    "silver": 0xFFC0C0C0,
    "gold": 0xFFD4AF37,
    "navy": 0xFF1E3A8A,
}

COLOR_TOKEN_RE = r"rgba?\([^)]+\)|hsla?\([^)]+\)|#[0-9a-fA-F]{3,8}"


def resolve_vars(val: str, css_vars: dict[str, str], depth: int = 0) -> str:
    if "var(" not in val or depth > 6:
        return val

    def _repl(m: re.Match) -> str:
        inner = m.group(1).strip()
        parts = inner.split(",", 1)
        var_name = parts[0].strip().lower()
        fallback = parts[1].strip() if len(parts) > 1 else ""
        if var_name in css_vars:
            return resolve_vars(css_vars[var_name], css_vars, depth + 1)
        return resolve_vars(fallback, css_vars, depth + 1)

    return re.sub(r"var\(([^()]+)\)", _repl, val)


def parse_css_color(val: str) -> int | None:
    s = val.strip()
    low = s.lower()
    if low in NAMED_COLORS:
        return NAMED_COLORS[low]
    m3 = re.fullmatch(r"#([0-9a-fA-F]{3})", s)
    if m3:
        h = m3.group(1).upper()
        return int("FF" + h[0] * 2 + h[1] * 2 + h[2] * 2, 16)
    m4 = re.fullmatch(r"#([0-9a-fA-F]{4})", s)
    if m4:
        h = m4.group(1).upper()
        return int(h[3] * 2 + h[0] * 2 + h[1] * 2 + h[2] * 2, 16)
    m6 = re.fullmatch(r"#([0-9a-fA-F]{6})", s)
    if m6:
        return int("FF" + m6.group(1).upper(), 16)
    m8 = re.fullmatch(r"#([0-9a-fA-F]{8})", s)
    if m8:
        hx = m8.group(1).upper()
        return int(hx[6:8] + hx[0:2] + hx[2:4] + hx[4:6], 16)
    mrgba = re.fullmatch(
        r"rgba?\(\s*(\d+)\s*[,\s]\s*(\d+)\s*[,\s]\s*(\d+)(?:\s*[,/]\s*([0-9.]+%?))?\s*\)", s
    )
    if mrgba:
        r = max(0, min(255, int(mrgba.group(1))))
        g = max(0, min(255, int(mrgba.group(2))))
        b = max(0, min(255, int(mrgba.group(3))))
        a_raw = mrgba.group(4)
        a_f = 1.0 if a_raw is None else (float(a_raw[:-1]) / 100.0 if a_raw.endswith("%") else float(a_raw))
        a = max(0, min(255, int(round(a_f * 255.0))))
        return (a << 24) | (r << 16) | (g << 8) | b
    mhsla = re.fullmatch(
        r"hsla?\(\s*([0-9.]+)(?:deg)?\s*[,\s]\s*([0-9.]+)%\s*[,\s]\s*([0-9.]+)%(?:\s*[,/]\s*([0-9.]+%?))?\s*\)", s
    )
    if mhsla:
        hh = (float(mhsla.group(1)) % 360.0) / 360.0
        ss = max(0.0, min(1.0, float(mhsla.group(2)) / 100.0))
        ll = max(0.0, min(1.0, float(mhsla.group(3)) / 100.0))
        rf, gf, bf = colorsys.hls_to_rgb(hh, ll, ss)
        a_raw = mhsla.group(4)
        a_f = 1.0 if a_raw is None else (float(a_raw[:-1]) / 100.0 if a_raw.endswith("%") else float(a_raw))
        a = max(0, min(255, int(round(a_f * 255.0))))
        return (a << 24) | (int(round(rf * 255)) << 16) | (int(round(gf * 255)) << 8) | int(round(bf * 255))
    return None


def parse_css_gradient_or_color(val: str) -> tuple[int, int, bool] | None:
    s = val.strip()
    if s.lower().startswith("linear-gradient(") and s.endswith(")"):
        inner = s[len("linear-gradient("):-1]
        vl = inner.lower()
        horiz = "90deg" in vl or "to right" in vl or "270deg" in vl or "to left" in vl
        colors: list[int] = []
        for token in re.findall(COLOR_TOKEN_RE, inner):
            c = parse_css_color(token)
            if c is not None:
                colors.append(c)
        if len(colors) >= 2:
            return (colors[0], colors[-1], horiz)
        if len(colors) == 1:
            return (colors[0], colors[0], horiz)
        return None
    c = parse_css_color(s)
    return (c, c, False) if c is not None else None


def parse_px(val: str) -> int | None:
    s = val.strip().lower()
    if s.startswith("calc(") and s.endswith(")"):
        expr = s[5:-1].strip()
        m = re.fullmatch(r"(-?[0-9.]+)(px|rem|em)?\s*([+\-*/])\s*(-?[0-9.]+)(px|rem|em)?", expr)
        if m:
            a = float(m.group(1)) * (16.0 if m.group(2) == "rem" else (14.0 if m.group(2) == "em" else 1.0))
            b = float(m.group(4)) * (16.0 if m.group(5) == "rem" else (14.0 if m.group(5) == "em" else 1.0))
            op = m.group(3)
            res = a + b if op == "+" else (a - b if op == "-" else (a * b if op == "*" else (a / b if b != 0 else a)))
            return int(round(res))
    m_rem = re.search(r"(-?[0-9.]+)\s*(rem|em)\b", s)
    if m_rem:
        unit_px = 16.0 if m_rem.group(2) == "rem" else 14.0
        return int(round(float(m_rem.group(1)) * unit_px))
    m_px = re.search(r"(-?[0-9.]+)\s*(?:px)?\b", s)
    return int(round(float(m_px.group(1)))) if m_px else None


def parse_pct(val: str) -> int | None:
    m = re.fullmatch(r"([0-9.]+)%", val.strip())
    return max(0, min(100, int(round(float(m.group(1)))))) if m else None


def parse_box_4(val: str) -> tuple[int, int, int, int] | None:
    nums: list[int] = []
    for tok in val.strip().split():
        p = parse_px(tok)
        if p is not None:
            nums.append(p)
    if not nums:
        return None
    if len(nums) == 1:
        return (nums[0], nums[0], nums[0], nums[0])
    if len(nums) == 2:
        return (nums[0], nums[1], nums[0], nums[1])
    if len(nums) == 3:
        return (nums[0], nums[1], nums[2], nums[1])
    return (nums[0], nums[1], nums[2], nums[3])


def parse_border_shorthand(val: str) -> tuple[int | None, int | None]:
    if val.strip().lower() in ("none", "0"):
        return (0, 0)
    bw = None
    wm = re.search(r"(\d+)\s*px", val)
    if wm:
        bw = int(wm.group(1))
    col_m = re.search(COLOR_TOKEN_RE, val)
    col = parse_css_color(col_m.group(0)) if col_m else None
    if col is None:
        for tok in val.split():
            c = parse_css_color(tok)
            if c is not None:
                col = c
                break
    return (bw, col)
