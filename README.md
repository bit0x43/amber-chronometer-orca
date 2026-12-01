# Amber Chronometer for Orca

A retro amber-CRT theme for [Orca](https://orca.dev): warm phosphor on dark brown, cream
text and brass accents. It is a content-only plugin with an app theme, editor syntax colors
and terminal colors.

## Variants

| Theme | Look | Text on background |
| --- | --- | --- |
| **Amber Chronometer** | Classic: saturated amber on near-black brown | 14.8:1 |
| **Amber Chronometer Soft** | Same hues with less saturation and gentler contrast | 12.2:1 |

Soft keeps its listed text pairs at 4.5:1 or better and its colors at 60 % HSL saturation
or less, except two base colors (`#D69A55` and `#E2B67C`). Syntax colors on
overlays (word-level diff highlights and the editor selection) are not gated by that check
and can fall below 4.5:1.

Using Claude Code? See [amber-chronometer-claude](https://github.com/bit0x43/amber-chronometer-claude).

## Install

```sh
orca plugin install bit0x43/amber-chronometer-orca
```

Choose **Amber Chronometer** or **Amber Chronometer Soft** under Settings → Appearance. The
terminal colors are separate themes with the same names; look for them in the theme picker
under Settings → Terminal.

## Develop

```sh
git clone https://github.com/bit0x43/amber-chronometer-orca.git
cd amber-chronometer-orca
orca plugin dev load .      # reloads as you edit
orca plugin dev unload .    # remove it
```

Do not edit `themes/` or `terminal/` by hand. Change a color in `palette/`, then regenerate
and check (needs `python3` and `jq`):

```sh
python3 scripts/generate.py   # writes themes/ and terminal/
./scripts/check.sh            # includes the Soft contrast table
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
