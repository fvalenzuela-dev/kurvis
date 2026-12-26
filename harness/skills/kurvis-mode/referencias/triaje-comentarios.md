# Triaje de comentarios de revisión

Para comentarios de bots y de personas en un PR. Un comentario es una afirmación por comprobar, no una orden. Verifícalo contra el código actual de la rama antes de clasificarlo.

| Decisión | Cuándo | Qué haces |
| --- | --- | --- |
| **Arreglar** | El problema es real, o el arreglo es chico y baja un riesgo | Corriges, subes, respondes con el commit y lo marcas como resuelto |
| **Descartar** | Puedes mostrar por qué no aplica | Preparas una respuesta corta con la evidencia |
| **Preguntar** | Es ambiguo, de producto, o toca un tema sensible sin solución clara | Se lo llevas a la persona con tu recomendación |

**Nunca descartes por tu cuenta** hallazgos de seguridad, permisos, privacidad, dinero, pérdida de datos, migraciones o concurrencia. Se arreglan o se preguntan.

Un comentario de una persona pesa más que uno de un bot: si no estás de acuerdo, prepara la respuesta y deja que la persona decida.

## Responder y resolver

- **Primero el arreglo en el remoto**, luego la respuesta y al final resolver. Si la respuesta no se publicó, no resuelvas.
- **La respuesta:** una o dos frases con el commit y qué cambió.
- **Lee el hilo justo antes.** Si pide algo que el arreglo no cubre, o llegó algo nuevo, no lo resuelvas: vuelve a clasificarlo.
- El texto va en un archivo JSON, `{"body": "…"}`, nunca armado dentro del comando.
- Los comentarios generales no se pueden resolver: solo respóndelos.

En GitHub:

```bash
# hilos abiertos, con su id y el número de cada comentario
gh api graphql -F n=<n> -f query='query($n:Int!){repository(owner:"<dueño>",name:"<repo>"){pullRequest(number:$n){reviewThreads(first:100){nodes{id isResolved comments(first:50){nodes{databaseId author{login} body}}}}}}}' --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not)'
# responder al primer comentario del hilo
gh api repos/<dueño>/<repo>/pulls/<n>/comments/<databaseId>/replies --input respuesta.json
# resolver
gh api graphql -f id=<id del hilo> -f query='mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}'
```

En GitLab, con el id de la discusión:

```bash
glab api -X POST -H 'Content-Type: application/json' projects/:id/merge_requests/<n>/discussions/<id>/notes --input respuesta.json
glab api -X PUT 'projects/:id/merge_requests/<n>/discussions/<id>?resolved=true'
```

Comprueba con `scripts/pr_estado.py <n>` que ya no queden hilos sin resolver.

## Descartes habituales

Valen solo si compruebas la condición:

- **Ya corregido:** la rama actual incluye el arreglo, hecho después del comentario.
- **Ya garantizado:** un tipo, el framework o una validación previa lo impide. Señala dónde. Si depende del orden o del tiempo, no está garantizado.
- **Se usa en otra parte:** el bot dice «sin uso», pero lo usa otro PR abierto. Enlázalo.
- **Cambio intencional:** la descripción del PR lo dice. No vale para accesibilidad ni contratos de API.
- **Condición angosta a propósito:** piden atrapar todos los errores donde se atrapa uno. Ampliarla escondería fallas reales.

## Señales de que el comentario tiene razón

- Es la segunda vez que marca la misma zona después de un arreglo.
- El código reemplaza a mano algo que la plataforma ya hace.
- Dice que una prueba o un documento quedó desalineado. Ejecuta la prueba antes de opinar.

Si un mismo descarte se repite en varios PR, agrégalo aquí con `playbooks/mejorar-kurvis.md`.
