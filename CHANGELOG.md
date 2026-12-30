# Cambios de Kurvis

Una sola versión para todas las skills. La vigente está en `harness/.claude-plugin/plugin.json`; el plugin instalado se actualiza cuando ese número cambia en `main`.

- **Tercer número** (0.1.**1**): correcciones y ajustes de texto.
- **Segundo número** (0.**2**.0): algo nuevo, como un playbook, un principio, una skill o un script.
- **Primer número** (**1**.0.0): cambia la forma de usarlo o los límites de autonomía. La 1.0.0 llega cuando esté probado en el día a día.

## 0.11.0 (2026-12-30)

- `referencias/codigo.md`: reglas para escribir código (nombres en inglés y descriptivos, constantes con nombre, sin repetición). Mandan primero el proyecto, luego la skill del lenguaje y su convención oficial. La usan `construir`, `corregir` y `revisar`.
- `sin-comentarios` conserva la documentación que exijan el proyecto o la skill del lenguaje.

## 0.10.0 (2026-12-30)

- `en-simple`: responde de forma natural y sin tecnicismos, para quien no sabe de TI. Se mantiene durante la conversación.
- `kurvis-mode` responde siempre así, salvo que la persona pida el detalle técnico.

## 0.9.0 (2026-12-26)

- `referencias/seguridad.md`: qué comprobar al escribir o revisar código, al agregar dependencias y si aparece un secreto expuesto. La usan `construir`, `corregir`, `revisar` y `abrir-pr`.

## 0.8.0 (2026-12-26)

- Los principios se usan solo desde `kurvis-mode`: ya no aparecen como comandos ni se cargan por su cuenta. Kurvis los lee como archivo.

## 0.7.0 (2026-12-26)

- Cuando la vigilancia detecta que un PR o MR se fusionó, `cuidar-pr` vuelve a la rama principal y la actualiza. Si hay trabajo pendiente, no se mueve y avisa.

## 0.6.0 (2026-12-26)

- Al arreglar un comentario de un PR o MR, Kurvis responde con el commit y lo marca como resuelto, sin pedir permiso. Los que descarta o no tiene claros siguen abiertos hasta que la persona confirme.

## 0.5.0 (2026-12-26)

- `planificar`: piensa una tarea antes de lanzarla. Mira lo que ya existe, pregunta de a una y deja un plan corto como issue, historia en Jira o en la conversación. Se usa solo desde Kurvis.

## 0.4.0 (2026-12-26)

- `sin-comentarios`: un revisor que no escribió el código borra los comentarios que sobran, y se corrige el código que los necesitaba.
- `abrir-pr` la usa antes de abrir cada PR o MR que incluya código.
- `configurar-repo` exige resolver los comentarios de revisión antes de fusionar.
- `pr_estado.py --vigilar` avisa cuando llega algo nuevo a un PR o MR. `cuidar-pr` lo deja corriendo mientras la sesión siga abierta.

## 0.3.0 (2026-12-26)

- TDD opcional: `referencias/tdd.md` dice cuándo partir por una prueba que falla y cuándo omitirla. Lo usan `corregir` y `construir`.
- Todo cambio en un repo con remoto termina en un PR o MR abierto y seguido hasta que solo falte una persona, sin pedir permiso. Fusionar sigue requiriendo confirmación.

## 0.2.1 (2026-12-26)

- La auditoría de worktrees ya no avisa por los `.env`: lo que git ignora se considera desechable.

## 0.2.0 (2026-12-26)

- Kurvis se instala como plugin de Claude Code y se actualiza desde `main`.
- La versión pasa de `kurvis-mode/SKILL.md` a `plugin.json`.

## 0.1.0 (2026-12-26)

Primera versión.

- `kurvis-mode` con 10 playbooks, referencias y límites de autonomía.
- Siete principios como skills propias.
- `retomar`: en qué quedó un trabajo.
- `configurar-repo`: protege y ajusta un repo de GitHub, solo desde Kurvis.
- Scripts para el estado de PR y MR, y para auditar worktrees.
