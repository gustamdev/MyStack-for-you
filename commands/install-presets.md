---
description: Instala skills/agentes prontos do catálogo do MyStack (presets/catalog.json) em ~/.claude, sem sobrescrever nada que o usuário já tenha.
---

Rode `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/install_presets.py"` (ou com IDs
específicos do catálogo como argumento, se o usuário pedir só alguns) e
reporte, em 1-2 frases, o que foi instalado e o que já existia e foi
pulado. Nunca sobrescreva uma skill/agente que já exista: o script já faz
isso sozinho.
