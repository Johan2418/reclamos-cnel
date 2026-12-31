# Guía del tablero en Power BI

El tablero ya está armado: abre `reclamos_cnel.pbix` con Power BI Desktop. Incluye los datos, así que no necesita nada más.

**Para actualizarlo**, ejecuta `python src/exportar_powerbi.py` y pulsa **Inicio > Actualizar**. En otra computadora, cambia antes la ruta del Excel en **Transformar datos > Editar parámetros > RutaExcel**.

El resto de esta guía explica cómo está construido, para entenderlo o rehacerlo desde cero. Los nombres de los menús pueden variar un poco según la versión.

| Archivo | Uso |
|---|---|
| `reclamos_cnel.pbix` | El tablero terminado. |
| `reclamos_powerbi.xlsx` | Datos listos para importar. Se regenera con `python src/exportar_powerbi.py`. |
| `medidas.dax` | Las 13 medidas y una consulta de control. |
| `tema.json` | Los mismos colores que la aplicación. |

## 1. Importa los datos

1. **Inicio > Obtener datos > Libro de Excel** y elige `reclamos_powerbi.xlsx`.
2. Marca las **7 tablas**: Zonas, Meses, Familias, Mensual, Tipos, Predicciones y Evaluacion. No marques las hojas que empiezan con `datos_`: son las mismas repetidas.
3. Pulsa **Cargar**.

Los datos solo incluyen registros completos, así que no hace falta filtrar los meses con problemas.

## 2. Revisa las relaciones

En la **vista de modelo** deben existir estas 7 relaciones. Power BI suele crearlas solo; si falta una, arrastra un campo sobre el otro.

| Desde (varios) | Hacia (uno) |
|---|---|
| Mensual[mes], Tipos[mes], Predicciones[mes] | Meses[mes] |
| Mensual[unidad], Tipos[unidad], Predicciones[unidad] | Zonas[unidad] |
| Tipos[familia] | Familias[familia] |

Todas van de **varios a uno**, con filtro en **una sola dirección**. Borra cualquier otra relación que haya creado.

Es un **modelo en estrella**: las tablas de datos (Mensual, Tipos, Predicciones) no se conectan entre sí, sino a través de Zonas, Meses y Familias. Así, un filtro de zona afecta a todas a la vez y nada se cuenta dos veces.

## 3. Ordena los textos

Sin este paso, los meses salen en orden alfabético. En la **vista de tabla**, selecciona la columna y usa **Ordenar por columna**:

- Meses[mes_nombre] por `mes_num`
- Familias[familia] por `orden`
- Evaluacion[periodo] por `orden`

## 4. Agrega las medidas

1. Abre la **vista de consultas DAX**, pega todo `medidas.dax` y pulsa **Ejecutar**.
2. Compara el resultado con esta tabla:

| Zona | Reclamos | Por mil | Por mil ajustado |
|---|---|---|---|
| Santa Elena | 34.489 | 324,1 | 242,8 |
| Sucumbíos | 32.755 | 286,1 | 286,1 |
| Santo Domingo | 71.250 | 255,7 | 255,7 |
| Manabí | 82.643 | 229,3 | 229,3 |
| El Oro | 56.042 | 198,7 | 198,7 |
| Guayas Los Ríos | 65.583 | 175,3 | 175,3 |
| Milagro | 26.955 | 163,8 | 163,8 |
| Guayaquil | 109.281 | 151,8 | 151,8 |
| Esmeraldas | 16.947 | 129,1 | 129,1 |
| Bolívar | 8.327 | 113,6 | 113,6 |
| Los Ríos | 17.176 | 113,2 | 113,2 |

3. Si coincide, pulsa **Actualizar modelo con cambios**. Las medidas quedan en la tabla Mensual.
4. Da formato de **porcentaje con 1 decimal** a `Diferencia con su año`, `Peso`, `Peso promedio` y los tres errores. A las demás, número: sin decimales en `Total reclamos` y con 1 en el resto.

Si aparece un error de sintaxis por las comas, revisa en **Opciones > Configuración regional** que los separadores de DAX sean los estándar.

