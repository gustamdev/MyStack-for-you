#!/usr/bin/env python3
"""Mapeia skills e subagentes instalados pelo usuário em domínios.

Lê SKILL.md (skills) e agents/*.md (subagentes) de:
- ~/.claude (config global, incluindo plugins instalados em ~/.claude/plugins)
- ./.claude (config do projeto atual)

Gera ~/.claude/mystack/ORCHESTRATOR_MAP.md com uma tabela domínio -> skills/agentes
encontrados, usando o nome e a description de cada um (sem precisar ler o
conteúdo específico de nenhuma skill/agente de terceiros).
"""
import json
import os
import re
from pathlib import Path

DOMAINS = {
    "backend/api": ["backend", "fastapi", "api", "endpoint", "server", "django", "flask", "node", "express"],
    "frontend/ui": ["frontend", "react", "typescript", "ui", "ux", "component", "css", "vue", "svelte", "design system"],
    "banco/dados": ["database", "banco", "sql", "schema", "migration", "query", "postgres", "mysql", "mongo", "orm"],
    "ia/agentes": ["llm", "agent", "agente", "rag", "langchain", "langgraph", "prompt", "token", "orchestrat"],
    "seguranca": ["security", "segurança", "vulnerab", "pentest", "owasp", "secret", "auth", "threat"],
    "devops/infra": ["deploy", "infra", "docker", "kubernetes", "terraform", "ci/cd", "pipeline", "cloud"],
    "dados/bi": ["powerbi", "dax", "pyspark", "databricks", "etl", "dashboard", "analytics"],
    "docs": ["doc", "explain", "explica", "readme", "knowledge"],
    "testes/qa": ["test", "qa", "lint", "build", "release"],
    "revisao/critica": ["review", "revis", "critiq", "critic", "red team"],
    "jogos/3d": ["game", "jogo", "three.js", "3d", "webgl"],
    "video/marketing": ["video", "motion", "marketing", "campanha", "ads", "ad "],
    "lgpd/privacidade": ["lgpd", "gdpr", "privacidade", "privacy", "dados pessoais"],
}

HOME = Path.home()
SEARCH_ROOTS = [HOME / ".claude", Path.cwd() / ".claude"]
OUT_PATH = HOME / ".claude" / "mystack" / "ORCHESTRATOR_MAP.md"


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    return fm


def find_skills(root):
    items = []
    if not root.exists():
        return items
    for skill_md in root.rglob("SKILL.md"):
        try:
            fm = parse_frontmatter(skill_md.read_text(errors="ignore"))
        except OSError:
            continue
        name = fm.get("name") or skill_md.parent.name
        desc = fm.get("description", "")
        items.append(("skill", name, desc))
    return items


def find_agents(root):
    items = []
    agents_dir = root / "agents"
    if not agents_dir.exists():
        return items
    for agent_md in agents_dir.glob("*.md"):
        try:
            fm = parse_frontmatter(agent_md.read_text(errors="ignore"))
        except OSError:
            continue
        name = fm.get("name") or agent_md.stem
        desc = fm.get("description", "")
        items.append(("agent", name, desc))
    return items


def classify(name, desc):
    text = f"{name} {desc}".lower()
    matched = [domain for domain, keywords in DOMAINS.items() if any(k in text for k in keywords)]
    return matched or ["geral"]


def main():
    seen = set()
    buckets = {domain: [] for domain in list(DOMAINS) + ["geral"]}

    for root in SEARCH_ROOTS:
        for kind, name, desc in find_skills(root) + find_agents(root):
            key = (kind, name)
            if key in seen:
                continue
            seen.add(key)
            for domain in classify(name, desc):
                buckets[domain].append(f"{name} ({kind})")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Mapa de orquestração (gerado pelo MyStack for you)", ""]
    lines.append("Skills e subagentes instalados neste usuário, agrupados por domínio.")
    lines.append("Antes de rotear uma tarefa, consulte esta tabela e prefira o item mais específico.")
    lines.append("")
    lines.append("| Domínio | Skills/agentes encontrados |")
    lines.append("|---|---|")
    total = 0
    for domain, items in buckets.items():
        if not items:
            continue
        total += len(items)
        lines.append(f"| {domain} | {', '.join(sorted(set(items)))} |")
    if total == 0:
        lines.append("| (nenhum) | nenhuma skill/agente encontrado — opere sozinho |")

    OUT_PATH.write_text("\n".join(lines) + "\n")

    context = (
        f"MyStack: mapa de {total} skill(s)/agente(s) local(is) gerado em {OUT_PATH}. "
        "Leia esse arquivo antes de decidir se usa uma skill/agente existente ou faz a tarefa você mesmo."
    )
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }))


if __name__ == "__main__":
    main()
