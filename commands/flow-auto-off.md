---
description: Para de abrir o painel de fluxo sozinho a cada sessão (o servidor e o registro de eventos continuam rodando; use /mystack-for-you:flow-open pra abrir na mão).
---

Rode:

```bash
touch "${CLAUDE_PLUGIN_ROOT}/flow/.auto_open_off"
```

Confirme ao usuário, em 1 frase, que o hook de `SessionStart` não vai mais
pedir a abertura automática do painel (o servidor e o registro de eventos
continuam; `/mystack-for-you:flow-open` abre na mão quando quiser).
