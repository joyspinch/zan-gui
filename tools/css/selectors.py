"""CSS 选择器解析、权重计算与节点树匹配引擎。"""

from dataclasses import dataclass, field
import re

INTERACTIVE_PSEUDOS = {"hover", "active", "focus", "disabled", "checked"}


@dataclass
class AttrCond:
    name: str
    op: str = ""
    value: str = ""


@dataclass
class SimpleSelector:
    tag: str = ""
    id_name: str = ""
    classes: list[str] = field(default_factory=list)
    attrs: list[AttrCond] = field(default_factory=list)
    struct_pseudos: list[str] = field(default_factory=list)
    not_selectors: list["SimpleSelector"] = field(default_factory=list)
    state_pseudo: str = ""


@dataclass
class CssRule:
    parts: list[tuple[str, SimpleSelector]]
    pseudo: str
    specificity: tuple[int, int, int, int]
    decls: dict[str, object]


def parse_simple_selector(tok: str) -> SimpleSelector | None:
    s = tok.strip()
    if not s:
        return None
    ss = SimpleSelector()

    def _pop_not(m: re.Match) -> str:
        inner = parse_simple_selector(m.group(1).strip())
        if inner is not None:
            ss.not_selectors.append(inner)
        return ""

    s = re.sub(r":not\(([^()]+)\)", _pop_not, s)

    def _pop_attr(m: re.Match) -> str:
        inner = m.group(1).strip()
        am = re.fullmatch(r'([a-zA-Z0-9_:@-]+)(?:\s*([~^$*]?=)\s*["\']?([^"\']*)["\']?)?', inner)
        if am:
            ss.attrs.append(AttrCond(am.group(1).lower(), am.group(2) or "", am.group(3) or ""))
        return ""

    s = re.sub(r"\[([^\]]+)\]", _pop_attr, s)

    def _pop_pseudo(m: re.Match) -> str:
        p = m.group(1).strip().lower()
        if p in INTERACTIVE_PSEUDOS:
            ss.state_pseudo = p
        else:
            ss.struct_pseudos.append(p)
        return ""

    s = re.sub(r":([a-zA-Z-]+(?:\([^)]+\))?)", _pop_pseudo, s)

    m = re.match(r"^([a-zA-Z*][a-zA-Z0-9_-]*)?", s)
    pos = 0
    if m and m.group(1):
        ss.tag = m.group(1).lower() if m.group(1) != "*" else ""
        pos = m.end()
    for part in re.findall(r"[#.][a-zA-Z0-9_-]+", s[pos:]):
        if part.startswith("#"):
            ss.id_name = part[1:]
        elif part.startswith("."):
            ss.classes.append(part[1:])

    if not (ss.tag or ss.id_name or ss.classes or ss.attrs or ss.struct_pseudos or ss.not_selectors or ss.state_pseudo):
        return None
    return ss


def parse_selector_chain(sel: str, order: int) -> tuple[list[tuple[str, SimpleSelector]], str, tuple[int, int, int, int]] | None:
    s = re.sub(r"\s*([>+~])\s*", r" \1 ", sel.strip())
    tokens = s.split()
    if not tokens:
        return None
    parts: list[tuple[str, SimpleSelector]] = []
    comb = ""
    id_cnt = cls_cnt = tag_cnt = 0
    for tok in tokens:
        if tok in (">", "+", "~"):
            comb = tok
            continue
        ss = parse_simple_selector(tok)
        if ss is None:
            return None
        parts.append((comb, ss))
        if ss.id_name:
            id_cnt += 1
        cls_cnt += len(ss.classes) + len(ss.attrs) + len(ss.struct_pseudos)
        if ss.tag:
            tag_cnt += 1
        comb = " "
    if not parts:
        return None
    pseudo = parts[-1][1].state_pseudo
    return parts, pseudo, (id_cnt, cls_cnt, tag_cnt, order)


