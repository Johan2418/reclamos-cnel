"""Aplicación de los reclamos eléctricos de CNEL EP.

Uso:  streamlit run app.py
"""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
import datos  # noqa: E402

AZUL, NARANJA, AGUA, GRIS, TINTA = "#257de0", "#f47230", "#00b894", "#a6a6a6", "#191919"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                "septiembre", "octubre", "noviembre"]
NOMBRES = {"modelo": "Modelo", "mes_anterior": "Repetir el mes anterior",
           "mismo_mes": "Repetir el mismo mes del año anterior"}
NUMEROS = {"number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["", ""]}}

st.set_page_config(page_title="Reclamos eléctricos de CNEL EP", page_icon="⚡", layout="wide")


@st.cache_data
def cargar():
    m = datos.mensual()
    return (m, datos.tasas(m), datos.familias(m), datos.leer("predicciones_2025", parse_dates=["mes"]),
            datos.leer("evaluacion"), datos.leer("intervalos"))


def es(valor, decimales=0, signo=False):
    """Número con formato en español: 1.234,5"""
    texto = f"{valor:{'+' if signo else ''},.{decimales}f}"
    return texto.translate(str.maketrans(",.", ".,"))


def mostrar(grafico, alto, descripcion):
    st.altair_chart(grafico.properties(height=alto).configure(locale=NUMEROS).configure_view(stroke=None),
                    width="stretch", alt=descripcion)


m, tasas, familias, pred, evaluacion, intervalos = cargar()
zonas = sorted(tasas.nombre)

st.title("Reclamos eléctricos de CNEL EP")
st.write("Dónde, cuándo y por qué se reclama en las 11 unidades de negocio de CNEL EP (Ecuador), "
         "con 2,67 millones de registros públicos de 2021 a 2026.")

tab_zonas, tab_meses, tab_tipos, tab_pred, tab_datos = st.tabs(
    ["Zonas", "Meses", "Tipos de reclamo", "Predicción", "Datos y límites"])

with tab_zonas:
    titulo = st.empty()
    ajustar = st.toggle("Ajustar los clientes de Santa Elena",
                        help="Calcula su tasa como si conservara los clientes de diciembre de 2023.")
    t = tasas.assign(tasa=tasas["ajustada" if ajustar else "publicada"])
    primera, segunda = t.nlargest(2, "tasa").nombre
    titulo.subheader(f"{primera} y {segunda} registran más reclamos por cliente")
    st.caption("Reclamos por cada mil clientes, enero a noviembre de 2025")
    ayuda = [alt.Tooltip("nombre", title="Zona"), alt.Tooltip("tasa", title="Por mil clientes", format=",.0f"),
             alt.Tooltip("reclamos", title="Reclamos", format=",.0f"),
             alt.Tooltip("clientes", title="Clientes (promedio)", format=",.0f")]
    izq, der = st.columns(2, gap="large")
    with izq:
        base = alt.Chart(t).encode(
            y=alt.Y("nombre", sort="-x", title=None, axis=alt.Axis(labelLimit=200, ticks=False, domain=False)),
            x=alt.X("tasa", title=None, axis=None, scale=alt.Scale(domain=[0, 360])), tooltip=ayuda)
        mostrar(base.mark_bar(color=AZUL, size=20, cornerRadiusEnd=4)
                + base.mark_text(align="left", dx=5, color=TINTA).encode(text=alt.Text("tasa", format=".0f")),
                400, "Barras con los reclamos por mil clientes de cada zona")
    with der:
        puntos = alt.Chart(t).encode(
            x=alt.X("longitud", title="Longitud", scale=alt.Scale(domain=[-81.6, -76]), axis=alt.Axis(tickCount=6)),
            y=alt.Y("latitud", title="Latitud", scale=alt.Scale(domain=[-3.7, 1.4]), axis=alt.Axis(tickCount=5)),
            tooltip=ayuda)
        mostrar(puntos.mark_circle(size=260, opacity=1, stroke="white", strokeWidth=2).encode(
                    color=alt.Color("tasa", title="Por mil", scale=alt.Scale(
                        domain=[100, 330], range=["#b6d5f8", "#257de0", "#0e3d7e"])))
                + puntos.transform_filter(alt.FieldOneOfPredicate(
                    "unidad", ["ESM", "SUC", "STD", "MAN", "STE", "EOR", "BOL", "GYE"]))
                .mark_text(dy=18, color=TINTA).encode(text="nombre"),
                400, "Mapa de puntos con los reclamos por mil clientes de cada zona")
        st.caption("Cada punto es la ciudad de referencia, en posición aproximada; no es el área de la unidad. "
                   "Pasa el cursor para ver las zonas sin etiqueta.")
    ste = tasas.set_index("unidad").loc["STE"]
    st.info(f"**Santa Elena:** perdió un 25 % de sus clientes en enero de 2024 y la fuente no explica por qué. "
            f"Si los conservara, su tasa sería {es(ste.ajustada)} en lugar de {es(ste.publicada)}. Es un caso "
            "extremo, porque sus reclamos también bajaron; no se puede confirmar cuál es la correcta.")

with tab_meses:
    st.subheader("En conjunto, los reclamos suben de febrero a abril")
    zona = st.selectbox("Zona", [datos.TODAS, *zonas], key="zona_meses")
    s = datos.estacionalidad(m, zona)
    st.caption("Diferencia de cada mes con el promedio de enero a noviembre de su año, en reclamos por cliente")
    lineas = alt.Chart(s).encode(
        x=alt.X("mes_num:O", title=None, axis=alt.Axis(
            labelAngle=0, labelExpr=f"{MESES}[datum.value - 1]", ticks=False)),
        y=alt.Y("diferencia", title="Diferencia (%)", axis=alt.Axis(format="+.0f")),
        color=alt.Color("anio:N", title="Año", legend=alt.Legend(orient="top"),
                        scale=alt.Scale(domain=datos.ANIOS, range=[AZUL, NARANJA, AGUA])),
        tooltip=[alt.Tooltip("anio:N", title="Año"), alt.Tooltip("mes_num", title="Mes"),
                 alt.Tooltip("diferencia", title="Diferencia (%)", format="+.1f"),
                 alt.Tooltip("reclamos", title="Reclamos", format=",.0f")])
    cero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(strokeDash=[6, 4], color="#666666").encode(y="y")
    mostrar(cero + lineas.mark_line(strokeWidth=2) + lineas.mark_circle(size=80, opacity=1), 380,
            "Líneas con la variación mensual de los reclamos en cada año")
    media = s.groupby("mes_num").diferencia.mean()
    n = s.anio.nunique()
    st.write(f"El mes más alto es **{MESES_LARGOS[media.idxmax() - 1]}** ({es(media.max(), 0, True)} % "
             + (f"en promedio de {n} años)." if n > 1 else "en un solo año completo; tómalo con cautela)."))
    st.caption("Solo aparecen los años con los 11 meses completos. El patrón coincide con la temporada de lluvias "
               "de la Costa, pero no se comprobó con datos de clima.")

with tab_tipos:
    st.subheader("«Sin servicio» domina en todas las zonas, pero cada una tiene su perfil")
    vista = st.radio("Mostrar", ["Diferencia con el promedio", "Reclamos por mil clientes"], horizontal=True)
    por_peso = vista == "Diferencia con el promedio"
    campo = "diferencia" if por_peso else "por_mil"
    f = familias.assign(texto=[es(v, 1, por_peso) for v in familias[campo]])
    if por_peso:
        st.caption("Peso de cada tipo menos el promedio de las 11 zonas, en puntos porcentuales. "
                   "Rojo: pesa más. Azul: pesa menos. Enero a noviembre de 2025.")
        escala = alt.Scale(domain=[-20, 0, 20], range=["#257de0", "#efefef", "#dc3c3d"],
                           interpolate="rgb", clamp=True)
        claro = "abs(datum.diferencia) > 12"
    else:
        st.caption("Reclamos de cada tipo por cada mil clientes, enero a noviembre de 2025.")
        escala = alt.Scale(domain=[0, 100, 210], range=["#e6f1fe", "#519ced", "#0e3d7e"], clamp=True)
        claro = "datum.por_mil > 100"
    orden = familias[familias.familia == "Sin servicio"].sort_values(campo, ascending=False).nombre.tolist()
    celdas = alt.Chart(f).encode(
        x=alt.X("familia", sort=datos.FAMILIAS, title=None,
                axis=alt.Axis(orient="top", labelAngle=0, ticks=False, domain=False, labelLimit=140,
                              labelPadding=20, labelOverlap=False, labelFontSize=10,
                              labelExpr="split(replace(replace(datum.label, ' y ', '|y '), /^(Sin|Alumbrado) /, '$1|'), '|')")),
        y=alt.Y("nombre", sort=orden, title=None, axis=alt.Axis(ticks=False, domain=False, labelLimit=200)),
        tooltip=[alt.Tooltip("nombre", title="Zona"), alt.Tooltip("familia", title="Tipo"),
                 alt.Tooltip("peso", title="Peso (%)", format=".1f"),
                 alt.Tooltip("promedio", title="Promedio (%)", format=".1f"),
                 alt.Tooltip("por_mil", title="Por mil clientes", format=".1f")])
    mostrar(celdas.mark_rect(stroke="white", strokeWidth=2).encode(color=alt.Color(campo, scale=escala, legend=None))
            + celdas.mark_text().encode(text="texto", color=alt.condition(claro, alt.value("white"), alt.value(TINTA))),
            460, "Mapa de calor de tipos de reclamo por zona")
    st.caption("Más peso no significa más reclamos por cliente: la facturación pesa más en Guayaquil, "
               "pero Santa Elena tiene una tasa mayor. Cambia la vista para comprobarlo.")

with tab_pred:
    st.subheader("El modelo no demuestra ser mejor que repetir el mes anterior")
    prueba = evaluacion.set_index("periodo").loc["Prueba (feb-nov 2025)"]
    st.caption("Error porcentual en la prueba de febrero a noviembre de 2025 (menos es mejor)")
    for col, (clave, nombre) in zip(st.columns(3), NOMBRES.items()):
        col.metric(nombre, f"{es(prueba[clave], 1)} %", border=True)
    i = intervalos.set_index("referencia").loc["mes_anterior"]
    st.warning(f"El modelo tuvo un {es(i.mejora, 1)} % menos de error que repetir el mes anterior, pero el intervalo "
               f"del 95 % va de {es(i.desde, 1)} % a {es(i.hasta, 1)} %. Como incluye el cero, la ventaja puede ser azar.")
    zona = st.selectbox("Zona", ["Todas las comparables", *zonas], key="zona_pred")
    p = pred if zona == "Todas las comparables" else pred[pred.nombre == zona]
    series = {"reclamos": "Real", "modelo": "Modelo", "mes_anterior": "Repetir el mes anterior"}
    largo = p.groupby("mes", as_index=False)[list(series)].sum().melt("mes", var_name="serie", value_name="valor")
    largo["serie"], largo["mes_num"] = largo.serie.map(series), largo.mes.dt.month
    g = alt.Chart(largo).encode(
        x=alt.X("mes_num:O", title=None, axis=alt.Axis(
            labelAngle=0, labelExpr=f"{MESES}[datum.value - 1]", ticks=False)),
        y=alt.Y("valor", title="Reclamos", axis=alt.Axis(format=",.0f"), scale=alt.Scale(zero=True)),
        color=alt.Color("serie", title=None, legend=alt.Legend(orient="top", labelLimit=250),
                        scale=alt.Scale(domain=list(series.values()), range=[AZUL, NARANJA, GRIS])),
        tooltip=[alt.Tooltip("serie", title="Serie"), alt.Tooltip("mes_num", title="Mes"),
                 alt.Tooltip("valor", title="Reclamos", format=",.0f")])
    mostrar(g.mark_line(strokeWidth=2) + g.mark_circle(size=70, opacity=1), 360,
            "Líneas con los reclamos reales y predichos de 2025")
    st.caption("Cada predicción usa solo meses anteriores. Bolívar aparece desde julio y a Los Ríos le faltan "
               "abril a junio, porque no hay datos comparables del año anterior.")
    st.write("**Los tres periodos evaluados**")
    tabla = evaluacion.rename(columns={"periodo": "Periodo", **NOMBRES}).set_index("Periodo")
    st.table(tabla.map(lambda v: f"{es(v, 1)} %"))
    st.caption("El modelo se eligió con 2024 y se probó una sola vez con 2025. En los otros dos periodos ganó "
               "repetir el mes anterior.")

with tab_datos:
    st.subheader("Datos y límites")
    st.markdown("""
- **Fuente:** [Datos Abiertos Ecuador](https://www.datosabiertos.gob.ec/organization/cnel-ep), CNEL EP, licencia CC BY 4.0. Los datos fueron limpiados y agrupados para este proyecto.
- **Cobertura:** las zonas de CNEL EP, no todo Ecuador.
- **Qué cuenta:** reclamos, no personas ni averías. Una avería puede generar muchos reclamos.
- **Qué significa una tasa alta:** puede reflejar peor servicio o más facilidad para reclamar. Los datos no permiten distinguirlo.
- **Meses usados:** solo los completos. CNEL EP no publicó de enero a marzo de 2023 ni de 2026.
- **Clientes:** algunos meses son estimados entre el anterior y el siguiente.
- **Cambio de 2026:** en abril CNEL EP cambió el sistema de registro, por eso las comparaciones llegan a noviembre de 2025.
""")
    st.write("**Reclamos por zona, enero a noviembre de 2025**")
    resumen = tasas.sort_values("publicada", ascending=False)
    st.table(pd.DataFrame({"Zona": resumen.nombre, "Reclamos": resumen.reclamos.map(es),
                           "Clientes (promedio)": resumen.clientes.map(es),
                           "Por mil clientes": resumen.publicada.map(es)}).set_index("Zona"))
