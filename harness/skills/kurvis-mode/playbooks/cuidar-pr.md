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
8. **Vigila** cuando el turno sea `listo` u `otros`: deja `scripts/pr_estado.py <número> --vigilar` en segundo plano y entrega la respuesta. Al volver con una novedad, lee también los comentarios generales (`gh pr view <n> --comments` o `glab mr view <n> --comments`) y repite desde el paso 1. Si el PR terminó, avisa y no lo relances. Uno por PR, y solo mientras la sesión siga abierta: dilo.
9. **Detente** si el mismo problema vuelve tras dos intentos o si falta una decisión de la persona.

**Respuesta:** por PR, una línea con el turno y qué falta; luego qué arreglaste y qué comentarios cerraste, qué descartaste, qué debe decidir la persona y si quedó vigilado.
