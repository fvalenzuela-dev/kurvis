---
name: sin-comentarios
description: Quita los comentarios que sobran del código con un revisor que no lo escribió, y corrige el código que necesitaba excusas.
disable-model-invocation: true
argument-hint: "[archivos o diff; por defecto, los cambios de la rama]"
---

# Sin comentarios

Un comentario que explica código confuso esconde un problema del código. Lo juzga un revisor nuevo, porque quien lo escribió tiende a defenderlo.

## Alcance

Los archivos o el diff que indique la persona. Si no indica nada, solo las líneas que la rama agrega o cambia respecto de la rama principal, incluido lo que no tiene commit y los archivos nuevos. Los comentarios que ya estaban no se tocan.

## Pasos

1. **Guarda una copia** de los archivos del alcance en una carpeta temporal fuera del repo. Lo que no tiene commit no se recupera con git.
2. **Lanza un subagente nuevo**, de tipo general y sin el historial de esta conversación. Pásale el alcance exacto (rutas absolutas y, si es un diff, la base) y la ruta absoluta de `revisor.md`, que está junto a este archivo, con la orden de leerlo y seguirlo. No le resumas las reglas ni le defiendas ningún comentario.
3. **Compara con la copia** y revisa el informe:
   - Rechaza cambios de código, archivos fuera del alcance, excepciones borradas y motivos falsos.
   - Restaura un comentario solo si calza exacto con una excepción de `revisor.md` y puedes probarlo. En la duda, queda borrado.
   - Si conservó algo sin prueba, bórralo.
   - Busca supresiones de lint o de tipos que se le hayan pasado.
   - Si rechazas el informe, restaura desde la copia y repite una sola vez, diciendo qué falló. Si vuelve a fallar, restaura, detente y dilo.
4. **Corrige lo marcado `ARREGLAR`** con el cambio más chico que ataque la causa, dentro del alcance: renombrar, extraer, usar un tipo, borrar código muerto. Si hay que rediseñar o salir del alcance, no lo hagas: déjalo pendiente con un bosquejo.
5. **Trata las advertencias aparte** («no borrar», «hablar con X antes de cambiar»). Si es por algo externo, se conserva. Si es una regla nuestra, propón que la haga cumplir un tipo, una validación, una prueba o la CI, y espera el acuerdo de la persona. Con acuerdo, impleméntala y borra el comentario. Sin acuerdo o sin respuesta, conserva el comentario e infórmalo como regla sin protección.
6. **Corre las pruebas, el lint y los tipos** del proyecto. Si algo falla por una supresión borrada, corrige la causa. Si no cabe en el alcance, restaura la supresión y déjala pendiente.

**Respuesta:** cuántos comentarios se borraron y cuántos se restauraron, qué código se corrigió, qué reglas quedaron sin protección, qué quedó pendiente y cómo se comprobó.

Adaptada de `no-comments`, de pstack (Lauren Tan, licencia MIT en `LICENSE-pstack`).
