# Seguridad

Aplica solo lo que el cambio toca. Si el proyecto o la empresa tiene reglas propias, mandan cuando son más estrictas; si chocan con estas, dilo.

## Al escribir o revisar código

| Si el cambio… | Comprueba que… |
| --- | --- |
| recibe datos de fuera (formulario, API, archivo, URL) | se validan en el servidor: tipo, tamaño y valores permitidos |
| arma SQL, comandos, HTML o rutas de archivo | los datos van como parámetros o escapados por la herramienta, nunca concatenados; una ruta no puede salir de su carpeta |
| muestra o modifica datos de alguien | el servidor revisa la sesión y que ese usuario pueda acceder a ese registro, no solo que haya iniciado sesión |
| pide una URL que entregó otra persona | solo llega a destinos permitidos, no a la red interna |
| guarda contraseñas, cifra o crea tokens | usa la biblioteca estándar del proyecto, no algo hecho a mano |
| escribe registros o mensajes de error | no incluyen claves, tokens ni datos personales, y el usuario no ve detalles internos |
| usa datos de personas | pide y guarda solo los necesarios; las pruebas usan datos inventados |

Prueba también el caso prohibido: otro usuario, sin sesión o con una entrada maliciosa. Solo en local o en un ambiente de pruebas, nunca contra producción.

## Al agregar una dependencia

1. Mira si basta con lo que el proyecto ya tiene.
2. Confirma el nombre exacto en su sitio oficial, que siga mantenida y que no sea una imitación.
3. Corre el auditor del ecosistema (`npm audit`, `pip-audit` u otro) y sube el archivo de versiones fijas. Si no hay auditor, dilo; no instales uno sin que lo pidan.

## Secretos

- Van en variables de entorno o en el gestor de secretos, nunca en el código, los ejemplos ni las pruebas.
- Antes de subir, revisa la diferencia y también cada commit de la rama: borrar un secreto en un commit posterior no lo quita del historial.

**Si encuentras uno expuesto:**

1. No lo copies en la respuesta, el PR ni un ticket: di archivo, línea y tipo de clave.
2. Si aún no se subió, sácalo de los commits locales antes del push.
3. Si ya se subió, dalo por filtrado aunque el repo sea privado. Avisa de inmediato y pide a la persona que lo revoque y cree otro: eso va primero, porque borrarlo no basta.
4. Después cambia el código para leerlo desde fuera. Reescribir el historial requiere confirmación.

## Al informar

Cada hallazgo dice quién podría aprovecharlo, cómo y qué obtendría. Sin eso, márcalo como sospecha. Si es grave y el repo es público, no lo describas en un PR ni un issue: díselo solo a la persona.
