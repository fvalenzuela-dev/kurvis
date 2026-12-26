# Kurvis

Skills personales para resolver el día a día de forma autónoma. Todo se escribe en español.

@harness/skills/kurvis-mode/referencias/entorno.md

## Estructura

- `harness/skills/kurvis-mode/`: skill principal, con sus `playbooks/`, `referencias/` y `scripts/`.
- `harness/skills/principio-*/`: un principio por skill, al mismo nivel que `kurvis-mode`. Se usan solo desde `/kurvis-mode`.
- `harness/skills/<otra>/`: capacidades útiles por sí solas, como `retomar`. Las que llevan `disable-model-invocation: true` y `user-invocable: false`, como `configurar-repo`, se usan solo desde `/kurvis-mode`.
- `.claude-plugin/marketplace.json` y `harness/.claude-plugin/plugin.json`: hacen de `harness/` un plugin instalable. La versión va solo en `plugin.json`.
- `.claude/skills`: para probar los cambios en este repo antes de publicarlos; es un enlace a `harness/skills`. Edita siempre en `harness/`.

## Al cambiar algo

- Sigue `harness/skills/kurvis-mode/playbooks/mejorar-kurvis.md`.
- Todo playbook, principio o referencia nuevo va también en las tablas de `kurvis-mode/SKILL.md`.
- Si tocas un script: `python3 -m unittest discover -s <carpeta del script>`. Deben funcionar con Python 3.9 y sin dependencias.
