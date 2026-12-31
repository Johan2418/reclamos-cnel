"""Lectura de los archivos originales (CSV con distintas codificaciones y ODS)."""
import csv
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

_NS = "{urn:oasis:names:tc:opendocument:xmlns:%s:1.0}"
_T, _X, _O = _NS % "table", _NS % "text", _NS % "office"

_MESES = {"ene": 1, "feb": 2, "mar": 3, "mzo": 3, "abr": 4, "may": 5, "jun": 6, "jno": 6,
          "jul": 7, "jlo": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12}


def normalizar(texto):
    """Minúsculas, sin tildes y sin espacios repetidos: sirve para comparar."""
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(t.lower().split())


def leer_mes(texto, anio_archivo):
    """Convierte 'jul-21', 'Enero', '1/7/2025', '2025-06' o una fecha ISO a 'AAAA-MM'."""
    t = normalizar(texto)
    if m := re.match(r"(\d{4})-(\d{2})", t):
        return f"{m[1]}-{m[2]}"
    if m := re.fullmatch(r"\d{1,2}/(\d{1,2})/(\d{4})", t):  # día/mes/año
        return f"{m[2]}-{int(m[1]):02d}"
    if m := re.fullmatch(r"([a-z]+)(?:-(\d{2}))?", t):
        mes = _MESES.get(m[1][:3])
        if mes:
            return f"{2000 + int(m[2]) if m[2] else anio_archivo}-{mes:02d}"
    return None


def _filas_ods(ruta):
    """Lee la hoja fila a fila; es mucho más rápido que abrirla completa."""
    with zipfile.ZipFile(ruta) as z, z.open("content.xml") as f:
        for _, e in ET.iterparse(f):
            if e.tag != _T + "table-row":
                continue
            fila = []
            for c in e:
                if c.tag not in (_T + "table-cell", _T + "covered-table-cell"):
                    continue
                if c.get(_O + "value-type") in ("float", "currency", "percentage"):
                    v = c.get(_O + "value")
                else:
                    v = c.get(_O + "date-value") or " ".join(
                        "".join(p.itertext()) for p in c.findall(_X + "p"))
                fila += [v or ""] * min(int(c.get(_T + "number-columns-repeated", 1)), 60)
            veces = int(e.get(_T + "number-rows-repeated", 1))
            e.clear()
            if any(fila):
                yield from [fila] * veces


def _filas_csv(ruta):
    datos = ruta.read_bytes()
    texto = datos.decode("cp1252", errors="replace")
    # En cp850 las letras é y ó se ven como '‚' y '¢' si se leen como cp1252.
    if "\u201a" in texto or "\xa2" in texto:
        texto = datos.decode("cp850")
    # Hay filas con comillas sobrantes: "GLR; ";sep-26 -> GLR;sep-26
    texto = re.sub(r'"([A-Z]{3}); "', r"\1", texto)
    for fila in csv.reader(texto.splitlines(), delimiter=";"):
        if any(c.strip() for c in fila):
            yield fila


def leer_filas(ruta):
    ruta = Path(ruta)
    filas = _filas_ods(ruta) if ruta.suffix.lower() == ".ods" else _filas_csv(ruta)
    for fila in filas:
        yield [str(c).strip() for c in fila]


def periodo_del_nombre(ruta):
    """Año y mes del final del nombre: '..._2025ene.csv' da ('2025', 'ene').

    Solo mira lo que sigue al último guion bajo: el prefijo que agrega
    descargar_datos.py a los nombres repetidos puede contener algo como '2031'.
    """
    return re.match(r"(20\d{2})([a-z]*)", Path(ruta).name.lower().rsplit("_", 1)[-1]).groups()


def anio_de(ruta):
    return int(periodo_del_nombre(ruta)[0])
