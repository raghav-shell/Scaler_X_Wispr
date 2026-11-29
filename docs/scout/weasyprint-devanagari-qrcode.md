# Scout: WeasyPrint + Noto Sans Devanagari in python:3.11-slim, and QR codes

Date: 2026-11-29 · Scout: open-source-scout · Status: decided (container smoke test still to do)

## Need and constraints
Render the bilingual A5 slip and A4 consent form to PDF with correct Devanagari conjuncts/matras (e.g. "प्रमाण", "क्ष", "द्ध", reph in "कार्ड"). Runs in `python:3.11-slim` (Debian-based), amd64+arm64, fonts bundled locally. Plus a QR code on the slip.

## Candidates

| Name | Link | Licence | Last release | Platform | Devanagari fit | Risks |
|---|---|---|---|---|---|---|
| **WeasyPrint** | https://doc.courtbouillon.org/weasyprint/stable/ · PyPI | BSD (PyPI classifier) | 70.0, 2026-09-08 | pure-py wheel + system Pango via cffi | Text shaped by Pango + HarfBuzz → correct conjuncts when the font is right | Needs Pango ≥ 1.44 (docs); large system-lib footprint (~50–80 MB, unverified). |
| ReportLab | — | BSD | — | — | Broken conjuncts without extra shaping | Ruled out by CLAUDE.md. |
| Browser `window.print()` | — | — | — | Chrome shapes correctly | Fallback only; no server PDF. |
| **qrcode** | https://github.com/lincolnloop/python-qrcode · PyPI | BSD-3-style (LICENSE text read; PyPI also lists an odd "Other/Proprietary" classifier, but the LICENSE file is BSD) | 8.2, 2025-05 | pure-py | — | Last release 2025-05 (repo pushed 2026-03): fine, stable. |
| segno | PyPI | BSD (unverified) | — | pure-py, SVG output without Pillow | — | Not checked further; qrcode is enough. |

## Recommendation
**WeasyPrint 70.0 + qrcode 8.2**, fonts via `@font-face` pointing at the bundled files.

Requirements: `weasyprint==70.0` and `qrcode==8.2` (SVG output via `qrcode.image.svg` needs no Pillow; WeasyPrint already pulls Pillow anyway).

Dockerfile (Debian, wheels path, from the WeasyPrint docs):
```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
      libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fontconfig \
      ffmpeg poppler-utils \
    && rm -rf /var/lib/apt/lists/*
COPY assets/fonts/ /usr/share/fonts/truetype/noto/
RUN fc-cache -f
```
(`poppler-utils` only if we keep `pdftoppm` for PNG; `fontconfig` for `fc-cache`.)

Template CSS:
```css
@font-face { font-family: "NotoDeva"; src: url("fonts/NotoSansDevanagari-Regular.ttf"); }
@font-face { font-family: "NotoDeva"; src: url("fonts/NotoSansDevanagari-Bold.ttf"); font-weight: 700; }
body { font-family: "NotoDeva", "Noto Sans", sans-serif; }
```
```python
HTML(string=html, base_url=str(TEMPLATES_DIR)).write_pdf(target)   # base_url makes font URLs resolve
img = qrcode.make(payload, image_factory=qrcode.image.svg.SvgPathImage)  # embed SVG inline
```
Known issues to watch:
- Use the **static TTF** files (Regular/Bold), not the variable font, to avoid weight issues (unverified for v70; static is the safe choice).
- Never rely on system fallback fonts: if Noto isn't found, Devanagari renders as boxes. Add a test that fails when the PDF lacks the Noto font name.
- QR payload: only the slip reference ID / cause code, never personal data.

How to test (documents-engineer + qa): render a fixture slip containing "प्रमाण पत्र, क्षेत्र, बुद्धि, कार्ड, आधार सीडिंग" in the built container; `pdffonts` must list NotoSansDevanagari; convert page 1 with `pdftoppm` and eyeball once, then keep as a golden PNG at low resolution. **I could not run this in Docker (daemon unavailable in my session): shaping inside python:3.11-slim is unverified — build early as docs/05 already plans.**

## Rejected
- ReportLab: wrong Hindi shaping.
- Pinning an older WeasyPrint (52.5) for old Pango: not needed, current Debian ships Pango well above 1.44 (unverified exact version in the image).

## Request for fetcher
Noto Sans Devanagari (static Regular + Bold, OFL) and Noto Sans (Regular + Bold, OFL) from Google Fonts / notofonts GitHub into `assets/fonts/` (already in progress per main session); record OFL text in assets/MANIFEST.md.
