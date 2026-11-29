# Scout: picture-tile icon set

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
Icons for picture tiles (tap-only path) and global controls. MIT/ISC/Apache, self-hosted SVG (no CDN), tree-shakeable in React, readable at 48px+ for elderly users.

## Candidates

| Name | Link | Licence | Last release | Size/platform | Coverage | Risks |
|---|---|---|---|---|---|---|
| **lucide-react** | https://lucide.dev · npm | ISC (npm metadata) | 1.83.0, 2026-11-28 | tree-shaken, ~1 KB/icon | 2,453 icons; covers most needs (list below) | No elderly-person or gas-cylinder icon. |
| @tabler/icons-react | https://tabler.io/icons · npm | MIT (LICENSE file seen) | 3.53.0, 2026-11-24 | tree-shaken | 5,509 outline icons; has `old`, `gas-station`, `building-bank`, `seedling`, `grain`, `wheelchair` | Slightly different stroke style from Lucide (both 24px, 2px stroke, so they mix acceptably). |
| Google Material Symbols | fonts.google.com/icons | Apache-2.0 | — | font or SVG | Has `elderly`, `propane_tank`, `agriculture` (unverified exact names) | Font-based by default; mixing styles. |

Checked against the actual icon file lists in the npm tarballs (`lucide-static@1.83.0`, `@tabler/icons@3.53.0`).

## Coverage (exact names, lucide-react component = PascalCase)

| Need | Lucide | Gap fill (Tabler) |
|---|---|---|
| Elderly person | none (closest `person-standing`, `accessibility`) | **`old`** (person with cane) → `IconOld` |
| Gas cylinder / flame | `flame` (no LPG cylinder; `cylinder` is a geometric shape) | `flame`; no true LPG cylinder in either; use `flame` + label |
| Farmer / wheat | `wheat`, `sprout`, `tractor` | `seedling`, `grain` |
| Bank | `landmark` (classical-columns bank building) | `building-bank` |
| ID card (Aadhaar) | `id-card`, `contact` | `id` |
| Passbook | `book-open`, `notebook-text` | — |
| Phone | `smartphone`, `phone` | — |
| Stamp | `stamp` | — |
| Map / land | `map`, `map-pin`, `land-plot` | — |
| Form | `file-text`, `clipboard-list`, `form` | — |
| Mic | `mic`, `mic-off` | — |
| Speaker | `volume-2`, `volume-x` | — |
| Repeat | `repeat`, `rotate-ccw` | — |
| Back | `arrow-left`, `chevron-left`, `undo-2` | — |
| Home | `house` (`home` exists as alias) | — |
| Extras | `fingerprint`, `scan-face`, `indian-rupee`, `wallet`, `hand-coins`, `printer`, `qr-code`, `graduation-cap` (scholarship), `circle-help`, `badge-check`, `user-x` (marked dead) | `wheelchair` (disability pension), `woman` (widow pension tile) |

## Recommendation
**lucide-react** for everything, plus **@tabler/icons-react** for the gaps (`old`, `building-bank` optional, `woman`, `wheelchair`). Both tree-shake; total cost is only the icons used.

Install (frontend owner): `npm i lucide-react@1.83.0 @tabler/icons-react@3.53.0`

```tsx
import { Wheat, Landmark, IdCard, Mic } from "lucide-react";
import { IconOld } from "@tabler/icons-react";
const TILE_ICONS = { old_age_pension: IconOld, pm_kisan: Wheat, bank: Landmark, aadhaar: IdCard } as const;
<Icon size={56} strokeWidth={2} aria-hidden />   // label text comes from i18n
```
Keep the icon-key → component map in one file; the server sends tile keys, not icon names. For LPG, an illustrated cylinder would read better for elderly users than a flame; consider one custom SVG (ours) if user testing shows confusion.

How to test: a storybook-free "tiles" Playwright screenshot at 360×800; check each tile key in the server contract resolves to an icon (unit test, fails on missing key).

## Rejected
- Material Symbols: Apache OK, but font-based default and different visual style; only needed if Tabler fails.
- Icon CDNs / iconify runtime fetch: violates self-hosting.

## Request for fetcher
None (icons come from npm at build). If the fetcher already downloaded raw SVGs, record Lucide ISC + Tabler MIT licence text in assets/MANIFEST.md.
