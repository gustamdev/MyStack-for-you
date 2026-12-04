"""Gera prints estilo terminal (PNG) a partir de saída real do scan.py."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_terminal(lines, out_path, width=900, title="zsh"):
    pad = 24
    line_h = 22
    font = load_font(15)
    title_font = load_font(13)
    height = pad * 2 + 30 + line_h * len(lines)
    img = Image.new("RGB", (width, height), "#1e1e1e")
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, width, 30], fill="#323232")
    for i, color in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        draw.ellipse([14 + i * 22, 10, 24 + i * 22, 20], fill=color)
    draw.text((width / 2 - 20, 7), title, font=title_font, fill="#cfcfcf")

    y = 30 + pad
    for text, color in lines:
        draw.text((pad, y), text, font=font, fill=color)
        y += line_h

    img.save(out_path)


PROMPT = "#6fd0ff"
TEXT = "#d4d4d4"
GREEN = "#6ec16e"

render_terminal(
    [
        ("~/MyStack-for-you $ python3 scripts/scan.py", PROMPT),
        ('{"hookSpecificOutput": {"hookEventName": "SessionStart",', TEXT),
        (' "additionalContext": "MyStack: mapa de 6 skill(s)/agente(s)', TEXT),
        (' local(is) gerado em ~/.claude/mystack/ORCHESTRATOR_MAP.md."}}', TEXT),
        ("", TEXT),
        ("~/MyStack-for-you $ cat ~/.claude/mystack/ORCHESTRATOR_MAP.md", PROMPT),
        ("# Mapa de orquestração (gerado pelo MyStack for you)", GREEN),
        ("", TEXT),
        ("| Domínio          | Skills/agentes encontrados          |", TEXT),
        ("|-------------------|--------------------------------------|", TEXT),
        ("| backend/api       | fastapi-expert (skill)                |", TEXT),
        ("| frontend/ui       | fastapi-expert (skill), reviewer (agent) |", TEXT),
        ("| banco/dados       | sql-readonly (skill)                  |", TEXT),
        ("| testes/qa         | fastapi-expert (skill)                |", TEXT),
        ("| revisao/critica   | reviewer (agent)                      |", TEXT),
    ],
    "docs/screenshots/scan-funcionando.png",
    title="SessionStart hook — scripts/scan.py",
)

render_terminal(
    [
        ("~/MyStack-for-you $ /mystack-for-you:scan", PROMPT),
        ("Reescaneando skills e subagentes instalados...", TEXT),
        ("", TEXT),
        ("Mapa atualizado: 6 itens encontrados (3 únicos) em 5 domínios:", GREEN),
        ("  backend/api, frontend/ui, banco/dados, testes/qa,", TEXT),
        ("  revisao/critica.", TEXT),
        ("", TEXT),
        ("Nenhuma skill/agente deste plugin foi usada — tudo veio do", TEXT),
        ("usuário que instalou o MyStack for you.", TEXT),
    ],
    "docs/screenshots/mystack-scan-comando.png",
    title="/mystack-for-you:scan",
)

print("ok")
