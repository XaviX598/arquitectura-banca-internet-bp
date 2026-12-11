"""Renderiza los diagramas Mermaid (diagrams/src/*.mmd) a PNG/SVG y genera el PDF final.

Uso:  python build/build.py            -> diagramas + PDF
      python build/build.py diagrams   -> solo diagramas
      python build/build.py pdf        -> solo PDF
Requiere: pip install playwright  (usa el Chrome instalado: channel="chrome")
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "diagrams" / "src"
OUT = ROOT / "diagrams" / "png"
MERMAID = ROOT / "tools" / "mermaid.min.js"
DOC = ROOT / "docs" / "src" / "documento.html"
PDF = ROOT / "docs" / "Arquitectura-Banca-Internet-BP.pdf"

MERMAID_CONFIG = {
    "startOnLoad": False,
    "securityLevel": "loose",
    "theme": "base",
    "themeVariables": {
        "fontFamily": "Segoe UI, Arial, sans-serif",
        "fontSize": "14px",
        "primaryColor": "#e8f1fb",
        "primaryBorderColor": "#1168bd",
        "lineColor": "#555b66",
        "edgeLabelBackground": "#ffffff",
        "clusterBkg": "#fbfcfe",
        "clusterBorder": "#1168bd",
        "actorBkg": "#08427b",
        "actorTextColor": "#ffffff",
        "actorBorder": "#052e56",
        "signalColor": "#333333",
        "noteBkgColor": "#fff8e1",
        "noteBorderColor": "#f0b400",
    },
    "flowchart": {"htmlLabels": True, "curve": "basis", "nodeSpacing": 45, "rankSpacing": 70, "padding": 12, "wrappingWidth": 260},
    "sequence": {"useMaxWidth": False, "wrap": True, "width": 190, "actorMargin": 60, "messageFontSize": 13, "noteFontSize": 13},
    "themeCSS": ".messageText, .labelText, .loopText { paint-order: stroke; stroke: #ffffff; stroke-width: 4px; stroke-linejoin: round; }",
}


def render_diagrams(browser):
    page = browser.new_page(device_scale_factor=2, viewport={"width": 2400, "height": 1600})
    page.set_content("<html><body style='margin:0;background:#fff'><div id='c' style='display:inline-block;padding:16px;background:#fff'></div></body></html>")
    page.add_script_tag(path=str(MERMAID))
    page.evaluate(f"mermaid.initialize({json.dumps(MERMAID_CONFIG)})")
    for src in sorted(SRC.glob("*.mmd")):
        code = src.read_text(encoding="utf-8")
        try:
            svg = page.evaluate(
                "async (code) => { const {svg} = await mermaid.render('d' + Date.now(), code);"
                " document.getElementById('c').innerHTML = svg; return svg; }",
                code,
            )
        except Exception as e:  # el error de sintaxis de Mermaid debe romper el build
            sys.exit(f"ERROR en {src.name}: {e}")
        # Mermaid fija max-width al ancho del viewport; lo quitamos para tamaño natural.
        page.evaluate(
            "() => { const s = document.querySelector('#c svg'); const vb = s.viewBox.baseVal;"
            " s.style.maxWidth = 'none'; s.setAttribute('width', vb.width); s.setAttribute('height', vb.height); }"
        )
        (OUT / f"{src.stem}.svg").write_text(svg, encoding="utf-8")
        page.locator("#c").screenshot(path=str(OUT / f"{src.stem}.png"))
        print("ok", src.name)
    # Diagramas dibujados a mano (SVG con coordenadas fijas): solo rasterizar.
    for src in sorted(SRC.glob("*.svg")):
        page.evaluate("(svg) => { document.getElementById('c').innerHTML = svg; }", src.read_text(encoding="utf-8"))
        (OUT / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        page.locator("#c").screenshot(path=str(OUT / f"{src.stem}.png"))
        print("ok", src.name)
    page.close()


def render_pdf(browser):
    page = browser.new_page()
    page.goto(DOC.as_uri(), wait_until="networkidle")
    footer = (
        "<div style='font-size:8px;width:100%;padding:0 14mm;color:#6b7280;display:flex;justify-content:space-between'>"
        "<span>BP · Arquitectura de Banca por Internet</span>"
        "<span>Página <span class='pageNumber'></span> de <span class='totalPages'></span></span></div>"
    )
    page.pdf(
        path=str(PDF), format="A4", print_background=True, display_header_footer=True,
        header_template="<div></div>", footer_template=footer,
        margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"},
    )
    page.close()
    print("ok", PDF.name)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        if what in ("all", "diagrams"):
            render_diagrams(browser)
        if what in ("all", "pdf"):
            render_pdf(browser)
        browser.close()
