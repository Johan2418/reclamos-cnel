"""Genera powerbi/reclamos_powerbi.xlsx, el modelo en estrella para Power BI.

Uso:  python src/exportar_powerbi.py
Es un Excel y no varios CSV porque guarda los números con su tipo: así Power BI los lee
bien aunque Windows use coma decimal.
"""
import pandas as pd
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table

import datos

SALIDA = datos.PROCESADOS.parent.parent / "powerbi" / "reclamos_powerbi.xlsx"
NOMBRES_MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def si_no(condicion):
    return condicion.map({True: "Sí", False: "No"})


def tablas():
    m = datos.mensual()
    t = datos.tasas(m).set_index("unidad")

    zonas = datos.leer("unidades")
    zonas["en_conjunto"] = si_no(~zonas.unidad.isin(datos.SIN_COMPLETAR))
    zonas["factor_clientes"] = zonas.unidad.map(t.publicada / t.ajustada)

    meses = datos.leer("meses", parse_dates=["mes"])[["mes", "calidad", "sistema"]]
    meses["anio"], meses["mes_num"] = meses.mes.dt.year, meses.mes.dt.month
    meses["mes_nombre"] = meses.mes_num.map(lambda n: NOMBRES_MES[n - 1])
    meses["en_2025"] = si_no(meses.mes.between(datos.DESDE, datos.HASTA))
    meses["en_estacionalidad"] = si_no(meses.anio.isin(datos.ANIOS) & (meses.mes_num <= 11))

    tipos = datos.leer("reclamos_mensual", parse_dates=["mes"]).groupby(
        ["mes", "unidad", "familia"], as_index=False).reclamos.sum()
    tipos = tipos.merge(m[["mes", "unidad"]], on=["mes", "unidad"])  # solo registros completos

    familias = pd.DataFrame({"familia": sorted(tipos.familia.unique())})
    familias["principal"] = si_no(familias.familia.isin(datos.FAMILIAS))
    familias["orden"] = familias.familia.map({f: i for i, f in enumerate(datos.FAMILIAS, 1)}).fillna(9).astype(int)
    # Las familias menores reciben un orden propio: Power BI no admite repetidos al ordenar por columna.
    menores = familias.principal == "No"
    familias.loc[menores, "orden"] = range(len(datos.FAMILIAS) + 1, len(familias) + 1)

    pred = datos.leer("predicciones_2025", parse_dates=["mes"]).drop(columns="nombre")
    evaluacion = datos.leer("evaluacion")
    evaluacion.iloc[:, 1:] /= 100
    evaluacion.insert(0, "orden", range(1, len(evaluacion) + 1))
    return {"Zonas": zonas, "Meses": meses, "Familias": familias,
            "Mensual": m[["mes", "unidad", "reclamos", "clientes"]].astype({"reclamos": int}),
            "Tipos": tipos, "Predicciones": pred, "Evaluacion": evaluacion}


def main():
    SALIDA.parent.mkdir(exist_ok=True)
    with pd.ExcelWriter(SALIDA, engine="openpyxl", datetime_format="yyyy-mm-dd") as libro:
        for nombre, df in tablas().items():
            hoja = f"datos_{nombre}"  # la hoja y la tabla no deben confundirse en el navegador de Power BI
            df.to_excel(libro, sheet_name=hoja, index=False)
            ws = libro.sheets[hoja]
            ws.add_table(Table(displayName=nombre, ref=f"A1:{get_column_letter(df.shape[1])}{len(df) + 1}"))
            for i in range(1, df.shape[1] + 1):
                ws.column_dimensions[get_column_letter(i)].width = 18
            print(f"  {nombre}: {len(df):,} filas")
    print(f"Listo: {SALIDA.name}")


if __name__ == "__main__":
    main()
