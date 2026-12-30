# Reglas de código

Aplican al código nuevo o modificado. Lo que ya existía no se renombra ni se reordena si no lo pidieron.

## Cuál regla manda

Si dos se contradicen, gana la primera de esta lista. En lo que no se contradicen, se suman.

1. **El proyecto:** sus instrucciones (`CLAUDE.md`, `AGENTS.md`), su linter o formateador y el estilo que ya usa de forma pareja.
2. **La skill del lenguaje**, si hay una disponible. Búscala antes de escribir o revisar, en la lista de skills y en `.claude/skills/` del proyecto, y cárgala. Si pide `camelCase` en Python, se usa `camelCase` en Python.
3. **La convención oficial del lenguaje.**
4. **Las reglas de abajo.**

## Reglas

- **Idioma:** nombres de variables, funciones, clases, archivos, tablas y rutas de API en inglés. Los textos que ve la persona usuaria, en español.
- **Nombres:** dicen qué contienen o qué hacen, sin abreviaturas propias: `unpaid_invoices`, no `data2` ni `lst`. Los booleanos se leen como pregunta: `is_active`, `has_access`.
- **Constantes:** un número o texto con significado propio lleva nombre, en `MAYUSCULAS_CON_GUION_BAJO` si el lenguaje lo acostumbra. No hace falta para lo obvio (`0`, `1`, vacío) ni en las pruebas.
- **Funciones:** una tarea cada una. Si el nombre necesita «y», divídela.
- **Repetición:** antes de escribir lógica, busca si ya existe. Extrae la repetida solo si debe cambiar junta.
- **Errores:** no se ocultan. Se manejan donde se puede hacer algo; si no, se dejan pasar con contexto.
- **Restos:** sin código comentado, sin usar ni de depuración.

## Al informar

Di en una línea qué skill del lenguaje usaste, o que no había, y si seguiste una costumbre del proyecto distinta de estas reglas. Al revisar, el estilo es hallazgo básico, salvo que esconda un error.
