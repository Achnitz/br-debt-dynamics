"""Build docs/paper.pdf from docs/paper.md (A4, KaTeX math, figures kept with captions).

Usage:
    pip install -e ".[paper]" && playwright install chromium
    python scripts/build_paper.py
"""

import re, sys, pathlib, markdown
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "paper.md"
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "paper.pdf"
md = src.read_text(encoding="utf-8")
md = re.sub(r"^.*\[versão em PDF\]\(paper\.pdf\)\s*$", lambda m: m.group(0).replace(" · [versão em PDF](paper.pdf)", ""), md, flags=re.M)
math = []
def keep(m):
    math.append(m.group(0)); return f"@@MATH{len(math)-1}@@"
md = md.replace(r"R\$", "R&#36;")
md = re.sub(r"\$\$.*?\$\$", keep, md, flags=re.S)
md = re.sub(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$", keep, md)
html = markdown.markdown(md, extensions=["tables", "sane_lists"])
html = re.sub(r"<p><strong>(Figura \d+ – .*?)</strong></p>\s*(<p><img .*?</p>)\s*(<p><em>.*?</em></p>)",
              r'<figure><p class="ft"><strong>\1</strong></p>\2\3</figure>', html, flags=re.S)
nfig = html.count("<figure>")
for k, m in enumerate(math):
    html = html.replace(f"@@MATH{k}@@", m.replace("<", "&lt;"))
base = src.parent.resolve().as_uri() + "/"
page = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><base href="{base}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
 onload="renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'$',right:'$',display:false}}]}});document.body.dataset.ready=1"></script>
<style>
@page {{ size: A4; margin: 22mm 20mm 20mm 20mm; }}
body {{ font-family: Georgia, 'Times New Roman', serif; font-size: 11pt; line-height: 1.5; color: #191919; text-align: justify; hyphens: auto; }}
h1 {{ font-size: 20pt; line-height: 1.2; text-align: left; margin: 0 0 4pt; }}
h1 + p em {{ font-size: 12pt; color: #444; }}
h2 {{ font-size: 14pt; margin: 18pt 0 6pt; page-break-after: avoid; }}
h3 {{ font-size: 12pt; margin: 12pt 0 4pt; page-break-after: avoid; }}
p {{ margin: 0 0 7pt; }}
hr {{ border: 0; border-top: 1px solid #ccc; margin: 10pt 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 10pt; text-align: left; page-break-inside: avoid; }}
th, td {{ border-bottom: 1px solid #ddd; padding: 3pt 5pt; vertical-align: top; }}
th {{ border-bottom: 1.5px solid #666; }}
img {{ width: 100%; display: block; margin: 4pt 0 2pt; }}
p:has(> img) {{ page-break-inside: avoid; }}
.katex-display {{ margin: 8pt 0; }}
figure {{ margin: 10pt 0 12pt; page-break-inside: avoid; break-inside: avoid; }}
figure .ft {{ margin-bottom: 2pt; text-align: left; }}
figure p:last-child {{ font-size: 9.5pt; }}
a {{ color: #1757ac; text-decoration: none; }}
li {{ margin-bottom: 4pt; }}
</style></head><body>{html}</body></html>"""
tmp = src.parent / "_paper_build.html"; tmp.write_text(page, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto(tmp.as_uri(), wait_until="networkidle"); pg.wait_for_selector("body[data-ready]", timeout=30000)
    pg.wait_for_timeout(800)
    errs = pg.evaluate("document.querySelectorAll('.katex-error').length")
    pg.pdf(path=str(out), format="A4", print_background=True, display_header_footer=True,
           header_template="<span></span>",
           footer_template="<div style='font-size:8pt;color:#888;width:100%;text-align:center;font-family:Georgia'><span class='pageNumber'></span> / <span class='totalPages'></span></div>",
           margin={"top":"22mm","bottom":"20mm","left":"20mm","right":"20mm"})
    b.close()
tmp.unlink()
print("katex errors:", errs, "figures:", nfig, "->", out)
