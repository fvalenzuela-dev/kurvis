---
name: principio-causa-raiz
description: "Principio de Kurvis: causa raíz. Usar cuando algo falla, o un arreglo no funcionó."
---

# Causa raíz

Se arregla donde nace el problema, no donde se nota.

- Sigue el síntoma hacia atrás hasta el primer punto en que algo quedó mal.
- Una validación extra, un reintento o una espera es arreglo solo si esa situación es legítima. Si no, esconde el problema.
- Si dos arreglos fallaron, el error suele estar en lo que ambos daban por cierto. Escribe ese supuesto y pruébalo antes de un tercero.
- Si hay que parchar por urgencia, dilo y deja anotada la causa pendiente.
