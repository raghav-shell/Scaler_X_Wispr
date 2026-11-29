"""Developer check: render a Devanagari conjunct test page with the slip pipeline.

    python -m app.slip.devcheck out.png          # writes page 1 as PNG
    python -m app.slip.devcheck - > out.png      # PNG on stdout (for docker run)
    python -m app.slip.devcheck --kn out.png     # Kannada page (F19)

Look at the PNG after every template change (docs/02 §10): conjuncts must be shaped,
not shown as a halant + separate consonant. Not user-facing; not served by the API.
"""

from __future__ import annotations

import sys

from app.slip.pdf import font_face_css, html_to_pdf, pdf_to_png

# Test words: प्रमाण, क्ष, त्र, श्र, द्ध, ज्ञ, र्‍ (reph with ZWJ), आधार, पेंशन, plus reph in कार्ड.
WORDS = ["प्रमाण", "क्ष", "त्र", "श्र", "द्ध", "ज्ञ", "र्‍", "आधार", "पेंशन", "कार्ड", "क्षेत्र", "बुद्धि"]


def test_page_html() -> str:
    cells = "".join(f'<div class="w" lang="hi">{w}</div>' for w in WORDS)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{font_face_css("pdf")}
@page {{ size: A5 portrait; margin: 10mm; }}
body {{ font-family: "Noto Sans Slip", "Noto Sans Devanagari Slip"; }}
.w {{ display: inline-block; font-size: 30pt; margin: 2mm 4mm; }}
.b {{ font-weight: 700; }}
</style></head><body>
<p>Devanagari shaping check / देवनागरी जाँच</p>
{cells}
<div class="b" lang="hi">{" ".join(WORDS)}</div>
<p lang="hi">कृपया काउंटर पर पुष्टि करें / Please confirm at the counter</p>
</body></html>"""

# Kannada (F19): words plus conjuncts ಕ್ಷ, ತ್ರ, ಶ್ರ, ದ್ಧ, ಬ್ಯಾ (subscript ya), ಪ್ರ, ರ್ಮ (repha), ZWNJ in ಕೌಂಟರ್‌ನಲ್ಲಿ.
KN_WORDS = ["ಕನ್ನಡ", "ಪಿಂಚಣಿ", "ಆಧಾರ್", "ಬ್ಯಾಂಕ್", "ಪ್ರಮಾಣಪತ್ರ", "ಕ್ಷ", "ತ್ರ", "ಶ್ರ", "ದ್ಧ",
            "ವೃದ್ಧಾಪ್ಯ", "ಕಾರ್ಮಿಕ", "ಕೌಂಟರ್‌ನಲ್ಲಿ"]


def kn_test_page_html() -> str:
    cells = "".join(f'<div class="w" lang="kn">{w}</div>' for w in KN_WORDS)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{font_face_css("pdf", "kn")}
@page {{ size: A5 portrait; margin: 10mm; }}
body {{ font-family: "Noto Sans Slip", "Noto Sans Kannada Slip", "Noto Sans Devanagari Slip"; }}
:lang(kn) {{ font-family: "Noto Sans Kannada Slip", "Noto Sans Devanagari Slip", "Noto Sans Slip"; }}
.w {{ display: inline-block; font-size: 28pt; margin: 2mm 4mm; }}
.b {{ font-weight: 700; }}
</style></head><body>
<p>Kannada shaping check / <span lang="kn">ಕನ್ನಡ ಪರಿಶೀಲನೆ</span></p>
{cells}
<div class="b" lang="kn">{" ".join(KN_WORDS)}</div>
<p lang="kn">ದಯವಿಟ್ಟು ಕೌಂಟರ್‌ನಲ್ಲಿ ದೃಢಪಡಿಸಿಕೊಳ್ಳಿ / Please confirm · पेंशन (Hindi fallback)</p>
</body></html>"""


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--kn"]
    page = kn_test_page_html() if "--kn" in argv else test_page_html()
    png = pdf_to_png(html_to_pdf(page), dpi=120)
    target = args[0] if args else "-"
    if target == "-":
        sys.stdout.buffer.write(png)
    else:
        with open(target, "wb") as fh:
            fh.write(png)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
