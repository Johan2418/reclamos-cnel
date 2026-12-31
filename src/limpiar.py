"""Fase 1: convierte los archivos originales en tablas limpias.

Uso:  python src/limpiar.py
Entrada:  datos/originales/{reclamos,facturacion}
Salida:   datos/procesados/*.csv  y  docs/informe_calidad.md
"""
import re
import sys
from pathlib import Path

import pandas as pd

from catalogos import (ALIAS_UNIDAD, CAMBIO_SISTEMA, CLASIFICACIONES, ESTADOS,
                       MESES_ESPECIALES, REVISADO_HASTA, TIPOS, UNIDADES, UNIDADES_INCOMPLETAS)
from lectura import anio_de, leer_filas, leer_mes, normalizar, periodo_del_nombre

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN, SALIDA = RAIZ / "datos" / "originales", RAIZ / "datos" / "procesados"
COLUMNAS = ["id_tramite", "unidad", "mes", "estado", "tipo", "clasificacion"]


def archivos(carpeta):
    excel = [p.name for p in (ORIGEN / carpeta).glob("*") if p.suffix.lower() == ".xlsx"]
    if excel:
        sys.exit(f"Hay datos en Excel que no se leerían: {excel}. Guárdalos como .csv (separado por ;) u .ods")
    lista = sorted(p for p in (ORIGEN / carpeta).glob("*") if p.suffix.lower() in (".csv", ".ods"))
    if not lista:
        sys.exit(f"No hay archivos en {ORIGEN / carpeta}. Ejecuta antes descargar_datos.py")
    return lista


def traducir(serie, funcion, nombre):
    """Aplica la equivalencia a cada valor distinto y se detiene si aparece uno nuevo."""
    mapa = {v: funcion(v) for v in serie.unique()}
    nuevos = [v for v, r in mapa.items() if r is None]
    if nuevos:
        sys.exit(f"Valores sin equivalencia en '{nombre}': {nuevos}. Agrégalos en catalogos.py")
    return serie.map(mapa)


def codigo_unidad(v):
    return v if v in UNIDADES else ALIAS_UNIDAD.get(normalizar(v))


def limpiar_reclamos(notas):
    partes, resumen = [], []
    for ruta in archivos("reclamos"):
        filas = leer_filas(ruta)
        next(filas)  # encabezado
        d = pd.DataFrame([(f + [""] * 6)[:6] for f in filas], columns=COLUMNAS)
        sin_unidad = int((d["unidad"] == "").sum())
        notas["sin_unidad"] += sin_unidad
        d = d[d["unidad"] != ""].copy()
        anio = anio_de(ruta)
        d["unidad"] = traducir(d["unidad"], codigo_unidad, "unidad")
        d["mes"] = traducir(d["mes"], lambda v: leer_mes(v, anio), "mes")
        d["estado"] = traducir(d["estado"], lambda v: ESTADOS.get(normalizar(v)), "estado")
        d["tipo"] = traducir(d["tipo"], lambda v: TIPOS.get(normalizar(v)), "tipo")
        clave = traducir(d["clasificacion"], lambda v: CLASIFICACIONES.get(normalizar(v)), "clasificacion")
        d["clasificacion"], d["familia"] = clave.str[0], clave.str[1]
        # "Daño de equipos" suele venir sin clasificación: el tipo ya lo dice todo.
        vacio = (d["tipo"] == "Daño de equipos") & (d["clasificacion"] == "Sin clasificar")
        d.loc[vacio, ["clasificacion", "familia"]] = "Daño de equipos"
        d["id_tramite"] = d["id_tramite"].astype("int64")
        resumen.append((ruta.name, len(d) + sin_unidad, ", ".join(sorted(d["mes"].unique()))))
        partes.append(d.astype({c: "category" for c in d.columns if c != "id_tramite"}))
        print(f"  {ruta.name}: {len(d):,}")
    r = pd.concat([p.astype({c: "object" for c in p.columns if c != "id_tramite"}) for p in partes])
    notas["leidos"] = len(r) + notas["sin_unidad"]
    # Un trámite pendiente puede volver a salir en el trimestre siguiente.
    # Se queda el mes en que apareció por primera vez y el estado más reciente.
    r = r.sort_values("mes", kind="stable")
    primero = r.drop_duplicates("id_tramite").set_index("id_tramite")["mes"]
    notas["repetidos"] = len(r) - len(primero)
    r = r.drop_duplicates("id_tramite", keep="last").reset_index(drop=True)
    r["mes"] = r["id_tramite"].map(primero)
    return r, resumen