def _siblings_of(nodes: list, node_idx: int) -> list[int]:
    if node_idx == 0:
        return [0]
    p = nodes[node_idx].parent_idx
    return [i for i in range(1, len(nodes)) if nodes[i].parent_idx == p]


def _match_nth(expr: str, pos_1based: int) -> bool:
    e = expr.replace(" ", "").lower()
    if e == "odd":
        return pos_1based % 2 == 1
    if e == "even":
        return pos_1based % 2 == 0
    if e.isdigit():
        return pos_1based == int(e)
    m = re.fullmatch(r"([+-]?\d*)n([+-]\d+)?", e)
    if m:
        a_s = m.group(1)
        a = 1 if a_s in ("", "+") else (-1 if a_s == "-" else int(a_s))
        b = int(m.group(2)) if m.group(2) else 0
        if a == 0:
            return pos_1based == b
        diff = pos_1based - b
        return diff % a == 0 and (diff // a) >= 0
    return False


def matches_simple(nodes: list, node_idx: int, ss: SimpleSelector) -> bool:
    node = nodes[node_idx]
    if ss.tag and node.tag.lower() != ss.tag:
        return False
    if ss.id_name and node.attrs.get("id", "").strip() != ss.id_name:
        return False
    if ss.classes:
        node_cls = {c.strip() for c in node.attrs.get("class", "").split() if c.strip()}
        for c in ss.classes:
            if c not in node_cls:
                return False
    for ac in ss.attrs:
        if ac.name not in node.attrs:
            return False
        v = node.attrs[ac.name]
        if ac.op == "=" and v != ac.value:
            return False
        if ac.op == "^=" and not v.startswith(ac.value):
            return False
        if ac.op == "$=" and not v.endswith(ac.value):
            return False
        if ac.op == "*=" and ac.value not in v:
            return False
        if ac.op == "~=" and ac.value not in v.split():
            return False
    if ss.struct_pseudos:
        sibs = _siblings_of(nodes, node_idx)
        pos = sibs.index(node_idx) + 1
        for sp in ss.struct_pseudos:
            if sp == "first-child" and pos != 1:
                return False
            elif sp == "last-child" and pos != len(sibs):
                return False
            elif sp == "only-child" and len(sibs) != 1:
                return False
            elif sp.startswith("nth-child(") and sp.endswith(")"):
                if not _match_nth(sp[10:-1], pos):
                    return False
    for ns in ss.not_selectors:
        if matches_simple(nodes, node_idx, ns):
            return False
    return True


def matches_chain(nodes: list, node_idx: int, parts: list[tuple[str, SimpleSelector]]) -> bool:
    if not matches_simple(nodes, node_idx, parts[-1][1]):
        return False
    cur_idx = node_idx
    for i in range(len(parts) - 2, -1, -1):
        comb = parts[i + 1][0]
        target = parts[i][1]
        if comb == ">":
            if cur_idx == 0:
                return False
            p = nodes[cur_idx].parent_idx
            if not matches_simple(nodes, p, target):
                return False
            cur_idx = p
        elif comb == "+":
            sibs = _siblings_of(nodes, cur_idx)
            idx_in = sibs.index(cur_idx)
            if idx_in == 0 or not matches_simple(nodes, sibs[idx_in - 1], target):
                return False
            cur_idx = sibs[idx_in - 1]
        elif comb == "~":
            sibs = _siblings_of(nodes, cur_idx)
            idx_in = sibs.index(cur_idx)
            found = False
            for j in range(idx_in - 1, -1, -1):
                if matches_simple(nodes, sibs[j], target):
                    cur_idx = sibs[j]
                    found = True
                    break
            if not found:
                return False
        else:
            if cur_idx == 0:
                return False
            found = False
            p = nodes[cur_idx].parent_idx
            while True:
                if matches_simple(nodes, p, target):
                    cur_idx = p
                    found = True
                    break
                if p == 0:
                    break
                p = nodes[p].parent_idx
            if not found:
                return False
    return True
