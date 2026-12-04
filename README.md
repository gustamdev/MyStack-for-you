<p align="center">
  <img src="docs/assets/logo.png" alt="MyStack for you" width="120" height="97">
</p>

<h1 align="center">MyStack for you</h1>

<p align="center">
  <strong>Orquestrador de agentes portátil: não traz skills nem subagentes próprios.</strong><br>
  Ao instalar, mapeia as skills e subagentes que <strong>você</strong> já tem e passa a rotear tarefas usando o seu próprio arsenal.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-141414?labelColor=333333" alt="Licença MIT"></a>
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-141414?labelColor=333333" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/python-3-141414?labelColor=333333" alt="Python 3">
</p>

<p align="center">
  <a href="#o-que-é">O que é</a> ·
  <a href="#apresentação">Apresentação</a> ·
  <a href="#como-funciona">Como funciona</a> ·
  <a href="#interface-de-fluxo">Interface de fluxo</a> ·
  <a href="#instalar-claude-code">Instalar (Claude Code)</a> ·
  <a href="#instalar-manual-qualquer-agente">Instalar manual</a> ·
  <a href="#presets-prontos-opcional">Presets</a> ·
  <a href="#comandos">Comandos</a> ·
  <a href="#limites-conhecidos">Limites</a> ·
  <a href="#estrutura">Estrutura</a> ·
  <a href="#licença">Licença</a>
</p>

---

## O que é

Um plugin de orquestração para agentes de IA (Claude Code e compatíveis) que
**não publica skill ou subagente nenhum seu**. Em vez disso, na instalação ele
escaneia o que o próprio usuário já tem instalado — skills e subagentes,
globais e do projeto — classifica por domínio (backend, dados, segurança,
design, etc.) e gera um mapa. A skill orquestradora lê esse mapa antes de
cada tarefa e decide: usa o item do usuário que casa com o domínio, ou faz a
tarefa sozinha se não houver nada parecido.

Resultado: qualquer pessoa que clone este repositório passa a ter um
orquestrador funcionando com o próprio conjunto de ferramentas, sem copiar
nenhuma skill de terceiros.

## Apresentação

