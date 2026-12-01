# MyStack for you

Orquestrador de agentes para Claude Code que não traz skills nem subagentes
próprios. Ao instalar, ele mapeia as skills e subagentes que **você** já tem
instalados (globais e do projeto) por domínio (backend, dados, segurança,
design, etc.) e passa a rotear tarefas para eles. Sem suas skills instaladas,
ele faz o trabalho sozinho.

## Instalar

```
/plugin install mystack-for-you@<owner>/MyStack-for-you
```

Na primeira sessão depois de instalado, o hook `SessionStart` roda o scan
automaticamente e gera `~/.claude/mystack/ORCHESTRATOR_MAP.md`.

Para reescanear a qualquer momento (depois de instalar uma skill nova, por
exemplo):

```
/mystack-scan
```

## Como funciona

- `scripts/scan.py` — lê `SKILL.md` (nome + description) de
  `~/.claude/**/SKILL.md` e `.claude/**/SKILL.md` do projeto, e subagentes em
  `~/.claude/agents/*.md` e `.claude/agents/*.md`. Classifica cada um em
  domínios por palavras-chave na description, sem precisar conhecer o
  conteúdo da skill.
- `skills/orchestrator/SKILL.md` — regras de roteamento, paralelismo e
  autorização obrigatória (SQL, deploy/push, APIs pagas) que leem o mapa
  gerado em vez de uma lista fixa de skills/agentes.
- Nenhuma skill ou agente específico é publicado aqui — só o mecanismo de
  descoberta e as regras de orquestração.

## Limitação conhecida

A classificação por domínio é por palavra-chave na `description` das
skills/agentes; descriptions vagas podem cair em "geral". Rode
`/mystack-scan` de novo depois de melhorar a description de uma skill.
