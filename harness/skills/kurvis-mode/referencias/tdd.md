# TDD, solo cuando conviene

Escribir primero una prueba que falla y después el cambio. Es opcional: ante la duda, omítelo.

**Úsalo cuando** se cumpla una:

- la persona pide TDD, una prueba que falle o una prueba de regresión;
- el error se puede reproducir con una prueba local, clara y barata.

**Omítelo cuando:**

- no está claro cómo probarlo o cómo reproducir el error;
- la prueba sería lenta, frágil, dependería de muchos mocks (simulaciones) o necesitaría mucha infraestructura.

Si la persona lo pidió pero calza en «omítelo», no lo saltes en silencio: di el motivo y propón la comprobación más cercana.

## Cómo

1. **Escribe una sola prueba** del comportamiento esperado, con las herramientas de prueba que ya usa el proyecto.
2. **Ejecútala y mira que falle por el motivo correcto:** el error buscado, no una importación o un dato mal puesto.
3. **Haz el cambio más chico** que la haga pasar, sin debilitar la prueba.
4. **Corre también las pruebas relacionadas.** Si queda otro comportamiento por cubrir, repite.

Si lo omites, comprueba el resultado igual, por otra vía.
