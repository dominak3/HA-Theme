#!/usr/bin/env python3
"""Validate Bevel Glass theme YAML, engine references, compatibility contracts and embedded CSS."""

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
EXPECTED_VERSION = "1.0.0"
EXPECTED_RELEASE_DATE = "2026-12-10"

REQUIRED_COMPATIBILITY_KEYS = {
    "bubble-main-background-color",
    "bubble-select-list-background-color",
    "navbar-background-color",
    "navbar-backdrop-filter",
    "simple-swipe-card-pagination-dot-active-color",
    "sidebar-backdrop-filter",
    "sidebar-border-color",
    "mdc-theme-surface",
    "md-menu-container-color",
    "wa-color-surface-raised",
    "ha-card-glass-tint",
    "ha-card-backdrop-filter",
    "ha-card-glass-inset-shadow",
    "card-mod-sidebar",
    "card-mod-drawer",
    "card-mod-card",
    "card-mod-root",
    "card-mod-badge",
    "bevel-glass-badge-shadow",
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
                # Strip inline comment if unquoted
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


def _validate_theme_values(path: Path, name: str, values: dict) -> list[str]:
    errors = []
    modes = values.get("modes")
    if modes is not None:
        if not isinstance(modes, dict) or not modes or not set(modes).issubset(MODE_NAMES):
            errors.append(f"{path.name}: {name}.modes must contain light and/or dark")
        else:
            for mode_name, mode_values in modes.items():
                if not isinstance(mode_values, dict) or not mode_values:
                    errors.append(f"{path.name}: {name}.modes.{mode_name} must not be empty")
                    continue
                for key, value in mode_values.items():
                    if not isinstance(key, str) or not isinstance(value, str):
                        errors.append(
                            f"{path.name}: {name}.modes.{mode_name}.{key} must be a string"
                        )
                    if isinstance(value, str) and (key.startswith("card-mod-") or key.startswith("uix-")):
                        if not key.endswith("-theme"):
                            errors.extend(_validate_css(path, f"{mode_name}.{key}", value))

    for key, value in values.items():
        if key == "modes":
            continue
        if not isinstance(key, str) or not isinstance(value, str):
            errors.append(f"{path.name}: {name}.{key} must be a string")
        if isinstance(value, str) and (key.startswith("card-mod-") or key.startswith("uix-")):
            if not key.endswith("-theme"):
                errors.extend(_validate_css(path, key, value))
    return errors


def _validate_compatibility(path: Path, name: str, values: dict) -> list[str]:
    errors = []
    sections = [values]
    modes = values.get("modes")
    if isinstance(modes, dict):
        sections.extend(value for value in modes.values() if isinstance(value, dict))

    for section in sections:
        if "card-mod-theme" not in section:
            continue
        missing_keys = sorted(REQUIRED_COMPATIBILITY_KEYS - section.keys())
        if missing_keys:
            errors.append(
                f"{path.name}: {name} compatibility keys missing: "
                + ", ".join(missing_keys)
            )
        card_css = section.get("card-mod-card")
        root_css = section.get("card-mod-root")
        if not isinstance(card_css, str) or not isinstance(root_css, str):
            continue

        if any(token in card_css for token in ("{{", "{%")):
            errors.append(f"{path.name}: {name} card-mod-card must remain static CSS without templates")

        if "Lite" not in name:
            if "var(--ha-space-1)" not in section.get("ha-dialog-surface-backdrop-filter", ""):
                errors.append(f"{path.name}: {name} modern popup blur must be gated for legacy HACS")
            if "var(--ha-color-neutral-50)" not in section.get("ha-dialog-surface-background", ""):
                errors.append(f"{path.name}: {name} modern popup tint must be gated for legacy HACS")
            for key in ("app-header-background-color", "sidebar-background-color"):
                if not section[key].startswith("rgba("):
                    errors.append(f"{path.name}: {name} Full {key} must use translucent rgba()")

        if section.get("ha-dialog-scrim-backdrop-filter") != "none":
            errors.append(f"{path.name}: {name} must not filter the legacy dialog ancestor")

        if section.get("ha-card-background") != "var(--ha-card-glass-tint)":
            errors.append(f"{path.name}: {name} ha-card-background must reference var(--ha-card-glass-tint) for native glass fallback")

        for key in (
            "bubble-main-background-color",
            "bubble-horizontal-buttons-stack-background-color",
            "navbar-background-color",
        ):
            if section.get(key) != "transparent":
                errors.append(f"{path.name}: {name} {key} must remain transparent")

        if "Lite" in name:
            for key in (
                "ha-card-backdrop-filter",
                "sidebar-backdrop-filter",
                "navbar-backdrop-filter",
                "app-header-backdrop-filter",
                "ha-dialog-surface-backdrop-filter",
                "bevel-glass-popup-backdrop-filter",
            ):
                if section.get(key) != "none":
                    errors.append(f"{path.name}: {name} Lite {key} must be none")
            for key in ("app-header-background-color", "sidebar-background-color"):
                if section[key] != "transparent":
                    errors.append(f"{path.name}: {name} Lite {key} must be transparent")
            if section["ha-dialog-surface-background"] != section["primary-background-color"]:
                errors.append(f"{path.name}: {name} Lite dialog surface must be opaque")
            if section.get("bevel-glass-popup-surface") != section.get("primary-background-color"):
                errors.append(f"{path.name}: {name} Lite popups must be fully opaque")
            if re.search(r"(?<![\w-])(?:-webkit-)?backdrop-filter\s*:", card_css):
                errors.append(f"{path.name}: {name} Lite card CSS must not use backdrop-filter")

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
        errors.extend(_validate_theme_values(path, name, values))
        errors.extend(_validate_compatibility(path, name, values))

    for name, values in all_themes.items():
        sections = [values]
        modes = values.get("modes")
        if isinstance(modes, dict):
            sections.extend(value for value in modes.values() if isinstance(value, dict))
        for section in sections:
            for key in ("card-mod-theme", "uix-theme"):
                target = section.get(key)
                if target and target not in all_themes:
                    errors.append(f"{name}: {key} references missing theme {target!r}")

    if errors:
        raise SystemExit("\n".join(errors))
    parser_mode = "PyYAML" if HAS_YAML else "fallback parser"
    print(f"Validated {len(files)} files and {len(all_themes)} themes ({parser_mode}).")


if __name__ == "__main__":
    main()
