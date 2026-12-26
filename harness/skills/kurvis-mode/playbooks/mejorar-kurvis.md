# Mejorar Kurvis

Objetivo: que Kurvis resuelva mejor un caso real, sin crecer de más.

0. **Trabaja en el repo** `fvalenzuela-dev/kurvis`, en una rama. La copia instalada del plugin se reemplaza al actualizar: nunca la edites.
1. **Parte de un caso real:** un pedido que salió mal, se repitió o no tenía receta. Sin caso, no agregues nada.
2. **Elige dónde va:**
   - pasos para un tipo de pedido → playbook;
   - criterio que sirve en varios playbooks → principio, como skill propia `principio-<nombre>` junto a `kurvis-mode`, con `disable-model-invocation: true` y `user-invocable: false`;
   - capacidad con sus propios scripts que solo debe usarse desde Kurvis → skill junto a `kurvis-mode` con `disable-model-invocation: true` y `user-invocable: false`;
   - capacidad útil por sí sola, fuera de `kurvis-mode` → otra skill;
   - algo que debe ocurrir siempre → hook o script, no texto. Decide con `../principio-manos-y-criterio/SKILL.md`.
3. **Intenta primero editar o borrar** algo existente.
4. **Escribe corto:** un objetivo, pasos con verbo y el formato de respuesta. Cada línea debe cambiar lo que haría el agente sin ella.
5. **Actualiza las tablas** de `SKILL.md`. Un archivo que no está en la tabla no se usa.
6. **Sube la versión** en `harness/.claude-plugin/plugin.json` del repo de Kurvis: sin eso, el plugin instalado no se actualiza. Anota el cambio en `CHANGELOG.md`, que explica qué número subir. Una vez por PR, no por commit.
7. **Pruébalo en una sesión nueva** con el caso del paso 1 y compara.

**Respuesta:** la versión nueva, el caso, qué cambió y qué pasó al probarlo.
