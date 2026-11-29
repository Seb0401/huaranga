# Pitch Huaranga v2: 11 láminas, unos 5 min

Abre `index.html` en Chrome o Edge. Todo va en un solo archivo; las fuentes vienen de Google Fonts y, sin conexión, se usan las del sistema.

| Tecla | Acción |
| --- | --- |
| → / ← · espacio · clic · rueda · deslizar | Cambiar de lámina (clic en el 25 % izquierdo: retrocede) |
| N | Notas del expositor, con tiempo de cada lámina |
| F | Pantalla completa |
| Inicio / Fin | Primera / última lámina |
| `index.html#6` | Abrir en la lámina 6 |

Los quipus se dibujan con nudos decimales (convención de Ascher: nudos simples en centenas y decenas, nudo largo en unidades) y con los códigos de color del corpus (W, LB, MB).

## Transiciones

Entre láminas corre una escena que anticipa la siguiente (`scenes` y `PLAN` en el script): cuerdas que caen de la cuerda principal, zoom decimal huaranga → pachaca → chunka, filas que se alinean, baldosas barajadas al azar que dejan paso a la cochinilla del hallazgo, un nudo largo que abre en iris, el libro de cuentas de los archivos, la ventana de la herramienta, un barrido que encuentra el patrón escondido, las dos mitades de lo que afirmamos y lo que no, y las cuerdas que suman 4 000. Si avanzas rápido, la escena se salta.

## Pendiente

- Lámina 8: reemplazar los tres `.pending` por `<img src="...">` dentro de `.win-body` cuando estén las capturas de `web/` (ranking, ficha, laboratorio).
- Integrantes del equipo (láminas 1 y 11) y URL desplegada (lámina 11).
- Bloque B: 1 380 en el dibujo frente a 1 500 en la lámina, por confirmar con los mentores.
- Lámina 7: los 14 tríos encendidos muestran el conteo real; su posición entre los 22 es ilustrativa.

## Publicar en Vercel

La carpeta ya está vinculada al proyecto `huaranga-pitch`. `.vercelignore` deja fuera `.env.local` y `.vercel`.

```sh
cd presentacion/pitch-v2
vercel deploy --prod
```
