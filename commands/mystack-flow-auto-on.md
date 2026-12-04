---
description: Volta a abrir o painel de fluxo sozinho a cada sessão (padrão).
---

Rode:

```bash
rm -f "${CLAUDE_PLUGIN_ROOT}/flow/.auto_open_off"
```

Confirme ao usuário, em 1 frase, que o hook de `SessionStart` volta a pedir
a abertura do painel automaticamente.
