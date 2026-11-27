#!/usr/bin/env python3
"""
Gera os PDFs de docs/ e do README (renderiza os diagramas Mermaid em PNG).

Requisitos: pandoc, wkhtmltopdf e @mermaid-js/mermaid-cli (mmdc) com um Chrome.
    npm i @mermaid-js/mermaid-cli
    python scripts/gerar_pdfs.py --mmdc ./node_modules/.bin/mmdc --chrome /usr/bin/google-chrome
"""

import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[1]
CSS = """
body{font-family:'DejaVu Sans',Arial,sans-serif;font-size:11px;line-height:1.5;color:#1f2933;margin:0 8px}
h1{font-size:22px;border-bottom:2px solid #0891B2;padding-bottom:4px;color:#0b5c70}
h2{font-size:16px;color:#0b5c70;margin-top:22px;border-bottom:1px solid #d9e2ec;padding-bottom:2px}
h3{font-size:13px;color:#0b5c70}
table{border-collapse:collapse;width:100%;margin:8px 0;page-break-inside:auto}
tr{page-break-inside:avoid}
th,td{border:1px solid #cbd2d9;padding:4px 6px;vertical-align:top;text-align:left}
th{background:#e6f6fa}
code{font-family:'DejaVu Sans Mono',monospace;font-size:10px;background:#f1f5f9;padding:0 2px}
pre{background:#f1f5f9;padding:8px;border-radius:4px;white-space:pre-wrap;font-size:9.5px}
pre code{background:none}
blockquote{border-left:4px solid #0891B2;margin:8px 0;padding:2px 10px;background:#f0fafc;color:#334e68}
img{max-width:100%}
a{color:#0b6e99}
"""


def renderizar_mermaid(codigo, destino_png, mmdc, chrome):
    with tempfile.TemporaryDirectory() as tmp:
        entrada = pathlib.Path(tmp) / "d.mmd"
        entrada.write_text(codigo, encoding="utf-8")
        cfg = pathlib.Path(tmp) / "pp.json"
        cfg.write_text(json.dumps({"executablePath": chrome, "args": ["--no-sandbox", "--disable-gpu"]}))
        subprocess.run([mmdc, "-p", str(cfg), "-i", str(entrada), "-o", str(destino_png),
                        "-b", "white", "-s", "2"], check=True, capture_output=True)


def converter(md_path, saida_pdf, mmdc, chrome, pasta_img):
    texto = md_path.read_text(encoding="utf-8")

    def troca(m):
        codigo = m.group(1)
        nome = f"diag-{hashlib.md5(codigo.encode()).hexdigest()[:8]}.png"
        png = pasta_img / nome
        if not png.exists():
            renderizar_mermaid(codigo, png, mmdc, chrome)
        return f"\n![]({png})\n"

    texto = re.sub(r"```mermaid\n(.*?)```", troca, texto, flags=re.S)
    texto = texto.replace("](docs/", "](").replace("](../", "](")  # links relativos viram texto no PDF

    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "estilo.css").write_text(CSS)
        html = tmp / "doc.html"
        subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "-s", "--metadata", f"title={md_path.stem}",
                        "-c", str(tmp / "estilo.css"), "-o", str(html), "-"],
                       input=texto.encode(), check=True)
        # remove o <h1 class=title> duplicado que o pandoc insere
        h = html.read_text(encoding="utf-8")
        h = re.sub(r'<header id="title-block-header">.*?</header>', "", h, flags=re.S)
        html.write_text(h, encoding="utf-8")
        subprocess.run(["wkhtmltopdf", "--quiet", "--enable-local-file-access", "--page-size", "A4",
                        "-T", "16mm", "-B", "16mm", "-L", "14mm", "-R", "14mm",
                        "--footer-center", "[page]/[topage]", "--footer-font-size", "7",
                        str(html), str(saida_pdf)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mmdc", default="mmdc")
    ap.add_argument("--chrome", default="/usr/bin/google-chrome")
    args = ap.parse_args()

    pdf_dir = RAIZ / "docs" / "pdf"
    img_dir = RAIZ / "docs" / "img"
    pdf_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)

    fontes = [RAIZ / "README.md"] + sorted((RAIZ / "docs").glob("*.md")) + [
        RAIZ / "dados" / "beneficiarios-ficticios.md", RAIZ / "fluxos-connect" / "README.md"]
    for md in fontes:
        nome = "00-README" if md.name == "README.md" and md.parent == RAIZ else (
            "fluxos-connect-como-importar" if md.parent.name == "fluxos-connect" else md.stem)
        saida = pdf_dir / f"{nome}.pdf"
        converter(md, saida, args.mmdc, args.chrome, img_dir)
        print("ok", saida.relative_to(RAIZ))


if __name__ == "__main__":
    main()
