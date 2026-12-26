---
name: retomar
description: Reconstruye en qué quedó un trabajo a partir de conversaciones anteriores, ramas, PR y tickets, y dice cuál es el siguiente paso. Usar cuando la persona pregunte "en qué quedé", "qué estaba haciendo", "retoma X" o antes de continuar algo empezado en otra sesión.
argument-hint: "[tema o proyecto]"
---

# Retomar

Entrega dónde está el trabajo hoy, no una historia de lo que pasó.

## Cómo

1. **Fija el alcance** y dilo en una línea: tema, proyecto y período. Por defecto, el proyecto actual y los últimos 7 días. No leas conversaciones de otros proyectos sin que la persona lo pida.
2. **Mira primero el estado real:** `git status`, ramas recientes (`git branch --sort=-committerdate`), stash, worktrees, PR abiertos y tickets del tema.
3. **Busca en las conversaciones** en `~/.claude/projects/<ruta con guiones>/*.jsonl`, donde cada carácter de la ruta que no es letra ni número se cambia por `-`.
   - Ordena por fecha con `ls -t` y salta la sesión actual.
   - Busca el tema con `grep -l` antes de abrir algo. Son archivos grandes: nunca los leas completos.
   - Los pedidos de la persona salen con `jq -r 'select(.type=="user" and (.message.content|type)=="string") | .message.content' <archivo>`.
   - Si hay más de tres conversaciones relevantes, reparte la lectura en subagentes.
4. **Contrasta.** Si una conversación dice «listo» y git dice otra cosa, vale git. Busca lo que se intentó y no funcionó, para no repetirlo.
5. **Entrega** el resumen. Continúa el trabajo solo si la persona pidió retomarlo, no si solo preguntó.

## Respuesta

- **Dónde está:** dos o tres frases.
- **Hilos:** una línea cada uno, con su estado: `fusionado`, `PR abierto`, `en rama`, `sin commit`, `revertido` o `solo conversado`.
- **Decisiones y tropiezos** que sigan importando.
- **Siguiente paso:** uno solo y concreto.
- **Fuentes que no pudiste revisar**, si las hay.

No copies secretos ni datos personales que aparezcan en las conversaciones.
