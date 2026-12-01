#!/usr/bin/env python3
"""Generates the theme files from the palettes.

    python3 scripts/generate.py           write themes/ and terminal/
    python3 scripts/generate.py --check   fail if a committed file is out of date

Colors live in palette/*.json. This file says which color role each token uses,
for every variant. "role/40" is that role's color with alpha 0x40.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# palette name -> theme file name
VARIANTS = {"classic": "dark", "soft": "soft"}
# Token references that differ from TOKENS in one variant.
OVERRIDES = {
    # Weaker tints keep syntax colors and diff colors readable on diff highlights.
    "soft": {
        "--diff-added-background": "green/18",
        "--diff-removed-background": "red/1a",
        "--diff-added-emphasis": "green/3e",
        "--diff-removed-emphasis": "red/28",
        "--diff-removed-gutter": "brightRed/28",
    },
}

TOKENS = {
    "--background": "background",
    "--editor-surface": "background",
    "--foreground": "foreground",
    "--card": "card",
    "--card-foreground": "foreground",
    "--popover": "raised",
    "--popover-foreground": "foreground",
    "--primary": "primary",
    "--primary-foreground": "background",
    "--secondary": "raised",
    "--secondary-foreground": "foreground",
    "--muted": "card",
    "--muted-foreground": "muted",
    "--accent": "accent",
    "--accent-foreground": "accentForeground",
    "--border": "border",
    "--input": "border",
    "--ring": "primary",
    "--chart-1": "primary",
    "--chart-2": "green",
    "--chart-3": "cyan",
    "--chart-4": "red",
    "--chart-5": "magenta",
    "--sidebar": "shade",
    "--sidebar-foreground": "foreground",
    "--sidebar-accent": "raised",
    "--sidebar-accent-foreground": "accentForeground",
    "--sidebar-border": "border",
    "--sidebar-ring": "primary",
    "--worktree-sidebar": "shade",
    "--worktree-sidebar-foreground": "foreground",
    "--worktree-sidebar-accent": "raised",
    "--worktree-sidebar-accent-foreground": "accentForeground",
    "--worktree-sidebar-border": "border",
    "--worktree-sidebar-ring": "primary",
    "--sidebar-primary": "primary",
    "--sidebar-primary-foreground": "background",
    "--worktree-sidebar-active": "accent",
    "--worktree-sidebar-active-border": "primary",
    "--host-badge": "hostBadge",
    "--host-badge-foreground": "hostBadgeForeground",
    "--tab-bar": "shade",
    "--tab-active": "background",
    "--tab-active-foreground": "accentForeground",
    "--tab-active-indicator": "primary",
    "--tab-inactive": "shade",
    "--tab-inactive-foreground": "muted",
    "--split-divider": "border",
    "--split-divider-hover": "primary",
    "--chat-user-message": "raised",
    "--chat-bold-foreground": "accentForeground",
    "--chat-muted-foreground": "muted",
    "--chat-inline-code": "raised",
    "--chat-inline-code-foreground": "accentForeground",
    "--chat-code-block": "shade",
    "--chat-selection": "primary",
    "--chat-selection-foreground": "background",
    "--text-link": "cyan",
    "--theme-accent-foreground": "primary",
    "--editor-selection": "primary/40",
    "--diff-added": "green",
    "--diff-added-background": "green/1f",
    "--diff-added-emphasis": "green/45",
    "--diff-added-gutter": "green/33",
    "--diff-removed": "brightRed",
    "--diff-removed-background": "red/24",
    "--diff-removed-emphasis": "red/50",
    "--diff-removed-gutter": "red/3a",
    "--git-decoration-added": "green",
    "--git-decoration-modified": "accentForeground",
    "--git-decoration-deleted": "brightRed",
    "--git-decoration-renamed": "cyan",
    "--git-decoration-untracked": "brightGreen",
    "--git-decoration-copied": "blue",
    "--git-decoration-ignored": "ignored",
}

# (scopes, color role or None, font style or None)
SYNTAX = [
    (["comment", "punctuation.definition.comment"], "comment", "italic"),
    (["keyword", "storage", "storage.type", "storage.modifier"], "primary", None),
    (["keyword.operator", "punctuation", "meta.brace"], "operator", None),
    (["string", "string.quoted", "markup.inline.raw"], "green", None),
    (["constant.character.escape", "string.regexp"], "cyan", None),
    (["constant.numeric", "constant.language", "constant.other", "support.constant"], "magenta", None),
    (["entity.name.function", "support.function", "meta.function-call.generic"], "accentForeground", "bold"),
    (["entity.name.type", "entity.name.class", "entity.other.inherited-class", "support.type", "support.class"], "cyan", None),
    (["variable", "meta.definition.variable"], "foreground", None),
    (["variable.parameter"], "parameter", "italic"),
    (["variable.language"], "brightRed", "italic"),
    (["variable.other.property", "support.type.property-name", "meta.object-literal.key"], "parameter", None),
    (["entity.name.tag", "punctuation.definition.tag"], "brightRed", None),
    (["entity.other.attribute-name"], "operator", "italic"),
    (["markup.heading", "entity.name.section"], "primary", "bold"),
    (["markup.bold"], "accentForeground", "bold"),
    (["markup.italic"], None, "italic"),
    (["markup.underline.link", "string.other.link"], "cyan", "underline"),
    (["markup.inserted"], "green", None),
    (["markup.deleted"], "brightRed", None),
    (["markup.changed"], "accentForeground", None),
    (["invalid", "invalid.illegal"], "brightRed", "underline"),
]

TERMINAL = {
    "background": "background",
    "foreground": "foreground",
    "cursor": "primary",
    "cursorAccent": "background",
    "selectionBackground": "border",
    "selectionForeground": "brightWhite",
    "bold": "accentForeground",
    "black": "raised",
    "red": "red",
    "green": "green",
    "yellow": "primary",
    "blue": "blue",
    "magenta": "magenta",
    "cyan": "cyan",
    "white": "white",
    "brightBlack": "brightBlack",
    "brightRed": "brightRed",
    "brightGreen": "brightGreen",
    "brightYellow": "accentForeground",
    "brightBlue": "brightBlue",
    "brightMagenta": "brightMagenta",
    "brightCyan": "brightCyan",
    "brightWhite": "brightWhite",
}

def render(palette, overrides):
    used = set()

    def color(ref):
        role, _, alpha = ref.partition("/")
        used.add(role)
        return palette[role] + alpha

    syntax = []
    for scopes, ref, style in SYNTAX:
        settings = {}
        if ref:
            settings["foreground"] = color(ref)
        if style:
            settings["fontStyle"] = style
        syntax.append({"scope": scopes, "settings": settings})
    theme = {
        "schemaVersion": 1,
        "base": "dark",
        "tokens": {name: color(ref) for name, ref in {**TOKENS, **overrides}.items()},
        "tokenColors": syntax,
    }
    terminal = {
        "schemaVersion": 1,
        "mode": "dark",
        "terminal": {name: color(ref) for name, ref in TERMINAL.items()},
    }
    unused = set(palette) - used
    if unused:
        sys.exit("unused palette roles: " + ", ".join(sorted(unused)))
    return {"themes": theme, "terminal": terminal}


def main(argv):
    if argv not in ([], ["--check"]):
        sys.exit("usage: generate.py [--check]")
    stale = []
    for variant, name in VARIANTS.items():
        palette = json.loads((ROOT / "palette" / f"{variant}.json").read_text())
        for folder, data in render(palette, OVERRIDES.get(variant, {})).items():
            path = ROOT / folder / f"{name}.json"
            # No trailing newline: the classic files have none.
            content = json.dumps(data, indent=2).encode()
            if not argv:
                path.write_bytes(content)
            elif not path.is_file() or path.read_bytes() != content:
                stale.append(f"{folder}/{name}.json")
    if stale:
        sys.exit("out of date, run python3 scripts/generate.py: " + ", ".join(stale))


if __name__ == "__main__":
    main(sys.argv[1:])
