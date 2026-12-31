"""Ejecuta sql/04_analisis.sql y dibuja los gráficos de la fase 2.

Uso:  python src/graficos.py            (guarda los PNG en docs/graficos)
      python src/graficos.py --tablas   (además muestra cada resultado)
"""
import os
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import psycopg
from dotenv import load_dotenv
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "graficos"
FUENTE = "Fuente: CNEL EP, Datos Abiertos Ecuador (CC BY 4.0). Elaboración propia."

TINTA, GRIS, REJILLA, AZUL, NARANJA, AGUA = (
    "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230", "#00b894")
AZULES = LinearSegmentedColormap.from_list("azules", ["#cce3fd", "#6aabf1", "#257de0", "#0e3d7e"])
DIVERGENTE = LinearSegmentedColormap.from_list("div", ["#257de0", "#efefef", "#dc3c3d"])
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov"]


def conectar():
    """Conexión de solo lectura con los datos de .env."""
    load_dotenv(RAIZ / ".env")
    try:
        return psycopg.connect(
            host=os.getenv("PGHOST", "localhost"), port=os.getenv("PGPORT", "5432"),
            dbname=os.getenv("PGDATABASE", "reclamos_cnel"),
            user=os.getenv("PGUSER", "postgres"), password=os.getenv("PGPASSWORD"),
            options="-c default_transaction_read_only=on")
    except psycopg.OperationalError as e:
        sys.exit(f"No se pudo conectar a PostgreSQL. Revisa el archivo .env.\n{e}")


def consultar():
    """Devuelve {nombre: DataFrame} con todos los bloques del archivo SQL."""
    texto = (RAIZ / "sql" / "04_analisis.sql").read_text(encoding="utf-8")
    partes = re.split(r"^-- nombre: (\w+)\s*$", texto, flags=re.M)
    datos = {}
    with conectar() as conexion, conexion.cursor() as cur:
        cur.execute(partes[0])
        for nombre, sql in zip(partes[1::2], partes[2::2]):
            cur.execute(sql)
            df = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
            for col in df.columns.difference(["nombre", "unidad", "familia"]):
                df[col] = pd.to_numeric(df[col])
            datos[nombre] = df
    return datos


def lienzo(titulo, subtitulo, alto, nota=""):
    fig, ax = plt.subplots(figsize=(9, alto))
    fig.text(0.02, 1 - 0.30 / alto, titulo, size=15, weight="bold", color=TINTA, va="center")
    fig.text(0.02, 1 - 0.62 / alto, subtitulo, size=10.5, color=GRIS, va="center")
    fig.text(0.02, 0.12 / alto, (nota + "\n" if nota else "") + FUENTE, size=8.5, color=GRIS, va="bottom")
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.tick_params(length=0, colors=GRIS, labelsize=10)
    ax.set_axisbelow(True)
    return fig, ax


def guardar(fig, nombre):
    fig.savefig(SALIDA / nombre, dpi=160, facecolor="white")
    plt.close(fig)


def grafico_tasa(d):
    df = d["tasa_2025"].iloc[::-1]
    ajustado = d["santa_elena_escenario"].por_mil_ajustado[0]
    fig, ax = lienzo("Santa Elena y Sucumbíos encabezan los reclamos por cliente",
                     "Reclamos por cada mil clientes, enero a noviembre de 2025", 5.6,
                     "* Santa Elena perdió un 25 % de clientes en enero de 2024. La línea marca su tasa si los conservara.")
    ax.barh(df.nombre, df.por_mil, height=0.58, color=AZUL)
    for i, v in enumerate(df.por_mil):
        ax.text(v + 4, i, f"{v:.0f}", va="center", color=TINTA, size=10)
    y = list(df.unidad).index("STE")
    ax.plot([ajustado] * 2, [y - 0.4, y + 0.4], color=TINTA, lw=2)
    ax.text(ajustado - 5, y, f"ajustada: {ajustado:.0f}", va="center", ha="right", color="white", size=9.5)
    ax.set_yticks(range(len(df)), [n + (" *" if u == "STE" else "") for n, u in zip(df.nombre, df.unidad)],
                  color=TINTA)
    ax.set_xticks([])
    ax.set_xlim(0, 350)
    fig.subplots_adjust(left=0.18, right=0.97, top=0.84, bottom=0.12)
    guardar(fig, "1_tasa_por_zona.png")


