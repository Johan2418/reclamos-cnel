# Contexto del proyecto

Proyecto de portafolio para LinkedIn de un estudiante universitario de 7mo semestre. Objetivo: predecir reclamos eléctricos de CNEL EP por unidad de negocio y mes. Responde en español.

## Estado

- Fase 0 (datos) y fase 1 (limpieza y PostgreSQL): terminadas.
- Fase 2 (análisis): terminada. Resultados en `docs/analisis.md`, consultas en `sql/04_analisis.sql`.
- Fase 3 (predicción): terminada. Resultados en `docs/prediccion.md`. El modelo no gana de forma concluyente; 2025 ya se usó como prueba, no reajustar con él.
- Fase 4 (Streamlit, Power BI, README final y guion de video): terminada. Guion en `docs/guion_video.md`. Streamlit terminado (`app.py`, lee los CSV mediante `src/datos.py`). Power BI terminado (`powerbi/reclamos_cnel.pbix`).

## Comandos

- `python src/limpiar.py` regenera `datos/procesados` y `docs/informe_calidad.md`.
- `python src/cargar.py` recrea el esquema `cnel` en PostgreSQL (lee `.env`).
- `python src/graficos.py --tablas` ejecuta el análisis y regenera los gráficos.
- `python src/modelo.py` elige, evalúa y guarda las predicciones de 2025.
- `streamlit run app.py` abre la aplicación.
- `python src/exportar_powerbi.py` regenera el Excel del tablero.

## Lo que hay que saber de los datos

- Lee `docs/informe_calidad.md` antes de analizar.
- Usa solo meses con `calidad = 'completo'` para entrenar y comparar.
- Faltan 2023-01 a 2023-03 y 2026-01 a 2026-03. No los rellenes con cero.
- Bolívar (hasta 2024-06) y Los Ríos (2024-04 a 2024-06) tienen registros incompletos: `v_mensual.calidad` ya los marca como parciales; si usas los CSV, cruza con `unidades_incompletas.csv`.
- En 2026-04 cambió el sistema de registro: compara por `familia`, no por `clasificacion`, y trata el nivel posterior con cautela.
- En 2024-01 Santa Elena pierde un 25 % de clientes y Guayaquil gana un 4 % (posible reasignación, sin confirmar). La tasa de Santa Elena puede estar inflada desde entonces.
- `clientes.estimado = true` indica un valor interpolado.
- Las coordenadas de `unidades` son aproximadas.

## Reglas

- Una fase a la vez; espera aprobación antes de pasar a la siguiente.
- No inventes datos, enlaces ni resultados. Si algo no se puede verificar, dilo.
- No modifiques `datos/originales`. No leas ni muestres el contenido de `.env`.
- El modelo se evalúa con meses futuros respecto al entrenamiento, nunca con división al azar.
- Referencias a superar: repetir el mes anterior y repetir el mismo mes del año anterior. Calcula ambas con los mismos meses que el modelo. Si el modelo no gana, dilo.
- Explica el porqué de cada decisión y haz 2 preguntas de comprensión al final de cada fase.
