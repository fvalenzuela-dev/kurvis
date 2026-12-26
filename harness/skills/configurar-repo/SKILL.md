---
name: configurar-repo
description: Se usa solo desde kurvis-mode. Deja un repo de GitHub con la configuración de la persona; main protegida, ramas borradas al fusionar, sin rebase, e issues y PR solo de colaboradores.
disable-model-invocation: true
user-invocable: false
---

# Configurar un repo

Se usa solo desde `kurvis-mode`, que lee este archivo. El script está en esta misma carpeta.

## Qué deja configurado

| Ajuste | Valor |
| --- | --- |
| Rama principal | solo por PR; sin push forzado ni borrado; sin excepciones para administradores |
| Comentarios de revisión | hay que resolverlos todos antes de fusionar |
| Aprobaciones | ninguna obligatoria: GitHub no deja aprobar un PR propio |
| Rama al fusionar su PR | se borra en GitHub |
| Formas de fusionar | rebase desactivado; las demás no se tocan |
| Crear issues y PR | solo colaboradores |

No toca la visibilidad, los accesos ni la organización.

## Cómo

1. **Identifica el repo** y confirma que es de GitHub. En GitLab esta skill no aplica: dilo y detente.
2. **Muestra qué cambiaría** con `configurar_repo.py <dueño/repo>`. No modifica nada.
3. **Pide confirmación una vez**, con el nombre del repo y la lista de cambios. Si la persona ya pidió configurar ese repo, está confirmado. Si otras personas trabajan en él, avisa antes que ya no podrán hacer push directo.
4. **Aplica** con `configurar_repo.py <dueño/repo> --aplicar`. Se puede repetir sin riesgo, y al final vuelve a leer todo.
5. **Si quedan otras reglas** en el repo, el script las nombra. No las borres; di si se contradicen con estas.

Si GitHub rechaza la protección por el plan, el resto igual se aplica. Informa que `main` quedó sin proteger.

**Respuesta:** qué cambió, qué ya estaba bien, qué no se pudo y el enlace a las reglas.
