# Corregir

Objetivo: que el problema deje de ocurrir, por la razón correcta.

1. **Reproduce la falla** y guarda la salida. Si no lo logras, reúne registros y datos hasta poder provocarla; pide ayuda solo por lo que no puedas alcanzar.
2. **Encuentra la causa:** plantea hipótesis y descártalas con evidencia, partiendo por la que elimina más posibilidades.
3. **Confirma el mecanismo** antes de editar: debes poder explicar por qué falla y por qué a veces no.
4. **Decide si partir por una prueba que falle** con `referencias/tdd.md`. Es opcional.
5. **Aplica el cambio más chico** que corrija la causa. Sigue `referencias/codigo.md`. Retira lo que agregaste para hipótesis descartadas. Si toca datos de entrada, accesos, datos personales, secretos o dependencias, aplica `referencias/seguridad.md`.
6. **Repite la reproducción del paso 1** y corre las pruebas relacionadas.
7. **Busca el mismo error en otros lugares.** Informa lo que encuentres; corrígelo si es el mismo cambio.

**Respuesta:** qué fallaba, por qué, qué cambió, y el antes y después de la reproducción.
