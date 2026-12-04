# Brief: MyStack for you · 12 min (10 min 30 s planejados + folga)

Palavras-chave por slide, para não esquecer nada nem perder o fio. A fala é sua.
Entre colchetes está o tempo acumulado ao fim do slide.

**Fio da história:** arsenal espalhado → lê o seu → mapa → decide → painel ao vivo → privacidade → pequeno → limites → instalar.

---

**1 · Capa** · 20 s [0:20]
- plugin de Claude Code · **v1.1.1**
- ideia: usa o que você já instalou, não traz o dele
- roteiro: problema · como decide · painel · números · limites

**2 · Problema** · 45 s [1:05]
- skills e agentes espalhados: global · plugins · projeto
- orquestrador pronto = lista do autor
- seu arsenal fica de fora
- caminhos no slide = os que o scan.py lê de verdade

**3 · Solução** · 45 s [1:50]
- 3 verbos: escaneia · roteia · mostra
- só nome + descrição (frontmatter); corpo descartado
- terminal: saída do scan.py → ORCHESTRATOR_MAP.md
- ⚠ itens do terminal são **exemplo** (fastapi-expert, sql-readonly, reviewer)

**4 · Orquestrador** · 1 min 15 s [3:05]
- ⚠ deixar a animação rodar ~8 s antes de falar do 3º card
- scan.py: 4 caminhos → classify() → domínio
- mapa: domínio → itens do usuário · regenera com /mystack-for-you:scan
- skill decide: lê mapa → domínio → Agent(reviewer)
- nada no domínio → faz sozinho, **nunca inventa nome**
- tarefa "Revise este PR" = exemplo

**5 · Domínios** · 50 s [3:55]
- **13 domínios + geral** = **14** grupos
- regra: palavra-chave, sem modelo
- item pode cair em mais de um
- idempotente: instalou skill nova → reescaneia

**6 · Painel · Em uso** · 1 min 15 s [5:10]
- ⚠ animação ~7 s: sessão → skill → explorer → explorar ×3 → explorer termina → reviewer
- porta **47831** · abre sozinho no SessionStart
- legenda real da UI: projeto · agente · skill · ação
- **claro = em andamento · escuro = concluído** → apontar explorer escuro × reviewer aceso
- log embaixo: quem chamou quem
- ⚠ UI recriada do index.html; sessão de exemplo

**7 · Painel · Ver tudo** · 1 min 10 s [6:20]
- mesmo painel, modo lista
- em cima: usados (principal · reviewer · explorer) com chips de skill/ação
- embaixo: "disponíveis, não usados nesta sessão"
- ⚠ ~4 s: olho acende → skills declaradas de cada agente aparecem
- agentes lidos de ~/.claude/agents, nunca lista fixa
- print real existe: docs/screenshots/flow-ver-tudo.jpg (20 agentes)

**8 · Arquitetura** · 1 min [7:20]
- **4 eventos** de hook · 2 trilhas
- roteamento: SessionStart → scan.py → mapa → skill
- painel: Pre/PostToolUse, SubagentStop → log.py → events.jsonl → server.py → index.html (**1,5 s**)
- só Python 3 + stdlib · **0 dependências**

**9 · Privacidade** · 1 min [8:20]
- grava categoria, nunca comando/argumento/conteúdo
- **23 categorias** · git push vira "push"
- cwd = só nome da pasta (corrigido no commit b788676)
- laranja = sensível: push · banco/SQL · deploy/infra
- orquestrador pede autorização: SQL · deploy · push · API paga

**10 · Comandos** · 40 s [9:00]
- **5** comandos · nenhum obrigatório
- scan · flow-open · flow-close · flow-auto-off · flow-auto-on
- auto-off: para de abrir sozinho, log segue

**11 · Números** · 40 s [9:40]
- **0** agentes próprios (+1 skill orquestradora) · **14** grupos · **23** categorias · **4** eventos · **5** comandos · **0** dependências
- ⚠ tudo contado no código; **sem telemetria = sem dado de uso**

**12 · Limites** · 50 s [10:30]
- palavra-chave erra (fastapi-expert caiu em frontend/ui por "ui")
- só ~/.claude e ./.claude
- ⚠ painel escuta **0.0.0.0 sem login** (README diz 127.0.0.1) → FLOW_HOST=127.0.0.1
- painel mostra só a sessão ativa; resto em events.jsonl

**13 · Fechamento** · 30 s [11:00]
- eco: seu arsenal, orquestrado
- 2 linhas de instalação · scan sozinho na próxima sessão
- github.com/gustamdev/MyStack-for-you · MIT

---

## Se atrasar

| Atraso | Corta |
|---|---|
| 1 min | 10 Comandos (citar no 13) |
| 2 min | + 5 Domínios (dizer "13 + geral" no 4) |
| 3 min | + 8 Arquitetura (1 frase no 6) |

**Nunca cortar:** 4 Orquestrador · 6 e 7 Painel · 12 Limites.

## Perguntas prováveis

- **Usa LLM para classificar?** → não · palavra-chave em nome + descrição · determinístico
- **Lê minhas skills?** → só frontmatter; corpo descartado; nada sai da máquina
- **E se eu não tiver nada instalado?** → mapa vazio → orquestrador faz sozinho
- **Painel é seguro?** → só leitura · mas 0.0.0.0 sem login → FLOW_HOST=127.0.0.1
- **Funciona fora do Claude Code?** → sim: git clone + python3 scripts/scan.py + flow/start.py
- **Quantas pessoas usam?** → sem telemetria, não há número

## Antes de entrar

- abrir MyStack-for-you.html, F para tela cheia
- testar slides 4, 6 e 7 (animações) uma vez
- voltar ao slide 1 (Home)
- se possível, painel real aberto em outra aba para demo ao vivo
