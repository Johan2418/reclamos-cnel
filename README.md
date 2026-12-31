# Reclamos eléctricos de CNEL EP

Análisis y predicción de los reclamos registrados en las 11 unidades de negocio de CNEL EP (Ecuador), con 2,67 millones de registros públicos de julio de 2021 a septiembre de 2026.

**Estado:** fase 4 de 4 en curso; la aplicación de Streamlit está terminada. Resultados: [análisis](docs/analisis.md) y [predicción](docs/prediccion.md).

## Preguntas

1. ¿Qué zonas reclaman más por cada mil clientes?
2. ¿En qué meses suben los reclamos?
3. ¿Qué tipo de falla domina en cada zona?

Además, un modelo predice los reclamos por zona y mes. En 2025 tuvo menos error que repetir el mes anterior (10,5 % frente a 12,0 %), pero la diferencia no es concluyente.

## Cómo reproducirlo

Necesitas Python 3.10 o superior y PostgreSQL.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python descargar_datos.py
python src/limpiar.py

copy .env.example .env
python src/cargar.py
python src/graficos.py
python src/modelo.py
```

Antes de ejecutar `src/cargar.py`, crea en pgAdmin una base vacía llamada `reclamos_cnel` y escribe tu contraseña de PostgreSQL en `.env`.

## Aplicación

Funciona con los CSV incluidos, sin PostgreSQL:

```
streamlit run app.py
```

## Power BI

El tablero es `powerbi/reclamos_cnel.pbix`. La [guía](powerbi/guia.md) explica cómo está construido.

## Datos

Fuente: [Datos Abiertos Ecuador](https://www.datosabiertos.gob.ec/organization/cnel-ep), CNEL EP, licencia CC BY 4.0. Los datos originales fueron limpiados y agrupados para este proyecto.

| Archivo en `datos/procesados` | Contenido |
|---|---|
| `reclamos_mensual.csv` | Reclamos por mes, unidad y clasificación |
| `clientes.csv` | Clientes por mes y unidad |
| `meses.csv`, `unidades_incompletas.csv` | Calidad de cada mes y de cada unidad |
| `unidades.csv`, `clasificaciones.csv` | Catálogos |
| `predicciones_2025.csv`, `evaluacion.csv`, `intervalos.csv` | Resultados del modelo |
| `reclamos.csv.gz` | Un registro por trámite (no se sube a GitHub) |

## Decisiones de limpieza

- **Trámites repetidos:** 43 aparecen en dos trimestres. Se conserva el primer mes y el estado más reciente.
- **Meses sin publicar:** quedan vacíos, no en cero.
- **Meses incompletos:** están marcados en `meses.csv` para excluirlos del modelo.
- **Unidades incompletas:** Bolívar casi no tiene registros hasta junio de 2024, y a Los Ríos le faltan los técnicos de abril a junio de 2024. Están en `unidades_incompletas.csv`.
- **Cambio de abril de 2026:** CNEL cambió códigos y clasificaciones. La columna `familia` agrupa las equivalentes; es un criterio propio.
- **Clientes:** faltan algunos meses y se estiman entre el anterior y el siguiente, con la marca `estimado`.

- **Santa Elena:** en enero de 2024 baja un 25 % en clientes, mientras Guayaquil sube un 4 %. Parece una reasignación entre unidades, pero la fuente no lo explica. Sus tasas de antes y después no son comparables.

El detalle está en [docs/informe_calidad.md](docs/informe_calidad.md) y las equivalencias en [src/catalogos.py](src/catalogos.py).

## Límites

- Cubre las zonas de CNEL EP, no todo Ecuador.
- Cuenta reclamos, no personas: un cliente puede reclamar varias veces.
- No incluye el texto del reclamo ni el día exacto.
