# Fase 2: análisis de los reclamos

Las consultas están en [`sql/04_analisis.sql`](../sql/04_analisis.sql); cada hallazgo indica el nombre de la suya. `python src/graficos.py --tablas` muestra los resultados y regenera los gráficos.

## Hallazgo 1. Sucumbíos y Santa Elena reclaman más por cliente

De enero a noviembre de 2025, **Santa Elena registró 324 reclamos por cada mil clientes y Sucumbíos, 286**. En el otro extremo, Los Ríos y Bolívar registraron unos 113.

![Reclamos por cada mil clientes en cada zona](graficos/1_tasa_por_zona.png)

![Mapa de reclamos por cada mil clientes](graficos/4_mapa.png)

**El liderazgo de Sucumbíos es más sólido.** Comparando siempre de abril a noviembre, fue primera en 2022, 2023 y 2024, y en 2025 prácticamente empató con Santa Elena (209,7 frente a 210,6).

**El caso de Santa Elena.** En enero de 2024 perdió un 25 % de sus clientes, y con menos clientes la misma cantidad de reclamos da una tasa mayor.

- Si conservara los clientes de diciembre de 2023, su tasa de 2025 sería **243 en lugar de 324**, y pasaría del primer al tercer puesto.
- Ese 243 es un caso extremo: supone que salieron los clientes, pero no sus reclamos.
- Hay indicios de que los reclamos también salieron. De abril a noviembre bajaron un 36,9 % entre 2023 y 2024, frente a un 9,7 % en el conjunto de las otras ocho zonas comparables.
- La fuente no explica el cambio, así que no se puede confirmar cuál de las dos tasas es la correcta.

**Consultas:** `tasa_2025`, `tasa_por_anio`, `santa_elena_escenario`, `santa_elena_antes_despues`, `mapa`.

**Límites**
- Cuenta reclamos, no personas ni averías: una sola avería puede generar muchos.
- Una tasa alta puede reflejar peor servicio o más facilidad o costumbre de reclamar. Los datos no permiten distinguirlo.
- Los clientes de agosto, octubre y noviembre de 2025 son estimados.

## Hallazgo 2. Los reclamos suben de febrero a abril, con marzo como mes más constante

**Marzo estuvo entre un 29 % y un 34 % por encima del promedio de su año** en 2022, 2024 y 2025. De junio a noviembre, todos los meses quedaron por debajo.

![Variación mensual de los reclamos](graficos/2_estacionalidad.png)

- Febrero varía mucho: +2 % en 2022, +32 % en 2024 y +10 % en 2025. En 2024 igualó a marzo.
- Febrero y abril tienen menos días que marzo. Por día, febrero de 2024 y abril de 2025 superan a marzo de su año; el periodo alto sigue siendo de febrero a abril.
- **Sucumbíos es la excepción:** su mes más alto es, en promedio, septiembre (+24 %). Fue su máximo en 2022 y 2025, pero no en 2024, cuando lo fue abril.

**Consultas:** `estacionalidad`, `pico_por_zona`.

**Límites**
- Son solo tres años. Es un patrón repetido, no una regla demostrada.
- Diciembre no se evalúa: está incompleto en 2024 y es sospechoso en 2025.
- El conjunto excluye Bolívar y Los Ríos por sus meses incompletos.
- Coincide con la temporada de lluvias de la Costa, pero no se cruzó con datos de clima. La causa es una hipótesis.

## Hallazgo 3. "Sin servicio" domina en todas las zonas, pero cada una tiene su perfil

"Sin servicio" es el tipo principal en las 11 zonas, con un promedio del 62 %. Lo distintivo es cuánto se aparta cada una:

![Diferencia de cada zona con el promedio](graficos/3_diferencias_por_zona.png)

| Zona | Rasgo distintivo | Peso | Promedio | Diferencia |
|---|---|---|---|---|
| Santo Domingo | Sin servicio | 79,7 % | 62,0 % | **+17,7 puntos** |
| Guayaquil | Facturación | 31,2 % | 14,5 % | **+16,7 puntos** |
| Santa Elena | Voltaje y fases | 16,3 % | 9,1 % | **+7,2 puntos** |

De abril a noviembre, Santa Elena tuvo el mayor peso de voltaje en los cuatro años de 2022 a 2025. Santo Domingo encabezó "Sin servicio" y Guayaquil, facturación, de 2023 a 2025; en 2022 fueron segundas. Esta comparación excluye Bolívar y Los Ríos.

**Consultas:** `familias`, `familias_por_anio`.

**Límites**
- **Más peso no significa más reclamos por cliente.** La facturación pesa más en Guayaquil, pero Santa Elena tiene más reclamos de facturación por cada mil clientes: 70 frente a 47. Con el ajuste del hallazgo 1 serían unos 53.
- Los pesos suman 100 %: si uno sube, otro baja aunque no haya cambiado.
- Las familias son una agrupación propia, definida en `src/catalogos.py`.

## Decisiones

| Decisión | Motivo |
|---|---|
| Solo meses con `calidad = 'completo'` | Un mes a medias parecería una mejora del servicio. |
| Enero a noviembre de 2025 para comparar zonas | Es el periodo más reciente con las 11 zonas completas y anterior al cambio de sistema de abril de 2026. |
| Tasa por mil clientes | En cantidad ganaría Guayaquil solo por ser la zona más grande. |
| Cada mes frente al promedio de su propio año | La consulta inicial promediaba años distintos según el mes: de enero a marzo faltan 2023 y 2026. |
| Promedio simple de las 11 zonas en la pregunta 3 | Con uno ponderado, Guayaquil (21 % de los reclamos) influiría mucho en su propia referencia. Los tres rasgos se mantienen con ambos. |
| Mapa de puntos | No hay límites oficiales de las unidades en el proyecto; colorear provincias sugeriría una precisión que no existe. |
