"""Descarga los datos abiertos de CNEL EP que usa el proyecto.

Fuente:   https://www.datosabiertos.gob.ec (CNEL EP)
Licencia: Creative Commons con atribución (CC BY 4.0)

Uso:
    python descargar_datos.py                     reclamos y facturación
    python descargar_datos.py --infraestructura   añade infraestructura

No necesita instalar nada. Si se corta, vuelve a ejecutarlo: los archivos
que ya están completos no se descargan otra vez.
"""
import http.client
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

PORTAL = os.environ.get("PORTAL_DATOS", "https://www.datosabiertos.gob.ec")
DESTINO = Path(__file__).resolve().parent / "datos" / "originales"
CONJUNTOS = {
    "reclamos": "reclamos-energia-electrica",
    "facturacion": "facturacion-venta-de-energia-en-mwh-y-usd",
}
if "--infraestructura" in sys.argv:
    CONJUNTOS["infraestructura"] = "infraestructura-electrica"

# Un corte a mitad de la respuesta lanza HTTPException, que no es un OSError.
ERRORES_RED = (OSError, http.client.HTTPException)


def abrir(url):
    p = urlsplit(url)
    url = urlunsplit((p.scheme, p.netloc, quote(unquote(p.path)), p.query, ""))
    pedido = urllib.request.Request(
        url, headers={"User-Agent": "proyecto-reclamos-cnel/1.0 (uso academico)"})
    return urllib.request.urlopen(pedido, timeout=90)


def descargar(url, ruta):
    """Baja a un archivo .parte y lo renombra solo si llegó completo."""
    parcial = ruta.with_name(ruta.name + ".parte")
    for intento in range(1, 4):
        try:
            with abrir(url) as r, open(parcial, "wb") as f:
                esperado = r.headers.get("Content-Length")
                total = 0
                while bloque := r.read(1 << 16):
                    f.write(bloque)
                    total += len(bloque)
            if total == 0 or (esperado and total != int(esperado)):
                raise OSError("la descarga llegó incompleta")
            os.replace(parcial, ruta)
            return total
        except ERRORES_RED as e:
            if intento == 3:
                raise
            print(f"    reintento {intento}: {e}")
            time.sleep(2 * intento)


def main():
    fallos, nuevos, omitidos, peso = [], 0, 0, 0
    for carpeta, conjunto in CONJUNTOS.items():
        print(f"\n== {carpeta} ==")
        try:
            with abrir(f"{PORTAL}/api/3/action/package_show?id={conjunto}") as r:
                recursos = json.load(r)["result"]["resources"]
        except (*ERRORES_RED, ValueError, KeyError) as e:
            print(f"  No se pudo consultar el portal: {e}")
            fallos.append(conjunto)
            continue
        usados = set()
        for rec in recursos:
            nombre = unquote(urlsplit(rec["url"]).path.rsplit("/", 1)[-1])
            nombre = re.sub(r'[<>:"/\\|?*]', "_", nombre)
            # En 2023-T1 el portal publicó "nuevo servicio" en lugar de reclamos.
            if not nombre or (carpeta == "reclamos" and "reclamos" not in nombre.lower()):
                print(f"  omitido (no es de reclamos): {nombre}")
                continue
            # Algún recurso es un enlace a Google Drive, no un archivo.
            if not nombre.lower().endswith((".csv", ".ods", ".xlsx")):
                print(f"  omitido (enlace externo, descárgalo a mano): {rec.get('name')}")
                continue
            if nombre.lower() in usados:
                nombre = f"{rec['id'][:8]}_{nombre}"
            usados.add(nombre.lower())
            # DD = diccionario de datos, PM = metadatos
            es_doc = re.search(r"_(dd|pm)_", nombre, re.I)
            ruta = DESTINO / carpeta / ("documentacion" if es_doc else "") / nombre
            ruta.parent.mkdir(parents=True, exist_ok=True)
            if ruta.exists() and ruta.stat().st_size > 0:
                omitidos += 1
                continue
            try:
                n = descargar(rec["url"], ruta)
                nuevos, peso = nuevos + 1, peso + n
                print(f"  {nombre}  ({n / 1e6:.1f} MB)")
            except ERRORES_RED as e:
                fallos.append(nombre)
                print(f"  FALLÓ {nombre}: {e}")
    print(f"\nDescargados: {nuevos} ({peso / 1e6:.0f} MB) | "
          f"Ya estaban: {omitidos} | Fallidos: {len(fallos)}")
    for f in fallos:
        print("  -", f)
    if not fallos:
        print(f"Listo. Los datos están en {DESTINO}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
