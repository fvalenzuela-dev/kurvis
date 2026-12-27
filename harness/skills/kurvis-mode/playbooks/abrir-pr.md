# Abrir un PR o MR

En GitHub usa `gh pr create`; en GitLab, `glab mr create`. Lo demás es igual.

Objetivo: un PR que otra persona pueda entender en un minuto y revisar sin hacer preguntas.

1. **Mira el estado real:** rama, cambios sin commit y diferencia completa contra la base. Si estás en la rama principal, crea una rama.
2. **Separa lo ajeno.** Lo que no es de este pedido queda fuera y se avisa. Si el PR hace dos cosas, propone dividirlo.
3. **Busca lo que no debe subir:** secretos, archivos locales, registros de depuración, pruebas desactivadas. Si aparece un secreto, sigue `referencias/seguridad.md` antes de continuar.
4. **Quita los comentarios que sobran** con `../sin-comentarios/SKILL.md` (léela como archivo), si el cambio incluye código. No te detengas por las advertencias: consérvalas y menciónalas en la respuesta.
5. **Corre las comprobaciones del proyecto** que la CI va a correr.
6. **Haz commits que se entiendan solos**, uno por idea, con el estilo de `git log` del repo.
7. **Escribe el PR.** Usa la plantilla del repo si existe. Si no: por qué, qué cambió, cómo se probó y qué riesgo tiene. Menos de 40 líneas.
8. **Sube la rama y abre el PR.** No pidas permiso para esto; fusionarlo sí lo requiere.
9. **Sigue con `cuidar-pr.md`** hasta que el turno sea `listo` u `otros`, y déjalo vigilado.

**Respuesta:** el enlace, qué incluye, qué comprobaste, qué quedó fuera y de quién es el turno.
