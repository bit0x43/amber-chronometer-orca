# Contributing

Fixes and new ideas are welcome. Open an issue first for larger changes.

1. Fork, branch, and make your change.
2. Run `./scripts/check.sh`. If you have Orca, also run `orca plugin validate .`.
3. Open a pull request. For visual changes, attach a screenshot of your own screen.

## Rules

- Original work only. Add no names, characters, logos, artwork, fonts, quotes or audio
  from films, shows, games or brands, in files, commit messages or screenshots.
- The plugin stays content only (`"execution": "data"`).

## Palette

Colors live in `palette/classic.json` and `palette/soft.json`. `scripts/generate.py` says
which color role each theme token uses and writes `themes/` and `terminal/`; do not edit
those files by hand.

1. Edit a palette (or the token mapping in `scripts/generate.py`).
2. Run `python3 scripts/generate.py`.
3. Run `./scripts/check.sh` and commit the palette and the generated files together.

`scripts/contrast.py` gates Soft only: text pairs at WCAG 4.5:1 or better, foreground on
background at APCA |Lc| 75–85, and HSL saturation at 60 % or less. `#D69A55` and `#E2B67C`
are approved base colors above that cap and the only exemptions. A new token must be added
to that script, either as a text pair or as decorative. Syntax colors on
overlays (word-level diff highlights and the editor selection) are not gated. Highlights
are measured composited over the editor background.

The main roles:

| Role | Key | Classic | Soft |
| --- | --- | --- | --- |
| Background | `background` | `#140B04` | `#1C1814` |
| Sidebar / tab bar / code block | `shade` | `#0E0702` | `#171410` |
| Card / muted | `card` | `#1F1208` | `#231E19` |
| Popover / secondary / ANSI black | `raised` | `#2B1A0B` | `#2A241E` |
| Hover and active rows | `accent` | `#3D250E` | `#322A23` |
| Border (decorative only) | `border` | `#5C3A17` | `#433A30` |
| Text | `foreground` | `#F2DFB6` | `#E2D5BB` |
| Muted text | `muted` | `#B09068` | `#A29279` |
| Primary amber | `primary` | `#FF9E2C` | `#D69A55` |
| Bright amber | `accentForeground` | `#FFC15A` | `#E2B67C` |
| Teal | `cyan` | `#5FA8A0` | `#7FA79E` |
| Olive | `green` | `#A9B665` | `#A4AB7A` |
| Red | `red` | `#E5482F` | `#CF7D68` |
| Bright red | `brightRed` | `#FF6A4D` | `#CF7D68` |
| Rose | `magenta` | `#C9779A` | `#B98A9B` |
| Steel blue | `blue` | `#6F93B5` | `#869CB1` |
| Comment | `comment` | `#98794F` | `#9B8C75` |

The sibling repository shares these palettes. If you change a color, say so in the pull
request so both can be updated.

## Ideas

- A light "ledger paper" variant
- An openly licensed pixel font
- A file icon theme
