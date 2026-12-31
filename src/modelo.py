"""Predice los reclamos de cada unidad para el mes siguiente y compara con dos referencias.

Uso:  python src/modelo.py

1. Elige el modelo con los meses de 2024.
2. Lo evalúa con 2025, sin volver a ajustar nada.
Para predecir un mes se entrena solo con meses anteriores a él.
Los meses que no son 'completo' no se usan ni como dato ni como resultado.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from graficos import AZUL, GRIS, NARANJA, RAIZ, REJILLA, TINTA, conectar, guardar, lienzo

SEMILLA = 7
VALIDACION = ("2024-01", "2024-11")
PRUEBA = ("2025-01", "2025-11")
SISTEMA_NUEVO = ("2026-04", "2026-08")
REFERENCIAS = {"mes_anterior": "Repetir el mes anterior",
               "mismo_mes": "Repetir el mismo mes del año anterior"}


def leer():
    with conectar() as con:
        filas = con.execute("SELECT mes, unidad, nombre, calidad, reclamos FROM cnel.v_mensual").fetchall()
    df = pd.DataFrame(filas, columns=["mes", "unidad", "nombre", "calidad", "reclamos"])
    df["mes"] = pd.PeriodIndex(pd.to_datetime(df.mes), freq="M")
    df["reclamos"] = df.reclamos.astype(float).where(df.calidad == "completo")
    return df.drop(columns="calidad").sort_values(["unidad", "mes"], ignore_index=True)


def crear_variables(df):
    """Una fila por unidad y mes. Todo se calcula con meses anteriores al que se predice."""
    partes = []
    for _, g in df.groupby("unidad"):
        g = g.set_index("mes").asfreq("M")
        log = np.log(g.reclamos)
        previo = log.shift(1)
        g["mes_anterior"] = g.reclamos.shift(1)
        g["mismo_mes"] = g.reclamos.shift(12)
        # Nivel reciente: media de los 3 últimos meses válidos, aunque haya huecos.
        validos = log.dropna()
        g["nivel"] = validos.rolling(3).mean().reindex(g.index).ffill().shift(1)
        g["ultimo"] = log.ffill().shift(1) - g.nivel
        g["anual"] = previo.rolling(12, min_periods=6).mean() - g.nivel
        g["hace_un_anio"] = log.shift(12) - g.nivel
        g["salto_un_anio"] = log.shift(12) - log.shift(13).rolling(3, min_periods=2).mean()
        partes.append(g.reset_index())
    x = pd.concat(partes, ignore_index=True)
    angulo = 2 * np.pi * x.mes.dt.month / 12
    for k in (1, 2):
        x[f"sen{k}"], x[f"cos{k}"] = np.sin(k * angulo), np.cos(k * angulo)
    return x


NUMERICAS = ["ultimo", "anual", "hace_un_anio", "salto_un_anio", "sen1", "cos1", "sen2", "cos2"]


def matriz(x, por_zona=False):
    m = x[NUMERICAS].copy()
    for c in ("anual", "hace_un_anio", "salto_un_anio"):
        m[f"falta_{c}"] = m[c].isna().astype(float)
    m = m.fillna(0.0)
    zonas = pd.get_dummies(x.unidad, dtype=float)
    m = pd.concat([m, zonas], axis=1)
    if por_zona:  # permite que cada zona tenga su propia temporada alta
        for z in zonas:
            for c in ("sen1", "cos1"):
                m[f"{z}_{c}"] = zonas[z] * x[c]
    return m


# nombre: (constructor, ¿temporada por zona?)
CANDIDATOS = {
    "Ridge (alfa 10)": (lambda: make_pipeline(StandardScaler(), Ridge(alpha=10)), False),
    "Ridge (alfa 50)": (lambda: make_pipeline(StandardScaler(), Ridge(alpha=50)), False),
    "Ridge por zona (alfa 10)": (lambda: make_pipeline(StandardScaler(), Ridge(alpha=10)), True),
    "Ridge por zona (alfa 50)": (lambda: make_pipeline(StandardScaler(), Ridge(alpha=50)), True),
    "Bosque aleatorio": (lambda: RandomForestRegressor(
        200, min_samples_leaf=5, max_features=0.5, random_state=SEMILLA, n_jobs=4), False),
    "Gradient boosting": (lambda: HistGradientBoostingRegressor(
        loss="absolute_error", max_iter=120, learning_rate=0.05, max_leaf_nodes=8,
        min_samples_leaf=15, random_state=SEMILLA), False),
}


def predecir(x, nombre, periodo):
    """Predice cada mes del periodo entrenando solo con los meses anteriores."""
    crear, por_zona = CANDIDATOS[nombre]
    m = matriz(x, por_zona)
    usable = x.reclamos.notna() & x.nivel.notna()
    y = np.log(x.reclamos) - x.nivel  # se predice el cambio respecto al nivel reciente
    salida = pd.Series(np.nan, index=x.index)
    for mes in pd.period_range(*periodo, freq="M"):
        entrena, evalua = usable & (x.mes < mes), usable & (x.mes == mes)
        if evalua.any():
            modelo = crear().fit(m[entrena], y[entrena])
            salida[evalua] = np.exp(modelo.predict(m[evalua]) + x.nivel[evalua])
    return salida


def comparables(x, periodo):
    """Filas en las que existen el dato real y las dos referencias."""
    dentro = x.mes.between(pd.Period(periodo[0]), pd.Period(periodo[1]))
    return x[dentro & x[["reclamos", *REFERENCIAS]].notna().all(axis=1)].copy()


def errores(t, columnas):
    filas = {}
    for c in columnas:
        e = (t[c] - t.reclamos).abs()
        filas[c] = {"error_medio": e.mean(), "error_pct": 100 * e.sum() / t.reclamos.sum()}
    return pd.DataFrame(filas).T


def intervalo(t, referencia, n=5000):
    """Mejora del modelo (%) e intervalo del 95 % remuestreando meses completos."""
    a = t.assign(m=(t.modelo - t.reclamos).abs(), r=(t[referencia] - t.reclamos).abs())
    s = a.groupby("mes")[["m", "r"]].sum().to_numpy()
    i = np.random.default_rng(SEMILLA).integers(0, len(s), (n, len(s)))
    b = s[i].sum(axis=1)
    return 100 * (1 - s[:, 0].sum() / s[:, 1].sum()), *np.percentile(100 * (1 - b[:, 0] / b[:, 1]), [2.5, 97.5])


def grafico(t):
    r = errores(t, ["modelo", *REFERENCIAS]).error_pct
    g = t.groupby("mes")[["reclamos", "modelo", "mes_anterior"]].sum()
    fig, ax = lienzo("Reclamos reales y predichos en 2025",
                     "Suma de las zonas comparables de cada mes; cada predicción usa solo meses anteriores", 5.2,
                     f"Error porcentual por zona: modelo {r['modelo']:.1f} %, mes anterior {r['mes_anterior']:.1f} %, "
                     f"mismo mes del año anterior {r['mismo_mes']:.1f} %.")
    eje = range(len(g))
    ax.plot(eje, g.mes_anterior, color="#b0b0b0", lw=2, label="Repetir el mes anterior")
    ax.plot(eje, g.reclamos, color=AZUL, lw=2, marker="o", ms=7, mec="white", mew=1.5, label="Real")
    ax.plot(eje, g.modelo, color=NARANJA, lw=2, marker="o", ms=7, mec="white", mew=1.5, label="Modelo")
    abrev = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
    ax.set_xticks(eje, [abrev[p.month - 1] for p in g.index])
    ax.set_ylim(0, g.to_numpy().max() * 1.15)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
    ax.grid(axis="y", color=REJILLA, lw=0.8)
    ax.legend(frameon=False, ncols=3, loc="lower left", labelcolor=TINTA)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.83, bottom=0.17)
    guardar(fig, "5_prediccion_2025.png")


def informar(titulo, t):
    print(f"\n== {titulo}: {len(t)} filas, {t.mes.nunique()} meses ({t.mes.min()} a {t.mes.max()})")
    e = errores(t, ["modelo", *REFERENCIAS])
    print(e.round(1).to_string())
    return e.error_pct


def main():
    x = crear_variables(leer())

    v = comparables(x, VALIDACION)
    for nombre in CANDIDATOS:
        v[nombre] = predecir(x, nombre, VALIDACION)
    tabla = errores(v, [*CANDIDATOS, *REFERENCIAS]).sort_values("error_medio")
    print(f"== Elección con 2024: {len(v)} filas, {v.mes.nunique()} meses ({v.mes.min()} a {v.mes.max()})")
    print(tabla.round(1).to_string())
    elegido = tabla.index[tabla.index.isin(CANDIDATOS)][0]
    print(f"Modelo elegido: {elegido}")

    x["modelo"] = predecir(x, elegido, PRUEBA)
    t = comparables(x, PRUEBA)
    evaluacion = {"Elección (abr-nov 2024)": tabla.error_pct.rename({elegido: "modelo"})[["modelo", *REFERENCIAS]],
                  "Prueba (feb-nov 2025)": informar("Prueba con 2025", t)}
    intervalos = []
    for ref in REFERENCIAS:
        m, a, b = intervalo(t, ref)
        intervalos.append({"referencia": ref, "mejora": m, "desde": a, "hasta": b})
        print(f"Mejora frente a {ref}: {m:.1f} % (intervalo del 95 %: {a:.1f} a {b:.1f})")
    err = t.assign(**{c: (t[c] - t.reclamos).abs() for c in ["modelo", *REFERENCIAS]})
    for clave in ("nombre", "mes"):
        s = err.groupby(clave)[["reclamos", "modelo", *REFERENCIAS]].sum()
        print("\n" + (100 * s[["modelo", *REFERENCIAS]].div(s.reclamos, axis=0)).round(1).to_string())

    x["modelo"] = predecir(x, elegido, SISTEMA_NUEVO)
    evaluacion["Sistema nuevo (may-ago 2026)"] = informar(
        "Sistema nuevo de 2026 (aparte)", comparables(x, SISTEMA_NUEVO))

    # Estos tres archivos alimentan la aplicación (app.py).
    procesados = RAIZ / "datos" / "procesados"
    pd.DataFrame(evaluacion).T.rename_axis("periodo").round(6).to_csv(procesados / "evaluacion.csv")
    pd.DataFrame(intervalos).round(6).to_csv(procesados / "intervalos.csv", index=False)
    salida = procesados / "predicciones_2025.csv"
    columnas = ["reclamos", "modelo", *REFERENCIAS]
    t[["mes", "unidad", "nombre"]].join(t[columnas].round(1)).to_csv(salida, index=False)
    grafico(t)


if __name__ == "__main__":
    main()
