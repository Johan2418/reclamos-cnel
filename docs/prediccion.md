# Fase 3: predicción de reclamos por zona y mes

`python src/modelo.py` reproduce todas las cifras. Las predicciones de 2025 están en `datos/procesados/predicciones_2025.csv`.

## Resultado

**El modelo no demuestra ser mejor que repetir el mes anterior.** En 2025 tuvo un error menor, pero la diferencia puede deberse al azar, y perdió en los otros dos periodos.

| Periodo | Modelo | Repetir el mes anterior | Repetir el mismo mes del año anterior |
|---|---|---|---|
| Elección: abril a noviembre de 2024 | 12,0 % | **11,3 %** | 23,6 % |
| **Prueba: febrero a noviembre de 2025** | **10,5 %** | 12,0 % | 15,6 % |
| Sistema nuevo: mayo a agosto de 2026 | 12,3 % | **11,4 %** | 36,8 % |

Error porcentual: suma de los errores absolutos de cada zona y mes, dividida para los reclamos reales. Cada fila usa los mismos meses y zonas en las tres columnas.

![Reclamos reales y predichos en 2025](graficos/5_prediccion_2025.png)

En la prueba de 2025, el error medio por zona y mes fue de 476 reclamos, frente a 545 y 708 de las referencias:

- **Frente al mes anterior:** 12,7 % menos error, con un intervalo del 95 % de −20,7 % a 40,4 %. Incluye el cero, así que **no es concluyente**. El modelo gana en 6 de 10 meses y en 6 de 11 zonas.
- **Frente al mismo mes del año anterior:** 32,8 % menos error, con un intervalo de 14,4 % a 48,7 %. Esta mejora sí es clara en 2025.

El peor mes fue febrero de 2025, con un 25,2 % de error: el modelo esperaba una subida mayor que la que hubo. Una explicación posible, sin comprobar, es que aprendió del febrero inusualmente alto de 2024. En marzo, el mes con más reclamos, falló solo un 4,2 % frente al 15,8 % de repetir el mes anterior.

## Cómo se evaluó

1. **Elección con 2024.** Se compararon seis configuraciones de tres tipos de modelo: regresión Ridge, bosque aleatorio y gradient boosting. El bosque aleatorio tuvo el menor error de las seis, aunque no superó a repetir el mes anterior.
2. **Prueba con 2025.** Se evaluó solo el modelo elegido. No se ajustó nada después de ver el resultado.
3. **Siempre hacia el futuro.** Para predecir cada mes, el modelo se entrena de nuevo solo con los meses anteriores.

## Decisiones

| Decisión | Motivo |
|---|---|
| Predecir reclamos, no la tasa | Evita usar los clientes: algunos son estimados con el mes siguiente, y eso filtraría información del futuro. |
| Predecir el cambio respecto a los tres últimos meses válidos | Permite que zonas de tamaños muy distintos aprendan juntas. |
| Variables: último mes, último año, mismo mes del año anterior, época del año y zona | Recogen los patrones de la fase 2 sin datos externos. |
| Error absoluto | Se entiende directamente en reclamos. |
| Intervalo calculado por meses completos | Las zonas de un mismo mes suben y bajan juntas; tratarlas como independientes daría una seguridad falsa. |
| Los meses de 2026 van aparte | En abril de 2026 cambió el sistema de registro. |

## Comprobaciones

- Al alterar los datos desde el mes que se predice, las predicciones de febrero, julio y noviembre de 2025 no cambian: no se usa información del futuro.
- Las dos referencias coinciden con `reclamos_mensual.csv` en las 102 filas de la prueba.
- Con otras cinco semillas, la mejora frente al mes anterior va del 13 % al 15 % y el intervalo siempre incluye el cero.

## Límites

- La prueba tiene solo 10 meses, por eso el intervalo es tan amplio.
- Enero de 2025 no se compara porque diciembre de 2024 está incompleto. Bolívar entra desde julio y Los Ríos no entra de abril a junio, por falta de datos del año anterior.
- La elección se hizo con abril a noviembre de 2024, sin los meses de enero a marzo.
- Predice un mes por adelantado y supone que el mes anterior ya se conoce. CNEL publica por trimestres, así que en la práctica ese dato puede llegar tarde.
- No incluye clima ni cortes programados.
