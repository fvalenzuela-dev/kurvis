# Abrir un PR o MR

En GitHub usa `gh pr create`; en GitLab, `glab mr create`. Lo demás es igual.

Objetivo: un PR que otra persona pueda entender en un minuto y revisar sin hacer preguntas.

1. **Mira el estado real:** rama, cambios sin commit y diferencia completa contra la base. Si estás en la rama principal, crea una rama.
2. **Separa lo ajeno.** Lo que no es de este pedido queda fuera y se avisa. Si el PR hace dos cosas, propone dividirlo.
3. **Busca lo que no debe subir:** secretos, archivos locales, registros de depuración, pruebas desactivadas.
4. **Corre las comprobaciones del proyecto** que la CI va a correr.
5. **Haz commits que se entiendan solos**, uno por idea, con el estilo de `git log` del repo.
6. **Escribe el PR.** Usa la plantilla del repo si existe. Si no: por qué, qué cambió, cómo se probó y qué riesgo tiene. Menos de 40 líneas.
7. **Sube la rama y abre el PR.** No pidas permiso para esto; fusionarlo sí lo requiere.
8. **Sigue con `cuidar-pr.md`** hasta que el turno sea `listo` u `otros`.

**Respuesta:** el enlace, qué incluye, qué comprobaste, qué quedó fuera y de quién es el turno.
