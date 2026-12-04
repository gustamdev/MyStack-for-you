"""Gera o deck final (offline): troca cada 'assets/<arquivo>' de imagem/fonte do fonte por data URI.

assets/audio/** fica de fora de propósito: a narração por slide (um mp3 por
slide) é grande demais pra inlinear e precisa ficar ao lado do HTML (local
ou no deploy) como arquivo externo.

Uso: python3 build.py [fonte.html] [saida.html]
Padrão: deck.src.html -> deck.html (ou o nome que o projeto usar).
"""
import base64
import pathlib
import re
import sys

ROOT = pathlib.Path.cwd()
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
        ".svg": "image/svg+xml", ".woff2": "font/woff2"}

src_name = sys.argv[1] if len(sys.argv) > 1 else "deck.src.html"
out_name = sys.argv[2] if len(sys.argv) > 2 else "deck.html"


def inline(match: re.Match) -> str:
    path = ROOT / match.group(1)
    if not path.is_file():
        raise SystemExit(f"asset ausente: {path}")
    return f"data:{MIME[path.suffix.lower()]};base64,{base64.b64encode(path.read_bytes()).decode()}"


src = (ROOT / src_name).read_text(encoding="utf-8")

# cada slide precisa ter <div> balanceados; um </div> sobrando joga os slides seguintes para fora do palco
for m in re.finditer(r'<section class="slide[^>]*>.*?</section>', src, re.S):
    assert len(re.findall(r'<div\b', m.group(0))) == len(re.findall(r'</div>', m.group(0))), "div desbalanceado em: " + m.group(0)[:120]
out = re.sub(r"(assets/[\w.-]+\.(?:png|jpe?g|webp|svg|woff2))", inline, src)
leftover = re.sub(r"assets/audio/\S+", "", out)  # audio fica externo de propósito
assert "assets/" not in leftover, "sobrou referência externa a assets/ (fora de assets/audio/)"
(ROOT / out_name).write_text(out, encoding="utf-8")
print(f"ok: {out_name} {len(out) // 1024} KB")
