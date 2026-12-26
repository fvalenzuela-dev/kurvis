# Limpiar worktrees

Objetivo: recuperar espacio y orden sin perder trabajo.

1. **Audita** con `scripts/auditar_worktrees.py <repo>`, después de un `git fetch`. El script no borra nada.
2. **Revisa los `verificar`:** mira qué archivos o commits se perderían. La auditoría no ve si otra sesión usa la carpeta desde fuera; pregunta si hay dudas.
3. **Muestra la lista a quitar** con su motivo y pide confirmación una vez.
4. **Quita solo lo confirmado** con `git worktree remove <ruta>`, sin `--force`. Si git se niega, hay algo que revisar. Termina con `git worktree prune`.
5. **No borres ramas**, salvo que te lo pidan: así los commits siguen disponibles.

**Respuesta:** qué se quitó, qué se conservó y por qué.
