#!/usr/bin/env python3
"""Checks the Soft variant: WCAG 2 contrast, APCA Lc and HSL saturation.

The classic theme is not gated; it is more intense by design.
"""
import colorsys
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_RATIO = 4.5
LC_RANGE = (75.0, 85.0)  # |Lc| of foreground on background
MAX_SATURATION = 60.0
# Base colors approved by the owner above the saturation cap. Do not add derived colors.
EXEMPT = {"#d69a55": "primary", "#e2b67c": "accentForeground"}


def load(path):
    return json.loads((ROOT / path).read_text())


def rgb(value):
    return [int(value[i : i + 2], 16) for i in (1, 3, 5)]


def over(color, surface):
    """Composites a #rrggbb[aa] color over an opaque surface."""
    if len(color) == 7:
        return color
    alpha = int(color[7:], 16) / 255
    mixed = (round(f * alpha + b * (1 - alpha)) for f, b in zip(rgb(color), rgb(surface)))
    return "#" + "".join(f"{v:02x}" for v in mixed)


def luminance(color):
    r, g, b = (
        c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        for c in (v / 255 for v in rgb(color))
    )
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag(text, surface):
    high, low = sorted((luminance(text), luminance(surface)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def apca(text, surface):
    """APCA-W3 0.0.98G-4g. Negative for light text on a dark surface."""

    def y(color):
        r, g, b = ((v / 255) ** 2.4 for v in rgb(color))
        value = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
        return value + (0.022 - value) ** 1.414 if value < 0.022 else value

    yt, ys = y(text), y(surface)
    if abs(ys - yt) < 0.0005:
        return 0.0
    if ys > yt:
        c = (ys**0.56 - yt**0.57) * 1.14
        return 0.0 if c < 0.1 else (c - 0.027) * 100
    c = (ys**0.65 - yt**0.62) * 1.14
    return 0.0 if c > -0.1 else (c + 0.027) * 100


def saturation(color):
    return colorsys.rgb_to_hls(*(v / 255 for v in rgb(color)))[2] * 100


theme = load("themes/soft.json")
tokens = theme["tokens"]
term = load("terminal/soft.json")["terminal"]
pairs = {}  # (text label, surface label) -> (text hex, surface hex)
covered = set()


def pair(text, surfaces, source=tokens, prefix="", under=None):
    """Registers text-on-surface pairs. `under` is the base below a translucent surface."""
    for surface in surfaces:
        base = source[under] if under else None
        background = over(source[surface], base) if base else source[surface]
        label = prefix + surface + (f" over {under}" if under else "")
        pairs[(prefix + text, label)] = (over(source[text], background), background)
        covered.update({prefix + text, prefix + surface})


page = ["--background", "--editor-surface", "--card", "--popover"]
sidebars = ["--sidebar", "--worktree-sidebar"]
rows = ["--sidebar-accent", "--worktree-sidebar-accent", "--worktree-sidebar-active"]

pair("--foreground", page + ["--secondary", "--muted", "--accent", "--chat-user-message",
                             "--chat-code-block", "--tab-bar"])
pair("--muted-foreground", page + sidebars + rows + ["--muted", "--accent"])
pair("--card-foreground", ["--card"])
pair("--popover-foreground", ["--popover"])
pair("--primary-foreground", ["--primary"])
pair("--secondary-foreground", ["--secondary"])
pair("--accent-foreground", page + ["--accent"])
pair("--theme-accent-foreground", page + ["--accent"])
pair("--primary", page)
pair("--sidebar-foreground", ["--sidebar"] + rows)
pair("--worktree-sidebar-foreground", ["--worktree-sidebar"] + rows)
pair("--sidebar-accent-foreground", ["--sidebar"] + rows)
pair("--worktree-sidebar-accent-foreground", ["--worktree-sidebar"] + rows)
pair("--sidebar-primary-foreground", ["--sidebar-primary"])
pair("--host-badge-foreground", ["--host-badge"])
pair("--tab-active-foreground", ["--tab-active"])
pair("--tab-inactive-foreground", ["--tab-inactive", "--tab-bar"])
pair("--chat-bold-foreground", ["--background", "--chat-user-message"])
pair("--chat-muted-foreground", ["--background", "--chat-user-message", "--chat-code-block"])
pair("--chat-inline-code-foreground", ["--chat-inline-code"])
pair("--chat-selection-foreground", ["--chat-selection"])
pair("--text-link", page + ["--chat-user-message"])
pair("--foreground", ["--editor-selection"], under="--editor-surface")
for name in [k for k in tokens if k.startswith("--git-decoration-")]:
    pair(name, ["--background"] + sidebars + rows)
for kind in ("added", "removed"):
    for layer in ("background", "emphasis", "gutter"):
        surface = f"--diff-{kind}-{layer}"
        pair("--foreground", [surface], under="--editor-surface")
        pair(f"--diff-{kind}", [surface], under="--editor-surface")
    pair(f"--diff-{kind}", ["--editor-surface"])

# Syntax colors on the editor, on diff lines and on chat code blocks.
# Syntax colors on the overlays (word-level diff emphasis and the editor selection) are
# accepted as not gated; some are below 4.5, as in the classic theme.
editor = tokens["--editor-surface"]
surfaces = {name: tokens[name] for name in ("--editor-surface", "--chat-code-block")}
for kind in ("added", "removed"):
    name = f"--diff-{kind}-background"
    surfaces[name] = over(tokens[name], editor)
for entry in theme["tokenColors"]:
    color = entry["settings"].get("foreground")
    if color:
        for name, surface in surfaces.items():
            pairs[("syntax " + entry["scope"][0], name)] = (color, surface)

# ANSI black is a surface color, not text.
ansi = ("red green yellow blue magenta cyan white brightBlack brightRed brightGreen "
        "brightYellow brightBlue brightMagenta brightCyan brightWhite").split()
for name in ["foreground", "bold", "cursor"] + ansi:
    pair(name, ["background"], source=term, prefix="")
pair("cursorAccent", ["cursor"], source=term)
pair("selectionForeground", ["selectionBackground"], source=term)

failures = []

# Every color token is either measured above or listed here as non-text.
decorative = {
    "--border", "--input", "--ring", "--sidebar-border", "--sidebar-ring",
    "--worktree-sidebar-border", "--worktree-sidebar-ring",
    "--worktree-sidebar-active-border", "--tab-active-indicator", "--split-divider",
    "--split-divider-hover", "--chart-1", "--chart-2", "--chart-3", "--chart-4",
    "--chart-5", "black",
}
for name in sorted((set(tokens) | set(term)) - covered - decorative):
    failures.append(f"unclassified color: {name}")

print("| text | surface | colors | WCAG | APCA Lc |")
print("| --- | --- | --- | --- | --- |")
for (text, surface), (fg, bg) in pairs.items():
    ratio, lc = wcag(fg, bg), apca(fg, bg)
    ok = ratio >= MIN_RATIO
    print(f"| {text} | {surface} | {fg} on {bg} | {ratio:.2f}{'' if ok else ' FAIL'} | {lc:.1f} |")
    if not ok:
        failures.append(f"{text} on {surface}: {ratio:.2f} < {MIN_RATIO}")

for label, fg, bg in (
    ("app", tokens["--foreground"], tokens["--background"]),
    ("terminal", term["foreground"], term["background"]),
):
    lc = abs(apca(fg, bg))
    print(f"\n{label} foreground on background: |Lc| {lc:.1f} (allowed {LC_RANGE[0]:g}-{LC_RANGE[1]:g})")
    if not LC_RANGE[0] <= lc <= LC_RANGE[1]:
        failures.append(f"{label} foreground APCA out of range: {lc:.1f}")

colors = list(tokens.values()) + list(term.values())
colors += [e["settings"]["foreground"] for e in theme["tokenColors"] if "foreground" in e["settings"]]
bases = sorted({c[:7].lower() for c in colors})
for color in bases:
    value = saturation(color)
    if color in EXEMPT:
        print(f"saturation exempt (approved base color): {color} {EXEMPT[color]} {value:.1f} %")
    elif value > MAX_SATURATION:
        failures.append(f"saturation {color}: {value:.1f} % > {MAX_SATURATION:g} %")
print(f"highest other saturation: {max(saturation(c) for c in bases if c not in EXEMPT):.1f} %")

classic = {c.lower() for c in load("palette/classic.json").values()}
for color in sorted(classic & set(bases)):
    failures.append(f"classic color left in Soft: {color}")

if failures:
    sys.exit("\n" + "\n".join(failures))
print(f"\nSoft contrast checks passed: {len(pairs)} text pairs.")