## 5. Aplica el tema

**Vista > Temas > Buscar temas** y elige `tema.json`.

## 6. Arma tres páginas

### Página 1: Zonas

**Título:** Santa Elena y Sucumbíos registran más reclamos por cliente
**Filtro de página:** Meses[en_2025] = Sí

- **Barras horizontales:** eje Y, Zonas[nombre]; eje X, `Por mil clientes`. Activa las etiquetas de datos y ordena de mayor a menor.
- **Dispersión, como mapa:** eje X, Zonas[longitud]; eje Y, Zonas[latitud], ambas con **No resumir**; valores, Zonas[nombre]; tamaño, `Por mil clientes`. Activa las etiquetas de categoría.
- **Tarjeta:** `Por mil ajustado`, con el filtro de objeto Zonas[nombre] = Santa Elena. Debe mostrar **242,8**.
- **Texto:** «Santa Elena perdió un 25 % de sus clientes en enero de 2024 y la fuente no explica por qué. La tarjeta muestra su tasa si los conservara; es un caso extremo.»

Se usa un gráfico de dispersión porque el mapa de Power BI está pasando a Azure Maps, que depende de la configuración de una organización y puede no funcionar con una cuenta personal.

### Página 2: Meses y tipos

**Título:** Los reclamos suben de febrero a abril y cada zona tiene su perfil

- **Líneas:** eje X, Meses[mes_nombre]; eje Y, `Diferencia con su año`; leyenda, Meses[anio]. Filtros del objeto: Meses[en_estacionalidad] = Sí y Zonas[en_conjunto] = Sí. Control: marzo debe dar **+33,8 %** en 2022, **+32,0 %** en 2024 y **+28,6 %** en 2025.
- **Matriz:** filas, Zonas[nombre]; columnas, Familias[familia]; valores, `Diferencia en puntos`. Filtros del objeto: Meses[en_2025] = Sí y Familias[principal] = Sí. Quita los totales.
- **Color de la matriz:** en **Elementos de celda > Color de fondo**, usa un degradado con mínimo −20 (`#257de0`), centro 0 (`#efefef`) y máximo 20 (`#dc3c3d`). Control: Santo Domingo en «Sin servicio» debe dar **+17,7** y Guayaquil en «Facturación», **+16,7**.

No agregues un filtro de zona conectado a las líneas: Bolívar y Los Ríos quedarían vacías por el filtro `en_conjunto`.

### Página 3: Predicción

**Título:** El modelo no demuestra ser mejor que repetir el mes anterior

- **Tres tarjetas:** `Error modelo`, `Error mes anterior` y `Error mismo mes`. Deben mostrar **10,5 %, 12,0 % y 15,6 %**.
- **Líneas:** eje X, Meses[mes_nombre]; eje Y, la suma de Predicciones[reclamos], [modelo] y [mes_anterior]. Renómbralas «Real», «Modelo» y «Repetir el mes anterior».
- **Segmentación:** Zonas[nombre].
- **Tabla:** Evaluacion[periodo], [modelo], [mes_anterior] y [mismo_mes], en porcentaje con 1 decimal y sin totales. En **Editar interacciones** no hace falta cambiar nada: esta tabla no está relacionada y siempre muestra el conjunto.
- **Texto:** «En 2025 el modelo tuvo un 12,7 % menos de error, pero el intervalo del 95 % va de −20,7 % a 40,4 %. Como incluye el cero, la ventaja puede ser azar.»

En las tres páginas agrega al pie: «Fuente: CNEL EP, Datos Abiertos Ecuador (CC BY 4.0). Elaboración propia. Cuenta reclamos, no personas.»

## 7. Guarda y comparte

1. Guarda el archivo. Si lo rehiciste desde cero, usa otro nombre para no reemplazar `reclamos_cnel.pbix`.
2. Si cambiaste algo, actualiza las capturas `powerbi_*.png` de `docs/graficos`.

Para un enlace público existe **Publicar en la web**, pero requiere el servicio de Power BI y que el administrador de la organización lo permita. Si no tienes esa opción, las capturas y el archivo `.pbix` bastan para el portafolio.