def grafico_estacionalidad(d):
    df = d["estacionalidad"]
    fig, ax = lienzo("Los reclamos suben entre febrero y abril",
                     "Diferencia de cada mes con el promedio de enero a noviembre de su año (reclamos por cliente)", 5.2,
                     "Solo años con los 11 meses completos. Sin Bolívar ni Los Ríos, que tienen meses incompletos.")
    ax.axhline(0, color=GRIS, lw=1.5, ls=(0, (6, 4)))
    for (anio, g), color in zip(df.groupby("anio"), [AZUL, NARANJA, AGUA]):
        ax.plot(g.mes_num, g.dif_pct, color=color, lw=2, marker="o", ms=7, mec="white", mew=1.5, label=str(anio))
    ax.set_xticks(range(1, 12), MESES)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:+.0f} %" if v else "promedio")
    ax.grid(axis="y", color=REJILLA, lw=0.8)
    ax.legend(frameon=False, ncols=3, loc="upper right", labelcolor=TINTA)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.83, bottom=0.17)
    guardar(fig, "2_estacionalidad.png")


def grafico_familias(d):
    df = d["familias"]
    orden = ["Sin servicio", "Facturación", "Voltaje y fases", "Alumbrado público", "Redes y postes"]
    m = df.pivot(index="nombre", columns="familia", values="diferencia")[orden]
    m = m.sort_values("Sin servicio", ascending=False)
    media = df.drop_duplicates("familia").set_index("familia").promedio
    fig, ax = lienzo("En qué se diferencia cada zona del promedio",
                     "Peso de cada tipo de reclamo menos el promedio de las 11 zonas, en puntos porcentuales (ene-nov 2025)",
                     6.4, "Rojo: pesa más que en el promedio. Azul: pesa menos. "
                     "Se omiten tres familias que suman menos del 1 % en promedio.")
    norma = TwoSlopeNorm(0, -20, 20)
    ax.pcolormesh(m.values, cmap=DIVERGENTE, norm=norma, edgecolors="white", linewidth=2)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.iat[i, j]
            ax.text(j + 0.5, i + 0.5, f"{v:+.1f}", ha="center", va="center", size=10,
                    color="white" if abs(v) > 12 else TINTA)
    ax.set_yticks([i + 0.5 for i in range(len(m))], m.index, color=TINTA)
    ax.set_xticks([j + 0.5 for j in range(len(orden))],
                  [f"{f}\n(prom. {media[f]:.1f} %)" for f in orden], color=TINTA)
    ax.xaxis.tick_top()
    ax.invert_yaxis()
    fig.subplots_adjust(left=0.18, right=0.98, top=0.79, bottom=0.10)
    guardar(fig, "3_diferencias_por_zona.png")


def grafico_mapa(d):
    df = d["mapa"]
    # Desplazamiento de cada etiqueta (puntos) para que no choquen cerca de Guayaquil.
    etiqueta = {"GLR": (-14, 12, "right"), "GYE": (0, -21, "center"), "MLG": (14, 0, "left"),
                "LRS": (14, 1, "left"), "BOL": (13, 9, "left"),
                "STE": (0, 20, "center"), "SUC": (0, 20, "center")}
    fig, ax = lienzo("Dónde se reclama más por cliente",
                     "Reclamos por cada mil clientes, enero a noviembre de 2025", 7.4,
                     "Cada punto es la ciudad de referencia de la unidad, no su área; posición aproximada.\n"
                     "* Tasa posiblemente inflada por el cambio de clientes de enero de 2024.")
    p = ax.scatter(df.longitud, df.latitud, c=df.por_mil, cmap=AZULES, vmin=100, vmax=330,
                   s=230, edgecolors="white", linewidths=2, zorder=3)
    for f in df.itertuples():
        dx, dy, ha = etiqueta.get(f.unidad, (13, 0, "left"))
        ax.annotate(f"{f.nombre}{' *' if f.unidad == 'STE' else ''}: {f.por_mil:.0f}",
                    (f.longitud, f.latitud), (dx, dy), textcoords="offset points",
                    ha=ha, va="center", size=10, color=TINTA)
    ax.set_xlim(-81.6, -75.9)
    ax.set_ylim(-3.7, 1.4)
    ax.set_aspect("equal")
    ax.grid(color=REJILLA, lw=0.8)
    ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}° O")
    ax.yaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}°" + (" N" if v > 0 else " S" if v < 0 else ""))
    barra = fig.colorbar(p, ax=ax, shrink=0.45, pad=0.02)
    barra.outline.set_visible(False)
    barra.ax.tick_params(length=0, colors=GRIS)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.12)
    guardar(fig, "4_mapa.png")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    datos = consultar()
    if "--tablas" in sys.argv:
        for nombre, df in datos.items():
            print(f"\n== {nombre}\n{df.to_string(index=False)}")
    for dibujar in (grafico_tasa, grafico_estacionalidad, grafico_familias, grafico_mapa):
        dibujar(datos)
    print(f"Listo: 4 gráficos en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
