#!/usr/bin/env python3
"""Validate automatic Light/Dark Bevel Glass themes, contracts and embedded CSS."""

from __future__ import annotations

import re
from pathlib import Path

try:
    import yaml
    from yaml.constructor import ConstructorError
    from yaml.resolver import BaseResolver
    HAS_YAML = True
except ModuleNotFoundError:
    HAS_YAML = False


ROOT = Path(__file__).resolve().parents[1]
THEMES_DIR = ROOT / "themes"
MODE_NAMES = {"light", "dark"}
EXPECTED_VERSION = "2.5.1"
EXPECTED_RELEASE_DATE = "2026-12-12"

REQUIRED_TOP_LEVEL_KEYS = {
    "card-mod-theme",
    "uix-theme",
    "card-mod-card",
    "card-mod-badge",
    "card-mod-sidebar",
    "card-mod-root",
    "card-mod-drawer",
}

REQUIRED_MODE_KEYS = {
    "background-image",
    "lovelace-background",
    "app-theme-color",
    "app-header-background-color",
    "sidebar-background-color",
    "sidebar-backdrop-filter",
    "sidebar-border-color",
    "ha-card-background",
    "ha-card-glass-tint",
    "ha-card-backdrop-filter",
    "ha-card-glass-inset-shadow",
    "bevel-glass-card-mobile-shadow",
    "bevel-glass-badge-shadow",
    "bevel-glass-badge-mobile-shadow",
    "bevel-glass-drawer-surface",
    "bevel-glass-drawer-blur",
    "bevel-glass-subpage-scrim",
    "bevel-glass-hover-sheen",
    "ha-panel-toolbar-background",
    "ha-color-on-primary-loud",
    "ha-color-text-link",
    "ha-dialog-surface-backdrop-filter",
    "ha-dialog-surface-background",
    "ha-dialog-scrim-backdrop-filter",
    "mdc-theme-surface",
    "md-menu-container-color",
    "wa-color-surface-raised",
    "bubble-main-background-color",
    "bubble-select-list-background-color",
    "navbar-background-color",
    "navbar-backdrop-filter",
    "simple-swipe-card-pagination-dot-active-color",
}


if HAS_YAML:
    class UniqueKeyLoader(yaml.SafeLoader):
        """Safe YAML loader that rejects duplicate mapping keys."""

    def _construct_unique_mapping(
        loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False
    ) -> dict:
        loader.flatten_mapping(node)
        mapping = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                raise ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    UniqueKeyLoader.add_constructor(
        BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
    )


def _fallback_parse_theme_yaml(text: str) -> dict:
    """Minimal strict parser for HA theme YAML when PyYAML is not installed locally."""
    lines = text.splitlines()
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    i = 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if "\t" in raw[:indent]:
            raise ValueError(f"Tab indentation on line {i + 1}")
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        current = stack[-1][1]

        m = re.match(r"^([^:]+):(.*)$", stripped)
        if not m:
            raise ValueError(f"Invalid YAML mapping on line {i + 1}: {raw!r}")
        key = m.group(1).strip()
        rest = m.group(2).strip()

        if key in current:
            raise ValueError(f"Duplicate key {key!r} on line {i + 1}")

        if rest == "":
            child: dict = {}
            current[key] = child
            stack.append((indent, child))
            i += 1
        elif rest in ("|", "|-", ">", ">-"):
            block_lines: list[str] = []
            i += 1
            block_indent = None
            while i < len(lines):
                bline = lines[i]
                if bline.strip() == "":
                    block_lines.append("")
                    i += 1
                    continue
                bindent = len(bline) - len(bline.lstrip(" "))
                if bindent <= indent:
                    break
                if block_indent is None:
                    block_indent = bindent
                block_lines.append(bline[block_indent:])
                i += 1
            current[key] = "\n".join(block_lines).rstrip("\n")
        else:
            if (rest.startswith("'") and rest.endswith("'")) or (
                rest.startswith('"') and rest.endswith('"')
            ):
                val = rest[1:-1]
            else:
                val = re.sub(r"\s+#.*$", "", rest)
            current[key] = val
            i += 1
    return root


def _load_yaml(text: str) -> dict:
    if HAS_YAML:
        return yaml.load(text, Loader=UniqueKeyLoader)
    return _fallback_parse_theme_yaml(text)


