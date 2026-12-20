# CockyCam color palette

One list of colors for every app made with the CockyCam look. Open `palette.html` in a browser to see them on a color wheel, compare the main purple with the other hue families, and try ratios by dragging bars.

- `palette.json` is the source. Every color has a status.
- `palette.css` has CSS variables for the **approved** colors only.
- `palette.html` is the visual sheet. It runs offline and sends nothing anywhere. A Mood bar at the bottom mutes or flattens every color live (muted, matte, plain gray or purple gray), moves the dots on the wheel to match, and copies the adjusted colors as CSS variables.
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

## Approved (41)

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
| Lime | `#BAFE03` | 16.6:1 | 1.2:1 | yellow-green | Done: percent done and the Finished state in Octopussy, the Octobot printer dashboard. Exact inverse of the primary purple. Farthest in hue from the pointer, so it weakens the pointer least. |
| Bright green | `#2AFF00` | 14.8:1 | 1.3:1 | green | No job assigned yet. Halfway between lime and spring green. |
| Spring-style green | `#04FA58` | 14.2:1 | 1.4:1 | green | Going well: the Printing state and anything at temperature in Octopussy, the Octobot printer dashboard. Inverse of the lobe pink. Not the web color named SpringGreen, which is #00FF7F. Closest in hue to the pointer. |
| Gold | `#FFB800` | 11.6:1 | 1.7:1 | yellow | Heat, with neon orange: the Heating state, anything still warming up, the nozzle dot. First used in Octopussy, the Octobot printer dashboard. A true gold, not from the brand artwork. Reads as heat without drifting toward red, and sits beside the neon greens. 11.6:1 on dark. |
| Neon orange | `#FF8A00` | 8.5:1 | 2.3:1 | orange | Heat, with gold: the hotter of the two warm accents. First used in Octopussy, the Octobot printer dashboard. Sits between the red-orange and the yellow, with a golden undertone. Started as a gap-filler proposal; approved together with gold. 8.5:1 on dark. |
| Recording crimson | `#DC143C` | 4.0:1 | 4.8:1 | red | One of three colors the Recording label and circle shift between. 4.0:1 on dark: set the label large or bold. The only place red is used. |
| Recording warm red | `#FF1900` | 5.2:1 | 3.7:1 | red | Second color in the Recording shift. |
| Recording red-orange | `#FF3300` | 5.5:1 | 3.5:1 | red | Third color in the Recording shift. Also the first choice if an app ever needs an error red (ask first). |
| Recording plate | `#020004` | at 90% | n/a | neutral | The dark pill the Recording sign sits on, over the video (the shadowy layer). Used at 90 percent. Size 196 x 38, radius 19, in the running CockyCam program. |
| Program window background | `#0E0121` | 1.0:1 | 19.3:1 | neutral | The window color in the running CockyCam program. One step from the logo background #0D011E (Background, above). The program uses this one: pick one when the apps are unified. |
| Layer | `#14012A` | 1.0:1 | 18.9:1 | neutral | The surface one step up from the window color. |
| Pressed | `#15012B` | 1.0:1 | 18.8:1 | neutral | The pressed state of a surface. Almost the same as Layer. |
| Card | `#1A0132` | 1.1:1 | 18.4:1 | neutral | Cards and panels. |
| Hover | `#1E0538` | 1.1:1 | 17.8:1 | neutral | The hover state of a surface. |
| Divider line | `#260153` | 1.2:1 | 16.6:1 | neutral | Lines that divide one area from another. |
| Subtle outline | `#2E0160` | 1.2:1 | 15.6:1 | neutral | Outlines that should barely show. |
| Strong outline | `#B859A0` | 4.8:1 | 4.0:1 | magenta | Outlines that must be seen. |
| Accent, pressed step | `#2D02B0` | 1.7:1 | 11.5:1 | purple | A darker step of the main purple, for the pressed state. |
| Accent, middle step | `#4202EB` | 2.3:1 | 8.3:1 | purple | A near-twin of the primary in the program's list (its accent 2). No job is named for it. Sits on top of the primary on the wheel: only its lightness differs. |
| Accent, hover step | `#5B02FB` | 2.7:1 | 7.1:1 | purple | A lighter step of the main purple, for the hover state. |
| Accent glow | `#D764FB` | 6.8:1 | 2.8:1 | purple | The lighter rim, glow or label that goes on primary-colored things on dark (the program's accent text color). Rule 13 asks for exactly this; Cam light #D477FD is its close neighbour. |
| Live status | `#B940FB` | 5.0:1 | 3.9:1 | purple | The Live status. |
| Info status | `#FD91FC` | 10.2:1 | 1.9:1 | magenta | The Info status. |
| Secondary text | `#FED2FD` | 15.2:1 | 1.3:1 | neutral | Quieter text. A pale lilac. |
| Ready status | `#FEE2F5` | 16.7:1 | 1.2:1 | neutral | The Ready status. A very pale pink. |
| Problem status | `#FC0A73` | 5.2:1 | 3.7:1 | pink | The Problem status. A hot pink, not a red: the palette keeps red for the Recording sign. |
| Program pink | `#FC20B3` | 5.8:1 | 3.4:1 | pink | The program's pink. Near the logo's lobe pink #FB05A7. |
| Rose gold | `#F4A79D` | 10.4:1 | 1.9:1 | red | The Goldiecocks Zone on every CockyCam dial: its band and its words. The owner asked for a warm pink-gold and picked this one. The one color not taken from the brand artwork, which has no gold. A pale rose tint, not a red: the palette still keeps red for the Recording sign. 10.4:1 on dark. |
| Program text | `#FEFCFE` | 19.8:1 | 1.0:1 | neutral | Main text in the program. Almost the same as White #FEF9F9. |
| Tertiary text | `#DB8FC3` | 8.4:1 | 2.3:1 | pink | The quietest text that is still meant to be read. |
| Disabled text | `#970383` | 2.6:1 | 7.6:1 | magenta | Text that is switched off. Low contrast on purpose, for things that are switched off. Never for anything that has to be read (rule 9). |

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

## Proposed: needs a yes (2)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Highlighter yellow | `#FFE600` | 15.9:1 | 1.2:1 | yellow | Claude's proposal: a true yellow in the same neon strength as the greens. |
| Neon aqua | `#00E5CF` | 12.6:1 | 1.5:1 | aqua | Claude's proposal: fills the gap between the greens and the glow blue. |

## Passed over (8)

| Color | Hex | On dark | On white | Family | Notes |
|---|---|---|---|---|---|
| Violet surface | `#1B0A33` | 1.1:1 | 17.7:1 | neutral | Claude's gap-filler idea, replaced: the CockyCam program already has the real one (Card #1A0132), so this is not needed. |
| Violet line | `#4A3B66` | 2.0:1 | 9.5:1 | neutral | Claude's gap-filler idea, replaced: the CockyCam program already has the real one (Subtle outline #2E0160), so this is not needed. |
| Violet muted text | `#C4BAD6` | 10.9:1 | 1.8:1 | neutral | Claude's gap-filler idea, replaced: the CockyCam program already has the real one (Secondary text #FED2FD), so this is not needed. |
| Almost-purple blue | `#5747FF` | 3.6:1 | 5.4:1 | blue | Only 11 degrees from the primary: reads as a lighter purple. |
| Cobalt | `#0047AB` | 2.4:1 | 8.1:1 | blue | Ruled out: murky on the dark background. |
| Golden red-orange | `#FF550D` | 6.3:1 | 3.1:1 | orange | Shown while exploring reds. No red is wanted outside the Recording sign. |
| Rose red | `#FF2E74` | 5.7:1 | 3.4:1 | pink | Shown while exploring reds. Only 20 degrees from the lobe pink. |
| Muted rose | `#DB5879` | 5.5:1 | 3.5:1 | pink | Shown while exploring reds. |

## The purples, darkest to lightest

Purple is the main color. The color wheel shows hue and vividness but not lightness, so the steps of one purple are listed here by band.

**Dark violets: backgrounds, panels and lines.** The surfaces the apps are built on. Each step is a hair lighter than the one before.

| Color | Hex | Status | What it is for |
|---|---|---|---|
| Background | `#0D011E` | Approved | The dark violet-black behind everything. Sampled from the CockyCam iOS logo. |
| Program window background | `#0E0121` | Approved | The window color in the running CockyCam program. One step from the logo background #0D011E (Background, above). The program uses this one: pick one when the apps are unified. |
| Layer | `#14012A` | Approved | The surface one step up from the window color. |
| Pressed | `#15012B` | Approved | The pressed state of a surface. Almost the same as Layer. |
| Card | `#1A0132` | Approved | Cards and panels. |
| Hover | `#1E0538` | Approved | The hover state of a surface. |
| Divider line | `#260153` | Approved | Lines that divide one area from another. |
| Subtle outline | `#2E0160` | Approved | Outlines that should barely show. |

**The main purple and its steps.** The primary and the darker and lighter steps the CockyCam program uses for pressed and hover.

| Color | Hex | Status | What it is for |
|---|---|---|---|
| Accent, pressed step | `#2D02B0` | Approved | A darker step of the main purple, for the pressed state. |
| Accent, middle step | `#4202EB` | Approved | A near-twin of the primary in the program's list (its accent 2). No job is named for it. Sits on top of the primary on the wheel: only its lightness differs. |
| Primary purple | `#4501FC` | Approved | Main brand and accent color: buttons, fills, active states, key shapes. Lower part of the Cocky letters. Never text on the dark background; on dark give it a lighter rim, glow or label. |
| Accent, hover step | `#5B02FB` | Approved | A lighter step of the main purple, for the hover state. |

**Light purples and tints.** Glows, labels, status colors and the quieter text colors. The lightest step is nearly white.

| Color | Hex | Status | What it is for |
|---|---|---|---|
| Live status | `#B940FB` | Approved | The Live status. |
| Accent glow | `#D764FB` | Approved | The lighter rim, glow or label that goes on primary-colored things on dark (the program's accent text color). Rule 13 asks for exactly this; Cam light #D477FD is its close neighbour. |
| Upper letters orchid | `#F25EFB` | Approved | Top of the Cocky letters, which fade down into the primary purple. Rim highlight on the very top edge is #FC86FA. |
| Cam light | `#D477FD` | Approved | The light color on the word Cam. Rim highlight is #F8ACFA. |
| Info status | `#FD91FC` | Approved | The Info status. |
| Secondary text | `#FED2FD` | Approved | Quieter text. A pale lilac. |

## Coverage by hue family

| Family | Approved | Waiting | Status |
|---|---|---|---|
| purple | `#4501FC`, `#D477FD`, `#2D02B0`, `#4202EB`, `#5B02FB`, `#D764FB`, `#B940FB` | none | Covered |
| magenta | `#F25EFB`, `#FB07CB`, `#FB04BE`, `#B859A0`, `#FD91FC`, `#970383` | none | Covered |
| pink | `#FB05A7`, `#FC0A73`, `#FC20B3`, `#DB8FC3` | none | Covered |
| red | `#DC143C`, `#FF1900`, `#FF3300`, `#F4A79D` | none | Covered |
| orange | `#FF8A00` | none | Covered |
| yellow | `#FFB800` | `#FFE600` | Covered |
| yellow-green | `#BAFE03` | none | Covered |
| green | `#49796B`, `#2AFF00`, `#04FA58` | `#00FF7F`, `#00882D` | Covered |
| aqua | none | `#00E5CF` | Only proposed: needs a yes |
| cyan | none | `#00BFFF` | Only shown, not picked |
| blue | `#4766FF` | `#0095FF`, `#006AFF`, `#2681FF`, `#265CFF` | Covered |
| neutral | `#0D011E`, `#FEF9F9`, `#020004`, `#0E0121`, `#14012A`, `#15012B`, `#1A0132`, `#1E0538`, `#260153`, `#2E0160`, `#FED2FD`, `#FEE2F5`, `#FEFCFE` | none | Covered |

## License

MIT. See `LICENSE`. The CockyCam mascot image (`assets/cocky.png`, also embedded in `palette.html`) is brand artwork and is not covered by that license.

*Generated by `build_palette.py`. Edit `palette.json`, not this file.*
