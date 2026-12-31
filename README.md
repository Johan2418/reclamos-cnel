# Reclamos eléctricos de CNEL EP

Análisis y predicción de los reclamos registrados en las 11 unidades de negocio de CNEL EP (Ecuador), con 2,67 millones de registros públicos de julio de 2021 a septiembre de 2026.

**En una frase:** los reclamos se concentran en unas pocas zonas y meses, y un modelo de aprendizaje automático no demostró ser mejor que repetir el dato del mes anterior.

![Tablero de Power BI: reclamos por zona](docs/graficos/powerbi_1_zonas.png)

## Resultados

**1. ¿Qué zonas reclaman más por cada mil clientes?** Santa Elena (324) y Sucumbíos (286), entre enero y noviembre de 2025. El primer puesto de Santa Elena depende de un cambio en su número de clientes que la fuente no explica: sin él, su tasa sería 243 y quedaría tercera.

**2. ¿En qué meses suben?** De febrero a abril. Marzo estuvo entre un 29 % y un 34 % por encima del promedio de su año en 2022, 2024 y 2025.

**3. ¿Qué tipo de falla domina?** «Sin servicio» en todas las zonas. La diferencia está en el perfil: Santo Domingo tiene 17,7 puntos más de «Sin servicio» que el promedio, y Guayaquil, 16,7 puntos más de facturación.

**4. ¿Se pueden predecir?** Error porcentual al predecir el mes siguiente:

| Periodo | Modelo | Repetir el mes anterior | Repetir el mismo mes del año anterior |
|---|---|---|---|
| Elección (abr-nov 2024) | 12,0 % | **11,3 %** | 23,6 % |
| Prueba (feb-nov 2025) | **10,5 %** | 12,0 % | 15,6 % |
| Sistema nuevo (may-ago 2026) | 12,3 % | **11,4 %** | 36,8 % |

En la prueba, el modelo tuvo un 12,7 % menos de error que repetir el mes anterior, pero el intervalo del 95 % va de −20,7 % a 40,4 %. Como incluye el cero, la ventaja puede ser azar.

El detalle, las consultas y los límites están en [análisis](docs/analisis.md) y [predicción](docs/prediccion.md).

## Qué incluye

| Parte | Herramientas | Dónde |
|---|---|---|
| Limpieza de 19 archivos con formatos distintos | Python, pandas | [src/limpiar.py](src/limpiar.py) |
| Base de datos y consultas | PostgreSQL | [sql](sql) |
| Modelo y evaluación | scikit-learn | [src/modelo.py](src/modelo.py) |
| Aplicación interactiva | Streamlit, Altair | [app.py](app.py) |
| Tablero | Power BI, DAX | [powerbi/guia.md](powerbi/guia.md) |

## Ver los resultados

**Aplicación:** funciona con los CSV incluidos, sin PostgreSQL.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

**Tablero:** abre `powerbi/reclamos_cnel.pbix` con Power BI Desktop. Ya incluye los datos.

## Reproducir todo desde cero

Necesitas Python 3.10 o superior y PostgreSQL. Con el entorno anterior activado:

1. Descarga y limpia los datos:

   ```
   python descargar_datos.py
   python src/limpiar.py
   ```

2. Crea en pgAdmin una base vacía llamada `reclamos_cnel`.
3. Copia `.env.example` como `.env` y escribe ahí tu contraseña de PostgreSQL.
4. Carga la base y genera los resultados:

   ```
   python src/cargar.py
   python src/graficos.py
   python src/modelo.py
   python src/exportar_powerbi.py
   ```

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
- Una tasa alta puede reflejar peor servicio o más facilidad para reclamar: los datos no permiten distinguirlo.
- El modelo predice un mes por adelantado y supone que el mes anterior ya se conoce, aunque CNEL EP publica por trimestres.
