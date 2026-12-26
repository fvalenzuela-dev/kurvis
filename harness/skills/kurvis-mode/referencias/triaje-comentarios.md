# Triaje de comentarios de revisión

Para comentarios de bots y de personas en un PR. Un comentario es una afirmación por comprobar, no una orden. Verifícalo contra el código actual de la rama antes de clasificarlo.

| Decisión | Cuándo | Qué haces |
| --- | --- | --- |
| **Arreglar** | El problema es real, o el arreglo es chico y baja un riesgo | Corriges y preparas una respuesta con el commit |
| **Descartar** | Puedes mostrar por qué no aplica | Preparas una respuesta corta con la evidencia |
| **Preguntar** | Es ambiguo, de producto, o toca un tema sensible sin solución clara | Se lo llevas a la persona con tu recomendación |

**Nunca descartes por tu cuenta** hallazgos de seguridad, permisos, privacidad, dinero, pérdida de datos, migraciones o concurrencia. Se arreglan o se preguntan.

Un comentario de una persona pesa más que uno de un bot: si no estás de acuerdo, prepara la respuesta y deja que la persona decida.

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
