"""Carga las tablas limpias en PostgreSQL.

Uso:  python src/cargar.py
Lee la conexión del archivo .env (mira .env.example). Todo ocurre en una sola
transacción: si algo falla, la base queda como estaba.
"""
import gzip
import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
DATOS, SQL = RAIZ / "datos" / "procesados", RAIZ / "sql"
TABLAS = [("unidades", "unidades.csv"), ("meses", "meses.csv"),
          ("unidades_incompletas", "unidades_incompletas.csv"),
          ("clasificaciones", "clasificaciones.csv"), ("clientes", "clientes.csv"),
          ("reclamos", "reclamos.csv.gz")]


def main():
    load_dotenv(RAIZ / ".env")
    faltan = [a for _, a in TABLAS if not (DATOS / a).exists()]
    if faltan:
        sys.exit(f"Faltan {faltan}. Ejecuta antes: python src/limpiar.py")
    try:
        conexion = psycopg.connect(
            host=os.getenv("PGHOST", "localhost"), port=os.getenv("PGPORT", "5432"),
            dbname=os.getenv("PGDATABASE", "reclamos_cnel"),
            user=os.getenv("PGUSER", "postgres"), password=os.getenv("PGPASSWORD"))
    except psycopg.OperationalError as e:
        sys.exit(f"No se pudo conectar a PostgreSQL. Revisa el archivo .env.\n{e}")
    with conexion, conexion.cursor() as cur:
        cur.execute((SQL / "01_esquema.sql").read_text(encoding="utf-8"))
        for tabla, archivo in TABLAS:
            ruta = DATOS / archivo
            abrir = gzip.open if ruta.suffix == ".gz" else open
            with abrir(ruta, "rb") as f, cur.copy(
                    f"COPY cnel.{tabla} FROM STDIN WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')") as copia:
                while bloque := f.read(1 << 20):
                    copia.write(bloque)
            total = cur.execute(f"SELECT count(*) FROM cnel.{tabla}").fetchone()[0]
            print(f"  {tabla}: {total:,}")
        cur.execute((SQL / "02_vistas.sql").read_text(encoding="utf-8"))
        a, b = cur.execute("SELECT (SELECT count(*) FROM cnel.reclamos), "
                           "(SELECT sum(reclamos) FROM cnel.v_mensual)").fetchone()
        if a != b:
            raise RuntimeError(f"Los totales no cuadran: {a} y {b}")
    conexion.close()
    print("Listo: esquema 'cnel' cargado.")


if __name__ == "__main__":
    main()
