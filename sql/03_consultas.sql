-- Primeras respuestas a las 3 preguntas del proyecto (punto de partida de la fase 2).
SET search_path TO cnel;

-- 1. ¿Qué zonas reclaman más por cada mil clientes? (2025, enero a noviembre)
SELECT nombre, sum(reclamos) AS reclamos, round(avg(clientes)) AS clientes,
       round(1000.0 * sum(reclamos) / avg(clientes)) AS por_mil
FROM v_mensual
WHERE mes BETWEEN '2025-01-01' AND '2025-11-01'
GROUP BY nombre ORDER BY por_mil DESC;

-- 2. ¿En qué meses suben? Promedio de reclamos por mes del año, solo meses completos.
-- Sin Bolívar ni Los Ríos, que tienen meses incompletos y moverían el promedio.
SELECT extract(month FROM mes)::int AS mes_del_anio, count(*) AS anios,
       round(avg(total)) AS promedio
FROM (SELECT mes, sum(reclamos) AS total FROM v_mensual
      WHERE calidad = 'completo' AND unidad NOT IN ('BOL', 'LRS') GROUP BY mes) t
GROUP BY 1 ORDER BY 1;

-- 3. ¿Qué tipo de falla domina en cada zona? (2025, enero a noviembre)
SELECT DISTINCT ON (u.nombre) u.nombre, f.familia,
       round(100.0 * sum(f.reclamos) / sum(sum(f.reclamos)) OVER (PARTITION BY u.nombre), 1) AS porcentaje
FROM v_mensual_familia f JOIN unidades u USING (unidad)
WHERE f.mes BETWEEN '2025-01-01' AND '2025-11-01'
GROUP BY u.nombre, f.familia
ORDER BY u.nombre, sum(f.reclamos) DESC;