def numero_clientes(v):
    """Los clientes son enteros, así que '9.771', '9,771' y 9.771 significan 9771.

    Devuelve None si el valor no puede ser un número de clientes.
    """
    v = v.replace(" ", "")
    if v in ("", "-"):
        return 0
    if re.fullmatch(r"\d+", v):
        return int(v)
    if re.fullmatch(r"\d{1,3}([.,]\d{3}){2,}", v):
        return int(re.sub(r"[.,]", "", v))
    if re.fullmatch(r"\d{1,3}[.,]\d+", v):
        x = float(v.replace(",", ".")) * 1000
        return round(x) if abs(x - round(x)) < 1e-6 else None
    return None


def limpiar_clientes(meses, notas):
    registros = []
    for ruta in archivos("facturacion"):
        filas = leer_filas(ruta)
        cab = next(filas)
        cols = {}
        for i, c in enumerate(cab):
            if m := re.fullmatch(r"Clientes[_ ]([A-Z]+)", c):
                cols[i] = codigo_unidad(m[1])
        suma, invalidos = {}, set()
        for f in filas:
            mes = leer_mes(f[0], anio_de(ruta))
            if mes is None:
                continue
            for i, u in cols.items():
                n = numero_clientes(f[i]) if i < len(f) else 0
                if n is None:
                    invalidos.add(mes)
                else:
                    suma[mes, u] = suma.get((mes, u), 0) + n
        for mes in sorted(invalidos):
            notas["clientes"].append(f"`{ruta.name}`: {mes} descartado, trae decimales en los clientes.")
        esperado = f"{anio_de(ruta)}-{_mes_del_nombre(ruta):02d}"
        contenido = sorted({m for m, _ in suma})
        if esperado not in contenido:
            notas["clientes"].append(f"`{ruta.name}`: su contenido es de {', '.join(contenido)}; se usó ese mes.")
        registros += [(m, u, n, ruta.name) for (m, u), n in suma.items() if m not in invalidos]
    c = pd.DataFrame(registros, columns=["mes", "unidad", "clientes", "archivo"])
    # Si un mes está en varios archivos, se usa el que tiene más clientes en total.
    total = c.groupby(["mes", "archivo"])["clientes"].sum().reset_index()
    mejor = total.sort_values("clientes").drop_duplicates("mes", keep="last")
    c = c.merge(mejor[["mes", "archivo"]])
    t = c.pivot(index="mes", columns="unidad", values="clientes").reindex(meses).astype(float)
    # Una unidad no puede quedarse sin clientes ni saltar más de 5 % de un mes a otro.
    referencia = t.where(t > 0).rolling(7, center=True, min_periods=1).median()
    raro = t.notna() & ((t / referencia - 1).abs() > 0.05)
    for mes, u in raro.stack()[lambda s: s].index:
        notas["clientes"].append(
            f"{mes} {u}: {t.at[mes, u]:,.0f} clientes frente a unos {referencia.at[mes, u]:,.0f} habituales; se estimó.")
    t = t.mask(raro)
    estimado = t.isna()
    t = t.interpolate(limit_direction="both").round().astype("int64")
    largo = t.stack().rename("clientes").reset_index()
    largo["estimado"] = estimado.stack().values
    # Un cambio de nivel que se mantiene no es un error: hay que saber que existe.
    cambio = t.pct_change()
    for mes, u in cambio.stack()[lambda s: s.abs() > 0.10].index:
        notas["clientes"].append(
            f"**{mes} {u}: cambio de nivel de {cambio.at[mes, u]:+.0%} que se mantiene.** Es posible que "
            "se hayan reasignado clientes a otra unidad; las tasas de antes y después no son comparables.")
    notas["meses_estimados"] = [m for m in meses if estimado.loc[m].all()]
    return largo


def _mes_del_nombre(ruta):
    return int(leer_mes(periodo_del_nombre(ruta)[1], 2000)[-2:])


def tabla_meses(r):
    if r["mes"].max() > REVISADO_HASTA:
        sys.exit(f"Hay meses posteriores a {REVISADO_HASTA} sin revisar. Comprueba que estén completos, anota los "
                 "que no en MESES_ESPECIALES y actualiza REVISADO_HASTA en catalogos.py")
    rango = pd.period_range(r["mes"].min(), r["mes"].max(), freq="M").astype(str)
    presentes = set(r["mes"])
    filas = []
    for m in rango:
        if m not in presentes:
            calidad, nota = "sin datos", "CNEL EP no publicó este trimestre de reclamos en el portal."
        else:
            calidad, nota = MESES_ESPECIALES.get(m, ("completo", ""))
        filas.append((m, calidad, "nuevo" if m >= CAMBIO_SISTEMA else "anterior", nota))
    return pd.DataFrame(filas, columns=["mes", "calidad", "sistema", "nota"])


