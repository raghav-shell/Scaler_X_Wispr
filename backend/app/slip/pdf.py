"""HTML → PDF (WeasyPrint) → PNG (pdftoppm) with the bundled Noto fonts only.

Devanagari and Kannada shaping is done by Pango + HarfBuzz inside WeasyPrint (DECISIONS #7, #42).
The fonts are loaded through @font-face from ``backend/app/slip/fonts/``; the URL
fetcher refuses everything else (no network, no other files), so a slip can never
pull in a remote resource and never silently falls back to a system font file.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import tempfile
from pathlib import Path

SLIP_DIR = Path(__file__).resolve().parent
FONTS_DIR = SLIP_DIR / "fonts"

FONT_FILES = {
    ("Noto Sans", 400): "NotoSans-Regular.ttf",
    ("Noto Sans", 700): "NotoSans-Bold.ttf",
    ("Noto Sans Devanagari", 400): "NotoSansDevanagari-Regular.ttf",
    ("Noto Sans Devanagari", 700): "NotoSansDevanagari-Bold.ttf",
}

# Kannada (F19, DECISIONS #65/#66): only emitted for kn documents, so hi output is unchanged.
KANNADA_FONT_FILES = {
    ("Noto Sans Kannada", 400): "NotoSansKannada-Regular.ttf",
    ("Noto Sans Kannada", 700): "NotoSansKannada-Bold.ttf",
}

# The web build serves the same files at /fonts/ (frontend/public/fonts → static/fonts).
WEB_FONT_BASE = "/fonts/"


class RenderUnavailable(RuntimeError):
    """A system tool (WeasyPrint libs, pdftoppm) is missing; callers fall back to HTML."""


def font_face_css(fmt: str, lang: str = "hi") -> str:
    """@font-face rules. PDF: file URLs inside FONTS_DIR. HTML (browser): /fonts/ URLs.

    ``lang == "kn"`` adds Noto Sans Kannada; other languages get exactly the original rules.
    """
    rules = []
    files = dict(FONT_FILES)
    if lang == "kn":
        files.update(KANNADA_FONT_FILES)
    for (family, weight), name in files.items():
        if fmt == "pdf":
            src = (FONTS_DIR / name).as_uri()
        else:
            src = WEB_FONT_BASE + name
        rules.append(
            f'@font-face {{ font-family: "{family} Slip"; src: url("{src}") format("truetype"); '
            f"font-weight: {weight}; font-style: normal; }}"
        )
    return "\n".join(rules)


def _make_fetcher():
    from weasyprint.urls import URLFetcher, URLFetcherResponse

    fonts_root = FONTS_DIR.resolve()

    class FontsOnlyFetcher(URLFetcher):
        """Allow only file:// URLs that resolve inside the bundled fonts directory."""

        def fetch(self, url, headers=None):  # noqa: D401 - WeasyPrint API
            if not url.startswith("file://"):
                raise ValueError("blocked: only bundled fonts may be loaded")
            from urllib.parse import unquote, urlsplit

            path = Path(unquote(urlsplit(url).path)).resolve()
            if not path.is_relative_to(fonts_root) or not path.is_file():
                raise ValueError("blocked: outside the fonts directory")
            return URLFetcherResponse(url, path.read_bytes(), {"Content-Type": "font/ttf"})

    return FontsOnlyFetcher()


def html_to_pdf(html: str) -> bytes:
    try:
        from weasyprint import HTML
    except OSError as exc:  # pango/harfbuzz system libs missing
        raise RenderUnavailable("weasyprint system libraries missing") from exc
    return HTML(string=html, base_url=str(SLIP_DIR) + "/", url_fetcher=_make_fetcher()).write_pdf()


def pdf_to_png(pdf: bytes, dpi: int = 110, mono: bool = False) -> bytes:
    """Page 1 of the PDF as PNG via poppler's pdftoppm."""
    exe = shutil.which("pdftoppm")
    if exe is None:
        raise RenderUnavailable("pdftoppm not installed")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.pdf"
        src.write_bytes(pdf)
        out = Path(tmp) / "out"
        cmd = [exe, "-f", "1", "-l", "1", "-r", str(dpi), "-png", "-singlefile"]
        if mono:
            cmd.append("-mono")
        subprocess.run(cmd + [str(src), str(out)], check=True, capture_output=True, timeout=30)
        return (Path(tmp) / "out.png").read_bytes()


# WeasyPrint logs missing fonts / blocked URLs as warnings; tests turn them into failures.
WEASYPRINT_LOGGER = logging.getLogger("weasyprint")
