# Actualizar el calendario de la web

La sección **"Calendario de actividades"** de `index.html` muestra las
actividades **próximas** (de hoy en adelante) tomadas del Google Calendar
de la iglesia.

## Para actualizarlo (proceso manual)

1. **Edita los eventos en Google Calendar** (agrega, corrige o borra las
   actividades). Ese calendario es la fuente de la verdad.
2. Ejecuta el script, que copia las fechas a la web:
   ```bash
   python3 scripts/actualizar-agenda.py
   ```
3. Publica los cambios:
   ```bash
   git add index.html && git commit -m "Actualizar calendario" && git push
   ```
4. En 1–2 minutos se ve en https://mortegax.github.io/iglesia-pichi-pelluco/#calendario

> El script solo reemplaza las tarjetas de esa sección; no toca nada más.
> Las horas se convierten automáticamente a hora de Chile.

Mario: si no quieres hacer esto a mano, solo pídele a Claude
**"actualiza el calendario del sitio"** y lo hace por ti.
