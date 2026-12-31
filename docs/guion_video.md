# Guion de video

Duración aproximada: entre 1 minuto y medio y 2 minutos. Graba la pantalla con la aplicación abierta (`streamlit run app.py`).

| Escena | Qué se ve | Qué dices |
|---|---|---|
| 1. Gancho | Título de la aplicación | «Analicé 2,67 millones de reclamos eléctricos de Ecuador e intenté predecirlos. Lo más útil que aprendí es cuándo no confiar en un modelo.» |
| 2. Datos | Pestaña **Datos y límites** | «Son datos abiertos de CNEL EP, de 2021 a 2026. Venían en 19 archivos con formatos distintos, meses sin publicar y zonas incompletas. Los limpié con Python y los cargué en PostgreSQL.» |
| 3. Zonas | Pestaña **Zonas**, con el ajuste apagado | «En 2025, Santa Elena lidera con 324 reclamos por cada mil clientes.» |
| 4. El detalle | Activa el ajuste de Santa Elena | «Pero en 2024 perdió un 25 % de sus clientes, y la fuente no explica por qué. Si los conservara, bajaría al tercer puesto. Un ranking puede depender de un solo dato.» |
| 5. Meses | Pestaña **Meses** | «Los reclamos suben de febrero a abril. En los tres años que pude comparar, marzo estuvo cerca de un 30 % sobre el promedio.» |
| 6. Tipos | Pestaña **Tipos de reclamo** | «Quedarse sin servicio domina en todas las zonas, pero cada una tiene su perfil: en Guayaquil, la facturación pesa el doble que en el promedio.» |
| 7. Predicción | Pestaña **Predicción** | «Comparé mi modelo con algo muy simple: repetir el mes anterior. En 2025 falló menos, 10,5 % frente a 12 %. Pero la diferencia puede ser azar, y en los otros dos periodos ganó lo simple. Por eso no digo que mi modelo sea mejor.» |
| 8. Cierre | Tablero de Power BI | «También armé un tablero en Power BI. El código y los datos están en el repositorio. ¿Qué variable agregarías tú para mejorar la predicción?» |

## Antes de grabar

- Practica las escenas 4 y 7: son las que más preguntas pueden generar.
- Di «reclamos», no «personas» ni «fallas»: una avería puede generar muchos reclamos.
- No atribuyas la subida de marzo a las lluvias. Es una hipótesis que no se comprobó.
- Menciona el repositorio solo cuando ya esté publicado.

## Preguntas que te pueden hacer

**¿Por qué no dividiste los datos al azar?** Porque el modelo vería meses posteriores a los que debe predecir, y en la práctica el futuro no se conoce.

**¿Por qué publicar un modelo que no gana?** Porque compararlo con una referencia simple es lo que permite saber si aporta algo.

**¿Qué harías para mejorarlo?** Agregar datos de clima y de cortes programados, y volver a probarlo con meses que todavía no se hayan usado.
