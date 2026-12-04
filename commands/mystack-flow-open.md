---
description: Sobe (se não estiver no ar) e abre o painel de fluxo de agentes no Browser do app.
---

Rode `python3 "${CLAUDE_PLUGIN_ROOT}/flow/start.py" < /dev/null`, pegue a URL
impressa (padrão `http://127.0.0.1:47831/`, ou a porta de `FLOW_PORT` se
definida) e abra-a no painel Browser do app (`preview_start` com a `url`),
mesmo se o hook não tiver pedido — este comando é sempre explícito. Avise o
usuário em 1 frase.
