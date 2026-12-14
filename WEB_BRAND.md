# Stillgale Works · web system v1 (14 Dec 2026)

Built around the official logo, "Eye of the Gale". Brand kit v1 stays the source for the logo, Ink, Paper and Gale. This file adds what the web needs.

## Idea
A gale has a still point at its centre. The site is that still point: dark, quiet, exact. One moving element (the wind arcs in the hero) turns around the logo, and everything else stays still.

## Colour
| Token | Hex | Use |
|---|---|---|
| `--deep` | #0C0F14 | Page background (one step below Ink) |
| `--ink` | #12161D | Raised surfaces: status list, tables |
| `--paper` | #F3EFE6 | Headings, logo, primary button |
| `--text` | #C9CCD0 | Body text |
| `--mute` | #8A929D | Labels and secondary text |
| `--gale` | #8EC5E8 | The single accent: dots, hover, focus, live status |
| `--line` | Paper at 10% | Hairlines (22% for stronger ones) |

Rules: dark only. Gale is used for small signals, never for large fills or body text. Lantern amber is not used on the web. No gradients, glows, shadows or photos.

## Type
| Role | Font | Details |
|---|---|---|
| Display | Bricolage Grotesque 600 | Tight tracking (-0.035em on h1), line height about 1 |
| Body | Plus Jakarta Sans 400/500/600 | 17 px, line height 1.65 |
| Labels | JetBrains Mono 400/500 | 11 to 12 px, uppercase, +0.08em tracking |

All three are SIL Open Font License and are self-hosted in `src/assets/fonts/` (Latin subset). Nothing loads from other servers.

## Components
- **Header**: logo lockup, four anchor links, and the "Preview · full site soon" pill with a pulsing Gale dot. Remove the pill when the full site launches.
- **Hero**: mono label, headline ending in a Gale full stop, one sentence, one button, the email as a mono link. On the right the logo sits in the eye of the gale canvas (`gale.js`: 110 arcs, counter-clockwise like the logo, faster near the centre; a still frame when the visitor prefers reduced motion).
- **Band**: a full-width section with a hairline on top, a mono index on the left ("01 / Studio") and content on the right.
- **Rows**: a lettered list separated by hairlines (What we make).
- **Trio**: three columns with a Gale dot above each heading (Principles).
- **Status log**: a bordered list with a status, a name and a note. It is used for "what is next" and for the app list.
- **Document page**: an 820 px column, numbered h2 sections with hairlines, tables in an Ink panel.
- Buttons are Paper pills that turn Gale on hover. Corners: 999 px for pills, 14 px for panels.

## Voice
Short, plain sentences. Say what is true today. No superlatives and no buzzwords. British spelling ("centre"). "We", never a person's name.

## Never on the site
- Names of our other brands, channels, pen names or products that have not been released under the Stillgale name.
- A personal name, home address or phone number.
- Any statement about how things are produced or which tools are used.
- Third-party scripts, fonts, analytics, embeds or cookies.