def comprobar(r, mensual, clientes, meses, notas):
    """Si algo de esto falla, el resultado no es confiable y no se guarda."""
    assert r["id_tramite"].is_unique
    assert not r.isna().any().any()
    assert len(r) + notas["repetidos"] + notas["sin_unidad"] == notas["leidos"]
    assert mensual["reclamos"].sum() == len(r)
    assert set(r["unidad"]) == set(UNIDADES)
    assert len(clientes) == len(meses) * len(UNIDADES) and (clientes["clientes"] > 0).all()


def informe(r, meses, clientes, resumen, notas):
    n = f"{len(r):,}".replace(",", ".")
    por_mes = r.groupby("mes").size()
    lineas = ["# Informe de calidad de los datos", "",
              "Generado por `src/limpiar.py`. No lo edites a mano.", "",
              f"- Registros leídos: {notas['leidos']:,}".replace(",", "."),
              f"- Trámites repetidos entre archivos: {notas['repetidos']}",
              f"- Descartados por no tener unidad de negocio: {notas['sin_unidad']}",
              f"- **Reclamos finales: {n}**",
              f"- Periodo: {meses['mes'].iloc[0]} a {meses['mes'].iloc[-1]}", "",
              "## Meses con problemas", "", "| Mes | Calidad | Reclamos | Motivo |", "|---|---|---|---|"]
    for f in meses[meses["calidad"] != "completo"].itertuples():
        lineas.append(f"| {f.mes} | {f.calidad} | {por_mes.get(f.mes, 0):,} | {f.nota} |".replace(",", ".", 1))
    lineas += ["", "## Unidades con registros incompletos", ""]
    lineas += [f"- **{u}, {d} a {h}:** {motivo}" for u, d, h, motivo in UNIDADES_INCOMPLETAS]
    lineas += ["", f"Desde {CAMBIO_SISTEMA} cambian los códigos de trámite y las clasificaciones. "
               "Para comparar con años anteriores usa la columna `familia`, no `clasificacion`.", "",
               "## Clientes por unidad", "",
               f"Meses estimados por interpolación: {', '.join(notas['meses_estimados']) or 'ninguno'}.", ""]
    lineas += [f"- {t}" for t in notas["clientes"]]
    lineas += ["", "## Archivos de reclamos leídos", "", "| Archivo | Registros | Meses |", "|---|---|---|"]
    lineas += [f"| {a} | {k:,} | {m} |".replace(",", ".", 1) for a, k, m in resumen]
    (RAIZ / "docs").mkdir(exist_ok=True)
    (RAIZ / "docs" / "informe_calidad.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main():
    notas = {"sin_unidad": 0, "clientes": []}
    print("Leyendo reclamos...")
    r, resumen = limpiar_reclamos(notas)
    meses = tabla_meses(r)
    print("Leyendo clientes...")
    clientes = limpiar_clientes(list(meses["mes"]), notas)

    clasif = (r[["tipo", "familia", "clasificacion"]].drop_duplicates()
              .sort_values(["tipo", "familia", "clasificacion"]).reset_index(drop=True))
    clasif.insert(0, "clasificacion_id", clasif.index + 1)
    r = r.merge(clasif, on=["tipo", "familia", "clasificacion"])
    mensual = (r.groupby(["mes", "unidad", "tipo", "familia", "clasificacion"])
               .size().rename("reclamos").reset_index())
    comprobar(r, mensual, clientes, meses, notas)

    SALIDA.mkdir(parents=True, exist_ok=True)
    unidades = pd.DataFrame([(k, *v) for k, v in UNIDADES.items()],
                            columns=["unidad", "nombre", "ciudad_referencia", "latitud", "longitud"])
    fecha = lambda d: d.assign(mes=d["mes"] + "-01")
    guardar = lambda d, nombre: d.to_csv(SALIDA / nombre, index=False, encoding="utf-8", lineterminator="\n")
    guardar(unidades, "unidades.csv")
    guardar(fecha(meses), "meses.csv")
    incompletas = pd.DataFrame([(m, u, motivo) for u, desde, hasta, motivo in UNIDADES_INCOMPLETAS
                                for m in meses["mes"] if desde <= m <= hasta],
                               columns=["mes", "unidad", "motivo"])
    guardar(fecha(incompletas), "unidades_incompletas.csv")
    guardar(clasif, "clasificaciones.csv")
    guardar(fecha(clientes)[["mes", "unidad", "clientes", "estimado"]], "clientes.csv")
    guardar(fecha(mensual), "reclamos_mensual.csv")
    guardar(fecha(r)[["id_tramite", "unidad", "mes", "estado", "clasificacion_id"]]
            .sort_values("id_tramite"), "reclamos.csv.gz")
    informe(r, meses, clientes, resumen, notas)
    print(f"\nListo: {len(r):,} reclamos en {SALIDA}")
    print("Revisa docs/informe_calidad.md")


if __name__ == "__main__":
    main()
