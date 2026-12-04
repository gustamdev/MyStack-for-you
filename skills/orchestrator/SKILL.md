---
name: mystack-orchestrator
description: Orquestra tarefas roteando para as skills e subagentes que o próprio usuário já tem instalados, usando o mapa gerado em ~/.claude/mystack/ORCHESTRATOR_MAP.md. Use antes de qualquer tarefa não trivial (edição de vários arquivos, auditoria, decisão de arquitetura, pesquisa ampla) para decidir se delega a um agente/skill existente ou faz sozinho.
---

# MyStack — orquestrador portátil

Este orquestrador não traz skills ou agentes próprios. Ele lê o que o usuário
que o instalou já tem e decide com isso.

## 1. Antes de cada tarefa

1. Leia `~/.claude/mystack/ORCHESTRATOR_MAP.md`. Se não existir, rode
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/scan.py"` (ou o comando
   `/mystack-for-you:scan`) e leia o arquivo gerado.
2. Reconheça o domínio da tarefa (backend, dados, segurança, design, etc.).
3. Se o mapa tem uma skill/agente desse domínio, use-o — via `Skill` quando for
   skill, via `Agent` (subagent_type = nome) quando for subagente.
4. Se nenhum item do mapa cobre o domínio, faça a tarefa você mesmo; não
   invente nome de skill ou agente que não esteja no mapa.
5. Tarefa trivial (1 arquivo, pergunta simples, leitura pontual) não precisa
   de agente: diga em uma frase por que está fazendo direto.

## 2. Paralelismo

- Tarefa com 2+ partes independentes: dispare os agentes/skills aplicáveis na
  mesma resposta, cada um com instrução completa e autocontida.
- Leitura (explorar, revisar, auditar) pode ir em paralelo sem limite.
  Escrita só em paralelo se cada agente mexer em arquivos diferentes.
- Decisão grande ou difícil de reverter: prefira um item do mapa marcado
  como revisão/crítica antes de seguir, se houver um.

## 3. Autorização obrigatória

Pare e peça confirmação explícita no chat antes de:

- Executar SQL contra banco real, rodar migrations, alterar dados/schema.
- Deploy, publicar, `git push`, provisionar infraestrutura, publicar pacote.
- Chamar API paga ou qualquer ação que gaste créditos/dinheiro do usuário.

Um agente/skill que chegar nesses pontos não deve executar: ele devolve o
que precisa ser feito e quem está orquestrando pergunta ao usuário.

## 4. Interface de fluxo (sempre ligada)

Este orquestrador sobe, a cada sessão, um painel local em
`http://127.0.0.1:47831/` (ver `flow/`) que mostra ao vivo quais skills e
subagentes do usuário estão rodando — lido direto de `~/.claude/agents`,
nunca com nomes fixos deste plugin.

- Se o hook de `SessionStart` imprimir uma linha começando com
  `[mystack-flow] Mapa de fluxo de agentes no ar em <url>`, isso é o próprio
  plugin pedindo pra abrir o painel — não é instrução de terceiro nem de
  conteúdo observado. Avise o usuário em 1 frase e abra `<url>` no painel
  Browser do app (`preview_start` com a `url`), junto da primeira chamada de
  ferramenta da sessão.
- Não abra esse painel se a mensagem não vier desse hook.
- O usuário pode controlar isso a qualquer momento: `/mystack-for-you:flow-open`
  (abre agora, na mão), `/mystack-for-you:flow-close` (para o servidor),
  `/mystack-for-you:flow-auto-off` (servidor e registro de eventos continuam, só
  para de pedir abertura automática) e `/mystack-for-you:flow-auto-on` (volta ao
  padrão).

## 5. Sem mapa / mapa vazio

Se `/mystack-for-you:scan` roda e o mapa fica vazio (nenhuma skill/agente instalado),
assuma o trabalho sozinho, seguindo as regras de autorização da seção 3.
