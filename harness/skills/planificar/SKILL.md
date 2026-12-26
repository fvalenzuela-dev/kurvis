---
name: planificar
description: Piensa una tarea antes de lanzarla. Averigua lo que ya existe, pregunta de a una solo lo que falta y entrega un plan corto, que queda como issue, como historia en Jira o en la conversación. Usar cuando la persona pida "un plan", "planifica X", "pensemos esto antes", o quiera dejar una tarea escrita como issue o historia.
argument-hint: "[tarea que quieres pensar]"
---

# Planificar

Objetivo: un plan que se lea en un minuto y alcance para empezar. Aquí no se construye nada.

## Cómo

1. **Di la tarea en una frase:** qué se quiere y para qué.
2. **Mira lo que ya existe** antes de preguntar: código, issues, tickets y PR del tema. Con unas pocas búsquedas suele bastar. Si el plan depende de algo que no se ve a simple vista, sigue `../kurvis-mode/playbooks/investigar.md` solo para esa duda.
3. **Pregunta de a una.** Una sola pregunta por mensaje, con 2 a 4 opciones y tu recomendada primero; espera la respuesta antes de la siguiente. Pregunta solo lo que cambia el plan y no puedes averiguar. Lo demás, decídelo y anótalo como supuesto. Si no hay dudas, no preguntes.
4. **Muestra el plan** con el formato de abajo.
5. **Pregunta dónde dejarlo**, si la persona no lo dijo: issue, historia en Jira o solo en la conversación. Es una pregunta aparte, siempre después de mostrar el plan. Elegir un destino ya confirma crearlo.
6. **Déjalo ahí** y entrega el enlace:
   - **Issue:** en el repo de la tarea, con `gh issue create --body-file` o, en GitLab, `glab issue create`.
   - **Historia en Jira:** con el conector de Atlassian. Si no sabes el proyecto, pregúntalo; no lo adivines.
   - **Conversación:** nada más que hacer.
   - Si ya hay una issue o historia de lo mismo, muéstrala y propón actualizarla en vez de crear otra.
   - Si no hay sesión o el conector falla, dilo y deja el texto listo para pegar.
7. **Detente.** Lanza la tarea solo si la persona lo pide, o si su pedido ya incluía hacerla. En ese caso sigue con el playbook de `kurvis-mode` que calce.

## El plan

Máximo 25 líneas. Omite las partes que queden vacías.

- **Qué y para qué:** una o dos frases.
- **Listo cuando:** una a tres condiciones que se puedan comprobar.
- **Pasos:** de tres a siete, cada uno con verbo y resultado.
- **Fuera:** lo que alguien podría esperar y no va.
- **Supuestos y riesgos:** solo los que cambiarían el plan.

## Para no sobrepensar

- Recomienda un camino. Nombra otro solo si la persona tiene que elegir.
- Detente cuando otra búsqueda o pregunta ya no cambiaría los pasos.
- Si la tarea cabe en un paso, dilo y propón hacerla sin plan.
- Si es muy grande para un plan, planifica la primera parte útil y lista el resto en una línea cada una.
