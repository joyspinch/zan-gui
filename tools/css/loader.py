"""多 CSS 文件层叠加载器（@import / theme.css / 应用样式表 / 视图样式）。"""

from dataclasses import dataclass, field
from pathlib import Path
import re

from .properties import parse_node_style_block, parse_theme_block
from .selectors import CssRule, matches_chain, parse_selector_chain


@dataclass
class CssBundle:
    root_tokens: dict[str, object] = field(default_factory=dict)
    named_themes: dict[str, dict[str, object]] = field(default_factory=dict)
    css_vars: dict[str, str] = field(default_factory=dict)
    rules: list[CssRule] = field(default_factory=list)
    loaded_files: list[str] = field(default_factory=list)

    def load_file(self, css_path: Path, seen: set[Path] | None = None) -> None:
        if seen is None:
            seen = set()
        resolved = css_path.resolve()
        if not resolved.exists() or resolved in seen:
            return
        seen.add(resolved)
        self.loaded_files.append(str(resolved))
        self.load_text(resolved.read_text(encoding="utf-8"), resolved.parent, seen)

    def load_text(self, raw: str, base_dir: Path, seen: set[Path] | None = None) -> None:
        if seen is None:
            seen = set()
        clean = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        for imp in re.finditer(r'@import\s+(?:url\(\s*)?["\']([^"\']+)["\']\s*\)?\s*;', clean):
            self.load_file((base_dir / imp.group(1)).resolve(), seen)
        clean = re.sub(r"@import\s+[^;]+;", "", clean)

        for m in re.finditer(r"([^{]+)\{([^}]*)\}", clean, flags=re.S):
            sel_group = m.group(1).strip()
            body = m.group(2)
            if not sel_group:
                continue
            if sel_group == ":root":
                for vm in re.finditer(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", body):
                    self.css_vars[vm.group(1).strip().lower()] = vm.group(2).strip()
                parsed = parse_theme_block(body, self.css_vars)
                parsed.pop("_listed", None)  # 默认皮肤始终列出
                if parsed:
                    self.root_tokens.update(parsed)
                continue
            if "[data-theme" in sel_group:
                parsed = parse_theme_block(body, self.css_vars)
                dm = re.search(r'\[data-theme\s*=\s*["\']([^"\']+)["\']\]', sel_group)
                if dm and parsed:
                    theme_key = dm.group(1).strip()
                    # 后续样式表只覆盖显式声明，单独切换可见性时保留原有配色。
                    if theme_key not in self.named_themes:
                        self.named_themes[theme_key] = {**self.root_tokens, "Name": theme_key}
                    self.named_themes[theme_key].update(parsed)
                continue
            for sub_sel in sel_group.split(","):
                sub_sel = sub_sel.strip()
                if not sub_sel or sub_sel.startswith("@"):
                    continue
                parsed_sel = parse_selector_chain(sub_sel, len(self.rules))
                if not parsed_sel:
                    continue
                parts, pseudo, spec = parsed_sel
                decls = parse_node_style_block(body, self.css_vars, pseudo)
                if decls:
                    self.rules.append(CssRule(parts=parts, pseudo=pseudo, specificity=spec, decls=decls))

    def match_node(self, nodes: list, node_idx: int) -> dict[str, object]:
        matched: list[tuple[tuple[int, int, int, int], dict[str, object]]] = []
        for rule in self.rules:
            if matches_chain(nodes, node_idx, rule.parts):
                matched.append((rule.specificity, rule.decls))
        matched.sort(key=lambda x: x[0])
        merged: dict[str, object] = {}
        for _, decls in matched:
            merged.update(decls)
        return merged