def _validate_css(path: Path, key: str, css: str) -> list[str]:
    errors = []
    if css.count("/*") != css.count("*/"):
        errors.append(f"{path.name}: {key} has an unbalanced CSS comment")
    without_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    depth = 0
    for line_number, line in enumerate(without_comments.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("#") or re.search(r";\s+#", line):
            errors.append(f"{path.name}: {key} has a YAML-style comment in CSS line {line_number}")
        depth_before = depth
        depth += line.count("{") - line.count("}")
        if stripped.startswith("--") and depth_before < 1:
            errors.append(f"{path.name}: {key} has a custom property outside a rule in line {line_number}")
        if depth < 0:
            errors.append(f"{path.name}: {key} closes an unopened CSS rule in line {line_number}")
            depth = 0
    if depth:
        errors.append(f"{path.name}: {key} has {depth} unclosed CSS rule(s)")

    stack: list[tuple[str, int]] = []
    pairs = {")": "(", "]": "[", "}": "{"}
    quote = None
    escaped = False
    for offset, character in enumerate(without_comments):
        if quote is not None:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == quote:
                quote = None
            continue
        if character in {'"', "'"}:
            quote = character
        elif character in "([{":
            stack.append((character, offset))
        elif character in ")]}":
            if not stack or stack[-1][0] != pairs[character]:
                line_number = without_comments.count("\n", 0, offset) + 1
                errors.append(
                    f"{path.name}: {key} has unmatched {character!r} in line {line_number}"
                )
                break
            stack.pop()
    if quote is not None:
        errors.append(f"{path.name}: {key} has an unclosed {quote} string")
    if stack:
        character, offset = stack[-1]
        line_number = without_comments.count("\n", 0, offset) + 1
        errors.append(
            f"{path.name}: {key} has unclosed {character!r} from line {line_number}"
        )
    return errors


def _validate_theme(path: Path, name: str, values: dict) -> list[str]:
    errors = []
    missing_top = sorted(REQUIRED_TOP_LEVEL_KEYS - values.keys())
    if missing_top:
        errors.append(f"{path.name}: {name} missing top-level keys: {', '.join(missing_top)}")

    for engine_key in ("card-mod-theme", "uix-theme"):
        if values.get(engine_key) != name:
            errors.append(f"{path.name}: {engine_key} must match theme name {name!r}")

    for key, value in values.items():
        if key == "modes":
            continue
        if not isinstance(key, str) or not isinstance(value, str):
            errors.append(f"{path.name}: {name}.{key} must be a string")
        elif (key.startswith("card-mod-") or key.startswith("uix-")) and not key.endswith("-theme"):
            if any(tok in value for tok in ("{{", "{%")):
                errors.append(f"{path.name}: {key} must be static CSS without templates")
            errors.extend(_validate_css(path, key, value))

    modes = values.get("modes")
    if not isinstance(modes, dict) or set(modes.keys()) != MODE_NAMES:
        errors.append(f"{path.name}: {name}.modes must define both light and dark modes")
        return errors

    for mode_name, section in modes.items():
        if not isinstance(section, dict) or not section:
            errors.append(f"{path.name}: {name}.modes.{mode_name} must not be empty")
            continue
        for key, value in section.items():
            if not isinstance(key, str) or not isinstance(value, str):
                errors.append(f"{path.name}: {name}.modes.{mode_name}.{key} must be a string")
        missing_mode = sorted(REQUIRED_MODE_KEYS - section.keys())
        if missing_mode:
            errors.append(
                f"{path.name}: {name}.modes.{mode_name} missing keys: {', '.join(missing_mode)}"
            )
        if section.get("ha-card-background") != "var(--ha-card-glass-tint)":
            errors.append(
                f"{path.name}: {name}.{mode_name} ha-card-background must reference var(--ha-card-glass-tint)"
            )
        if "var(--ha-space-1)" not in section.get("ha-dialog-surface-backdrop-filter", ""):
            errors.append(f"{path.name}: {name}.{mode_name} modern popup blur must be gated for legacy HACS")
        if "var(--ha-color-neutral-50)" not in section.get("ha-dialog-surface-background", ""):
            errors.append(f"{path.name}: {name}.{mode_name} modern popup tint must be gated for legacy HACS")
        if section.get("ha-dialog-scrim-backdrop-filter") != "none":
            errors.append(f"{path.name}: {name}.{mode_name} must not filter the legacy dialog ancestor")
        for key in (
            "bubble-main-background-color",
            "bubble-horizontal-buttons-stack-background-color",
            "navbar-background-color",
        ):
            if section.get(key) != "transparent":
                errors.append(f"{path.name}: {name}.{mode_name} {key} must remain transparent")

    return errors


def main() -> None:
    errors = []
    all_themes = {}
    files = sorted(THEMES_DIR.glob("*.yaml"))
    if not files:
        raise SystemExit("No theme YAML files found in themes/.")

    for path in files:
        raw = path.read_text(encoding="utf-8")
        header = raw.splitlines()[:2]
        expected_header = f"# ver. {EXPECTED_VERSION} - ({EXPECTED_RELEASE_DATE})"
        if len(header) < 2 or header[1] != expected_header:
            errors.append(f"{path.name}: expected version header {expected_header!r}")
        try:
            data = _load_yaml(raw)
        except Exception as err:
            errors.append(f"{path.name}: invalid YAML: {err}")
            continue
        if not isinstance(data, dict) or len(data) != 1:
            errors.append(f"{path.name}: expected exactly one top-level theme")
            continue
        name, values = next(iter(data.items()))
        if not isinstance(name, str) or not isinstance(values, dict):
            errors.append(f"{path.name}: invalid top-level theme definition")
            continue
        all_themes[name] = values
        errors.extend(_validate_theme(path, name, values))

    if errors:
        raise SystemExit("\n".join(errors))
    parser_mode = "PyYAML" if HAS_YAML else "fallback parser"
    print(f"Validated {len(files)} automatic themes ({', '.join(all_themes)}) [{parser_mode}].")


if __name__ == "__main__":
    main()
