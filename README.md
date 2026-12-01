# CockyCam color palette

One list of colors for every app made with the CockyCam look. Open `palette.html` in a browser to see them on a color wheel, compare the main purple with the other hue families, and try ratios by dragging bars.

- `palette.json` is the source. Every color has a status.
- `palette.css` has CSS variables for the **approved** colors only.
- `palette.html` is the visual sheet. It runs offline and sends nothing anywhere.
- `build_palette.py` rebuilds the other files from `palette.json` (Python 3, standard library only): `python build_palette.py`

## Statuses

| Status | Meaning |
|---|---|
| approved | Decided. Safe to use. |
| open | Shown while exploring, not picked. Do not ship. |
| proposed | A gap-filler waiting for a yes. Do not ship. |
| not-used | Shown and passed over. |

Contrast numbers are WCAG ratios against the dark background `#0D011E` and the off-white `#FEF9F9`. At least 4.5:1 is fine for small text, 3:1 for large or bold text only; anything lower is for fills.

The main color is the primary purple `#4501FC`. The pointer and text caret are Hooker's green `#49796B` in every app. Red is used only on the Recording sign.

## Approved (17)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Background | `#0D011E` | 1.0:1 | 19.4:1 | neutral | The dark violet-black behind everything. Sampled from the CockyCam iOS logo. |
| Primary purple | `#4501FC` | 2.6:1 | 7.6:1 | purple | Main brand and accent color: buttons, fills, active states, key shapes. Lower part of the Cocky letters. Never text on the dark background; on dark give it a lighter rim, glow or label. |
| Upper letters orchid | `#F25EFB` | 7.5:1 | 2.6:1 | magenta | Top of the Cocky letters, which fade down into the primary purple. Rim highlight on the very top edge is #FC86FA. |
| Lobe pink | `#FB05A7` | 5.5:1 | 3.5:1 | pink | The big lobe on top of the logo. Covers the hot end of the palette. |
| Small lobe, left | `#FB07CB` | 5.8:1 | 3.4:1 | magenta | The small left lobe. |
| Small lobe, right | `#FB04BE` | 5.6:1 | 3.4:1 | magenta | The small right lobe. |
| Cam light | `#D477FD` | 7.6:1 | 2.6:1 | purple | The light color on the word Cam. Rim highlight is #F8ACFA. |
| White | `#FEF9F9` | 19.4:1 | 1.0:1 | neutral | Text and light surfaces. A faint warm off-white, not pure white. |
| Near-primary blue | `#4766FF` | 4.4:1 | 4.4:1 | blue | Supporting blue, 26 degrees of hue from the primary. Just under 4.5:1 on both dark and white: fills, icons, headings, large or bold text. A suggested job (live or active states and links) was not confirmed. |
| Hooker's green | `#49796B` | 4.1:1 | 4.8:1 | green | The mouse pointer and the text caret, in every app. Where the platform will not let the app set them, say so instead of faking it. Where the app draws it over the primary purple, add a thin light outline. |
| Lime | `#BAFE03` | 16.6:1 | 1.2:1 | yellow-green | No job assigned yet. Exact inverse of the primary purple. Farthest in hue from the pointer, so it weakens the pointer least. |
| Bright green | `#2AFF00` | 14.8:1 | 1.3:1 | green | No job assigned yet. Halfway between lime and spring green. |
| Spring-style green | `#04FA58` | 14.2:1 | 1.4:1 | green | No job assigned yet. Inverse of the lobe pink. Not the web color named SpringGreen, which is #00FF7F. Closest in hue to the pointer. |
| Recording crimson | `#DC143C` | 4.0:1 | 4.8:1 | red | One of three colors the Recording label and circle shift between. 4.0:1 on dark: set the label large or bold. The only place red is used. |
| Recording warm red | `#FF1900` | 5.2:1 | 3.7:1 | red | Second color in the Recording shift. |
| Recording red-orange | `#FF3300` | 5.5:1 | 3.5:1 | red | Third color in the Recording shift. Also the first choice if an app ever needs an error red (ask first). |
| Recording plate | `#020004` | at 90% | n/a | neutral | The dark pill the Recording sign sits on, over the video (the shadowy layer). Used at 90 percent. Size 196 x 38, radius 19, in the running CockyCam program. |