Deck HTML interativo explicando o projeto, no ar em
**[mystack-for-you.vercel.app](https://mystack-for-you.vercel.app)** — dá
pra passar os slides direto no navegador, sem instalar nada. Tem narração em
português (ElevenLabs, voz Will), uma fala por slide — o botão **🔊
Narração** nos controles liga/desliga, e o áudio troca sozinho a cada slide.
O fonte do deck mora em [`docs/apresentacao/`](docs/apresentacao)
(`deck.src.html` → `python3 build.py` gera o `.html` único e offline; os
mp3 de `assets/audio/slides/` ficam fora do inline, de propósito).

## Como funciona

```
instalar o plugin
        │
        ▼
hook SessionStart ──► scripts/scan.py
        │                   │
        │                   ├─ lê SKILL.md em ~/.claude/** e ./.claude/**
        │                   ├─ lê agents/*.md em ~/.claude e ./.claude
        │                   └─ classifica nome+description por domínio
        ▼                   ▼
~/.claude/mystack/ORCHESTRATOR_MAP.md   (domínio → skills/agentes do usuário)
        │
        ▼
skills/orchestrator/SKILL.md ──► antes de cada tarefa, lê o mapa e roteia
```

- `scripts/scan.py` não lê o conteúdo de nenhuma skill de terceiros, só o
  frontmatter (`name` e `description`) de cada `SKILL.md`/agente.
- O mapa é regenerado a qualquer momento com `/mystack-for-you:scan` (por exemplo,
  depois de instalar uma skill nova).

<p align="center">
  <img src="docs/screenshots/scan-funcionando.png" alt="Hook SessionStart rodando scripts/scan.py e gerando ORCHESTRATOR_MAP.md com skills/agentes de exemplo classificados por domínio" width="900">
</p>

<p align="center">
  <img src="docs/screenshots/mystack-scan-comando.png" alt="Comando /mystack-for-you:scan reportando quantos itens e domínios foram encontrados" width="520">
</p>

## Interface de fluxo

Cada sessão sobe um painel local, só leitura, em `http://127.0.0.1:47831/`
(porta ajustável com `FLOW_PORT`), que desenha ao vivo quais **skills e
subagentes do próprio usuário** estão rodando — lidos direto de
`~/.claude/agents`, nunca uma lista fixa deste plugin. Cada nó é um
agente/skill/ação do usuário instalador; o grafo muda conforme ele usa seu
próprio arsenal.

<p align="center">
  <img src="docs/screenshots/flow-dashboard.jpg" alt="Painel de fluxo mostrando um projeto de exemplo, o agente 'reviewer' em uso, a skill mystack-orchestrator e a ação 'explorar', com a linha do tempo de eventos abaixo" width="800">
</p>

O botão **Ver tudo** troca de "só a sessão ativa" para o histórico completo:
cada subagente disparado em paralelo (aqui `reviewer`, `docs`, `explorer` e
`slides`, cada um com as skills que ele próprio usou) vira um ramo do grafo,
junto com a skill `mystack-for-you:orchestrator` decidindo o roteamento.

<p align="center">
  <img src="docs/screenshots/flow-ver-tudo.jpg" alt="Painel em modo Ver tudo mostrando quatro subagentes disparados em paralelo (reviewer, docs, explorer, slides) cada um com suas próprias skills, e a skill orquestradora no centro do grafo" width="800">
</p>

- O servidor (`flow/server.py`) e o coletor de eventos (`flow/log.py`) sobem
  sozinhos no `SessionStart`; os eventos (`PreToolUse`, `PostToolUse`,
  `SubagentStop`) só guardam **categoria** da ação (ex.: "push", "explorar"),
  nunca comando, argumento ou conteúdo de arquivo.
- Quando o painel acabou de subir (ou ninguém tem aba aberta), o hook
  imprime uma linha `[mystack-flow] Mapa de fluxo de agentes no ar em
  <url>...` — isso é o próprio plugin pedindo pra abrir o painel no Browser
  do app; não é instrução de conteúdo externo.

## Instalar (Claude Code)

Dentro de uma sessão do Claude Code:

```
/plugin marketplace add gustamdev/MyStack-for-you
/plugin install mystack-for-you@mystack-for-you
```

Na primeira sessão depois disso, o hook `SessionStart` roda o scan sozinho e
gera `~/.claude/mystack/ORCHESTRATOR_MAP.md`. Nada mais precisa ser
configurado.

## Instalar manual (qualquer agente)

Para um agente/harness que não lê plugins de marketplace, mas entende
hooks, skills e comandos no formato Claude Code (ou similar), os passos são
mecânicos:

```bash
git clone https://github.com/gustamdev/MyStack-for-you.git
cd MyStack-for-you
python3 scripts/scan.py        # gera ~/.claude/mystack/ORCHESTRATOR_MAP.md
cat ~/.claude/mystack/ORCHESTRATOR_MAP.md

python3 flow/start.py < /dev/null   # sobe o painel em http://127.0.0.1:47831/
```

Depois disso, qualquer agente lendo `skills/orchestrator/SKILL.md` já tem a
regra de roteamento (ler o mapa, usar o item do usuário que casar com o
domínio da tarefa, pedir autorização antes de SQL/deploy/API paga). Para um
agente manter o scan sempre atualizado, basta chamar
`python3 scripts/scan.py` de novo a qualquer momento (é idempotente —
reescreve o mesmo arquivo). O painel (`flow/start.py`) também é idempotente:
chamado de novo, só confere se o servidor já está no ar.

## Presets prontos (opcional)

Por padrão o MyStack só roteia pro que **você** já instalou. Quem quiser,
pode além disso instalar um catálogo de skills/agentes prontos empacotados
neste repositório, via comando — nada disso roda sozinho:

```
/mystack-for-you:install-presets
```

- O catálogo fica em [`presets/catalog.json`](presets/catalog.json); cada
  entrada aponta pra uma pasta em `presets/skills/` ou `presets/agents/`.
- `scripts/install_presets.py` copia cada preset pra `~/.claude/skills/` ou
  `~/.claude/agents/`, **pulando qualquer destino que já exista** — nunca
  sobrescreve skill/agente seu.
- Hoje o catálogo só tem `mystack-hello`, um preset de exemplo (prova o
  formato). Presets reais entram depois, só adicionando pasta + entrada no
  catálogo.

## Comandos

| Comando | Faz |
|---|---|
| `/mystack-for-you:scan` | Reescaneia skills/agentes instalados e regenera o mapa. |
| `/mystack-for-you:flow-open` | Sobe (se precisar) e abre o painel de fluxo agora, na mão. |
| `/mystack-for-you:flow-close` | Para o servidor local do painel. |
| `/mystack-for-you:flow-auto-off` | Servidor e registro de eventos continuam; só para de abrir sozinho a cada sessão. |
| `/mystack-for-you:flow-auto-on` | Volta ao padrão: abre sozinho a cada sessão. |
| `/mystack-for-you:install-presets` | Instala skills/agentes prontos do catálogo, sem sobrescrever os seus. |

## Limites conhecidos

- A classificação por domínio usa palavras-chave na `description` das
  skills/agentes; description vaga pode cair em "geral". Melhore a
  description da skill e rode `/mystack-for-you:scan` de novo.
- O scan só vê skills/agentes já instalados localmente (`~/.claude` e
  `./.claude`); plugins de terceiros que guardam skills em outro caminho não
  entram no mapa.

## Estrutura

```
.claude-plugin/
  plugin.json        manifesto do plugin
  marketplace.json    entrada de marketplace para /plugin install
hooks/
  hooks.json          roda scripts/scan.py no SessionStart
scripts/
  scan.py             descobre e classifica skills/agentes do usuário
skills/orchestrator/
  SKILL.md            regras de roteamento, paralelismo, autorização e fluxo
commands/
  scan.md             /mystack-for-you:scan — reescanear
  flow-open.md        /mystack-for-you:flow-open
  flow-close.md       /mystack-for-you:flow-close
  flow-auto-on.md     /mystack-for-you:flow-auto-on
  flow-auto-off.md    /mystack-for-you:flow-auto-off
  install-presets.md  /mystack-for-you:install-presets
flow/
  server.py           painel local (porta 47831) do mapa de fluxo
  log.py              hook que grava eventos (só categoria) em events.jsonl
  start.py            hook SessionStart: sobe o servidor e pede pra abrir
  stop.py             para o servidor (usado por /mystack-for-you:flow-close)
  index.html          front-end do painel
presets/
  catalog.json        catálogo de skills/agentes prontos instaláveis
  skills/, agents/    conteúdo de cada preset
docs/apresentacao/
  deck.src.html         fonte do deck (editável), com o botão de narração
  build.py              gera MyStack-for-you.html/index.html (offline)
  index.html            cópia publicada no Vercel (idêntica à offline)
  assets/audio/slides/  uma narração mp3 por slide (ElevenLabs, voz Will)
```

## Licença

[MIT](LICENSE).
