"""Cálculos de la aplicación a partir de los CSV de datos/procesados.

Repite las reglas de sql/04_analisis.sql para que la aplicación funcione sin PostgreSQL.
"""
from pathlib import Path

import pandas as pd

PROCESADOS = Path(__file__).resolve().parent.parent / "datos" / "procesados"
DESDE, HASTA = "2025-01-01", "2025-11-01"
ANIOS = [2022, 2024, 2025]  # los únicos con enero a noviembre completos
SIN_COMPLETAR = ["BOL", "LRS"]
TODAS = "Todas (sin Bolívar ni Los Ríos)"
FAMILIAS = ["Sin servicio", "Facturación", "Voltaje y fases", "Alumbrado público", "Redes y postes"]


def leer(nombre, **kw):
    return pd.read_csv(PROCESADOS / f"{nombre}.csv", **kw)


def mensual():
    """Una fila por unidad y mes, solo con registros completos."""
    fecha = {"parse_dates": ["mes"]}
    meses = leer("meses", **fecha)
    d = leer("clientes", **fecha).merge(leer("unidades"), on="unidad")
    d = d.merge(meses.loc[meses.calidad == "completo", ["mes"]], on="mes")
    malos = leer("unidades_incompletas", **fecha)[["mes", "unidad"]]
    d = d.merge(malos, on=["mes", "unidad"], how="left", indicator=True)
    d = d[d._merge == "left_only"].drop(columns="_merge")
    total = leer("reclamos_mensual", **fecha).groupby(["mes", "unidad"], as_index=False).reclamos.sum()
    d = d.merge(total, on=["mes", "unidad"], how="left")
    d["reclamos"] = d.reclamos.fillna(0)
    return d


def tasas(m):
    """Reclamos por mil clientes en 2025, con la tasa ajustada de Santa Elena."""
    p = m[m.mes.between(DESDE, HASTA)]
    t = p.groupby(["unidad", "nombre", "latitud", "longitud"], as_index=False).agg(
        reclamos=("reclamos", "sum"), clientes=("clientes", "mean"))
    t["publicada"] = 1000 * t.reclamos / t.clientes
    ste = m[m.unidad == "STE"].set_index("mes").clientes
    factor = ste[pd.Timestamp("2023-12-01")] / ste[pd.Timestamp("2024-01-01")]
    t["ajustada"] = t.publicada.where(t.unidad != "STE", t.publicada / factor)
    return t


def estacionalidad(m, zona=TODAS):
    """Diferencia (%) de cada mes con el promedio de enero a noviembre de su año."""
    d = m[~m.unidad.isin(SIN_COMPLETAR)] if zona == TODAS else m[m.nombre == zona]
    d = d[d.mes.dt.year.isin(ANIOS) & (d.mes.dt.month <= 11)]
    s = d.groupby("mes", as_index=False)[["reclamos", "clientes"]].sum()
    s["anio"], s["mes_num"] = s.mes.dt.year, s.mes.dt.month
    s = s[s.groupby("anio").mes.transform("count") == 11].copy()
    s["tasa"] = 1000 * s.reclamos / s.clientes
    s["diferencia"] = 100 * s.tasa / s.groupby("anio").tasa.transform("mean") - 100
    return s


def familias(m):
    """Peso de cada familia, diferencia con el promedio simple de las zonas y tasa."""
    f = leer("reclamos_mensual", parse_dates=["mes"])
    f = f[f.mes.between(DESDE, HASTA)].merge(m[["mes", "unidad"]], on=["mes", "unidad"])
    n = f.pivot_table(index="unidad", columns="familia", values="reclamos", aggfunc="sum", fill_value=0)
    peso = 100 * n.div(n.sum(axis=1), axis=0)
    zonas = tasas(m).set_index("unidad")
    largo = peso.stack().rename("peso").reset_index()
    largo["diferencia"] = (peso - peso.mean()).stack().to_numpy()
    largo["por_mil"] = (1000 * n.div(zonas.clientes, axis=0)).stack().to_numpy()
    largo["promedio"] = largo.familia.map(peso.mean())
    largo["nombre"] = largo.unidad.map(zonas.nombre)
    return largo[largo.familia.isin(FAMILIAS)]
