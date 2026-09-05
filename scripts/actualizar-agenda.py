#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Actualiza la banda "Calendario de actividades" de index.html con las
actividades PRÓXIMAS (de hoy en adelante) leídas del Google Calendar de
la iglesia. Solo reemplaza las tarjetas de esa sección; no toca nada más.

Uso:
    python3 scripts/actualizar-agenda.py
    # luego: git add index.html && git commit -m "Actualizar calendario" && git push

El Pastor administra los eventos en Google Calendar; este script solo
"copia" a la web lo que ya está en el calendario.
"""
import re, sys, urllib.request, urllib.parse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# --- Configuración -------------------------------------------------------
CALENDAR_ID = "bd473b9e98a5dad65c9dbfc7660cb589d1afc3a9ed22591588a7532968f1a790@group.calendar.google.com"
TZ = ZoneInfo("America/Santiago")
HTML_FILE = "index.html"

# Retoques cosméticos de texto (opcional). Lo ideal es corregir el texto
# directamente en Google Calendar; esto es solo para ajustes finos.
OVERRIDES = {
    "cierre Mes": "Cierre Mes",   # mayúscula aprobada por Mario
}
MESES = ["", "ENE","FEB","MAR","ABR","MAY","JUN","JUL","AGO","SEP","OCT","NOV","DIC"]
# ------------------------------------------------------------------------


def descargar_ics():
    cid = urllib.parse.quote(CALENDAR_ID)
    url = f"https://calendar.google.com/calendar/ical/{cid}/public/basic.ics"
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")


def parsear(ics):
    ics = ics.replace("\r\n", "\n")
    ics = re.sub(r"\n[ \t]", "", ics)  # des-doblar líneas de continuación
    eventos, cur = [], None
    for ln in ics.split("\n"):
        if ln == "BEGIN:VEVENT":
            cur = {}
        elif ln == "END:VEVENT":
            if cur is not None:
                eventos.append(cur)
            cur = None
        elif cur is not None:
            if ln.startswith("SUMMARY"):
                cur["s"] = ln.split(":", 1)[1].replace("\\,", ",").replace("\\n", " ").strip()
            elif ln.startswith("DTSTART"):
                m = re.search(r":(\d{8})(T(\d{6})(Z)?)?", ln)
                if m:
                    cur["r"] = m.groups()
    return eventos


def proximos(eventos):
    hoy = datetime.now(TZ).date()
    filas = []
    for e in eventos:
        if "r" not in e:
            continue
        d8, _, hms, _z = e["r"]
        y, mo, da = int(d8[:4]), int(d8[4:6]), int(d8[6:8])
        if hms:
            dt = datetime(y, mo, da, int(hms[:2]), int(hms[2:4]), int(hms[4:6]),
                          tzinfo=timezone.utc).astimezone(TZ)
            ld, t = dt.date(), dt.strftime("%H:%M")
        else:
            from datetime import date as _d
            ld, t = _d(y, mo, da), None
        if ld >= hoy:
            filas.append((ld, t, e.get("s", "")))
    filas.sort(key=lambda x: (x[0], x[1] or ""))
    return filas


def limpiar(s):
    s = s.replace(" - ", " · ")
    for a, b in OVERRIDES.items():
        s = s.replace(a, b)
    return s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tarjeta(ld, t, s):
    tline = f'\n            <span class="agenda-ev__time">{t} hrs</span>' if t else ""
    return (f'          <div class="agenda-ev">\n'
            f'            <span class="agenda-ev__date">{ld.day}<em>{MESES[ld.month]}</em></span>\n'
            f'            <span class="agenda-ev__title">{esc(limpiar(s))}</span>{tline}\n'
            f'          </div>\n')


def main():
    filas = proximos(parsear(descargar_ics()))
    if not filas:
        print("No hay actividades próximas en el calendario. No se cambió nada.")
        return
    cards = "".join(tarjeta(*f) for f in filas)
    dup = cards + cards  # dos mitades idénticas: el JS necesita esto para el bucle

    html = open(HTML_FILE, encoding="utf-8").read()
    sa = '          <div class="agenda-band__track">\n'
    ha = '        <p class="agenda__hint">'
    if sa not in html or ha not in html:
        sys.exit("ERROR: no encontré la banda de agenda en index.html (¿cambió la estructura?).")
    i, j = html.index(sa), html.index(ha)
    html = html[:i] + sa + dup + '          </div>\n        </div>\n        ' + html[j:]
    open(HTML_FILE, "w", encoding="utf-8").write(html)

    print(f"OK: {len(filas)} actividades próximas cargadas ({len(filas)*2} tarjetas).")
    for ld, t, s in filas:
        print(f"  {ld.day:>2} {MESES[ld.month]}  {t or 'día':>5}  {limpiar(s)}")


if __name__ == "__main__":
    main()
