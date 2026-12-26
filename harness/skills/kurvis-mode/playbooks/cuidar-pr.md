# Cuidar PR y MR

Objetivo: llevar un PR hasta que solo falte la decisión de una persona. Fusionar nunca está incluido.

1. **Consulta el estado** con `scripts/pr_estado.py` (todos) o `scripts/pr_estado.py <número>` (uno). El campo `turno` dice a quién le toca: `tuyo`, `ci`, `otros` o `listo`.
2. **Si son varios**, toma primero los `listo`, luego los que bloquean a alguien y después el resto. Uno a la vez.
3. **Trabaja en la rama del PR**, al día con su remoto. Si tiene cambios sin commit, usa un worktree aparte.
4. **Resuelve en este orden:**
   - **Conflicto:** muestra qué choca y propone la solución. Integra la base con un merge. Rebase o push forzado, solo con confirmación.
   - **Comentarios:** clasifícalos con `referencias/triaje-comentarios.md`. Léelos en GitHub con `gh api repos/<dueño>/<repo>/pulls/<n>/comments --paginate`, y en GitLab con `glab api projects/:id/merge_requests/<n>/discussions --paginate`.
   - **CI:** lee el registro con `gh run view <id> --log-failed` en GitHub, o `glab ci trace <job>` en GitLab. Si la falla es del cambio, corrígela con `corregir.md`. Si parece intermitente, relánzala una sola vez; si vuelve a fallar, trátala como real.
5. **Junta los arreglos en un solo push** a la rama del PR, para no disparar la CI muchas veces.
6. **Cierra los comentarios** con «Responder y resolver» de `referencias/triaje-comentarios.md`:
   - **Arreglados:** con el arreglo comprobado y subido, responde y márcalos como resueltos, sin preguntar. Así el revisor solo vuelve a fusionar o a dejar otra observación.
   - **Descartados o por preguntar:** quedan abiertos. Muestra juntas las respuestas y pide una sola confirmación para publicarlas.
7. **Espera la CI** con `scripts/pr_estado.py <número> --esperar`, en segundo plano. Al volver, repite desde el paso 1.
8. **Vigila** cuando el turno sea `listo` u `otros`: deja `scripts/pr_estado.py <número> --vigilar` en segundo plano y entrega la respuesta. Al volver con una novedad, lee también los comentarios generales (`gh pr view <n> --comments` o `glab mr view <n> --comments`) y repite desde el paso 1. Si el PR terminó, no lo relances y sigue con el paso 9. Uno por PR, y solo mientras la sesión siga abierta: dilo.
9. **Al terminar el PR:**
   - **Cerrado sin fusionar:** avisa y quédate en la rama.
   - **Fusionado:** si otro PR abierto estaba hecho sobre este, revísalo primero desde el paso 1. Luego vuelve a la rama principal, sin preguntar, para seguir trabajando desde ahí:
     1. Comprueba que sigues en la rama del PR, que `git status --porcelain` no muestra nada y que `git rev-parse HEAD` es el último commit del PR (`gh pr view <n> --json headRefOid`, o `sha` en `glab api projects/:id/merge_requests/<n>`). Si algo no calza, no te cambies y di qué falta.
     2. Obtén su nombre con `git remote set-head origin --auto` y `git symbolic-ref --short refs/remotes/origin/HEAD`. No asumas `main`.
     3. `git switch <principal>` y `git pull --ff-only`. Si git se niega, por ejemplo porque otro worktree la usa, no lo fuerces: avisa.
     4. No borres la rama fusionada.
10. **Detente** si el mismo problema vuelve tras dos intentos o si falta una decisión de la persona.

**Respuesta:** por PR, una línea con el turno y qué falta; luego qué arreglaste y qué comentarios cerraste, qué descartaste, qué debe decidir la persona, si quedó vigilado y, si se fusionó, en qué rama quedaste.