## Open: shown, not picked (7)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Electric blue | `#0095FF` | 6.5:1 | 3.0:1 | blue | Shown 2026-11-15, not picked. 6.5:1 on dark. |
| Glow blue | `#00BFFF` | 9.5:1 | 2.0:1 | cyan | Shown, not picked. Leans cyan. |
| Deep electric blue | `#006AFF` | 4.3:1 | 4.5:1 | blue | Shown, not picked. |
| Azure-leaning blue | `#2681FF` | 5.4:1 | 3.6:1 | blue | Shown, not picked. |
| Most electric blue | `#265CFF` | 3.9:1 | 5.0:1 | blue | Shown, not picked. Fills only on dark. |
| Spring green (web) | `#00FF7F` | 15.0:1 | 1.3:1 | green | The real named color SpringGreen. Never shown as a candidate. |
| Darker spring green | `#00882D` | 4.4:1 | 4.4:1 | green | Made up by Claude as a darker partner for the spring-style green. 4.4:1 on dark and on white. |

## Proposed: needs a yes (6)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Highlighter yellow | `#FFE600` | 15.9:1 | 1.2:1 | yellow | Claude's proposal: a true yellow in the same neon strength as the greens. |
| Neon orange | `#FF8A00` | 8.5:1 | 2.3:1 | orange | Claude's proposal: sits between the red-orange and the yellow, with a golden undertone. |
| Neon aqua | `#00E5CF` | 12.6:1 | 1.5:1 | aqua | Claude's proposal: fills the gap between the greens and the glow blue. |
| Violet surface | `#1B0A33` | 1.1:1 | 17.7:1 | neutral | Claude's proposal: a panel or card one step lighter than the background, same violet tint. |
| Violet line | `#4A3B66` | 2.0:1 | 9.5:1 | neutral | Claude's proposal: thin lines and dividers. Not for text. |
| Violet muted text | `#C4BAD6` | 10.9:1 | 1.8:1 | neutral | Claude's proposal: the quiet detail line under a heading, kept strong enough to read. |

## Passed over (5)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Almost-purple blue | `#5747FF` | 3.6:1 | 5.4:1 | blue | Only 11 degrees from the primary: reads as a lighter purple. |
| Cobalt | `#0047AB` | 2.4:1 | 8.1:1 | blue | Ruled out: murky on the dark background. |
| Golden red-orange | `#FF550D` | 6.3:1 | 3.1:1 | orange | Shown while exploring reds. No red is wanted outside the Recording sign. |
| Rose red | `#FF2E74` | 5.7:1 | 3.4:1 | pink | Shown while exploring reds. Only 20 degrees from the lobe pink. |
| Muted rose | `#DB5879` | 5.5:1 | 3.5:1 | pink | Shown while exploring reds. |

## Coverage by hue family

| Family | Approved | Waiting | Status |
|---|---|---|---|
| purple | `#4501FC`, `#D477FD` | none | Covered |
| magenta | `#F25EFB`, `#FB07CB`, `#FB04BE` | none | Covered |
| pink | `#FB05A7` | none | Covered |
| red | `#DC143C`, `#FF1900`, `#FF3300` | none | Covered |
| orange | none | `#FF8A00` | Only proposed: needs a yes |
| yellow | none | `#FFE600` | Only proposed: needs a yes |
| yellow-green | `#BAFE03` | none | Covered |
| green | `#49796B`, `#2AFF00`, `#04FA58` | `#00FF7F`, `#00882D` | Covered |
| aqua | none | `#00E5CF` | Only proposed: needs a yes |
| cyan | none | `#00BFFF` | Only shown, not picked |
| blue | `#4766FF` | `#0095FF`, `#006AFF`, `#2681FF`, `#265CFF` | Covered |
| neutral | `#0D011E`, `#FEF9F9`, `#020004` | `#1B0A33`, `#4A3B66`, `#C4BAD6` | Covered |

## License

MIT. See `LICENSE`. The CockyCam mascot image (`assets/cocky.png`, also embedded in `palette.html`) is brand artwork and is not covered by that license.

*Generated by `build_palette.py`. Edit `palette.json`, not this file.*
