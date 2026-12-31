-- Fase 2: consultas que respaldan docs/analisis.md.
-- src/graficos.py ejecuta cada bloque por su nombre ("-- nombre: ...").
-- Todas usan solo meses con calidad = 'completo'.
SET search_path TO cnel;

-- nombre: tasa_2025
-- Pregunta 1. Reclamos acumulados de enero a noviembre de 2025 por cada mil clientes.
SELECT unidad, nombre, count(*) AS meses, sum(reclamos) AS reclamos,
       round(avg(clientes)) AS clientes,
       round(1000.0 * sum(reclamos) / avg(clientes), 1) AS por_mil
FROM v_mensual
WHERE calidad = 'completo' AND mes BETWEEN '2025-01-01' AND '2025-11-01'
GROUP BY unidad, nombre ORDER BY por_mil DESC;

-- nombre: tasa_por_anio
-- Pregunta 1. ¿El orden se mantiene? Mismos meses (abril a noviembre) en los cuatro años.
-- Solo aparecen los años con los 8 meses completos.
SELECT nombre, extract(year FROM mes)::int AS anio, sum(reclamos) AS reclamos,
       round(1000.0 * sum(reclamos) / avg(clientes), 1) AS por_mil,
       rank() OVER (PARTITION BY extract(year FROM mes)
                    ORDER BY sum(reclamos) / avg(clientes) DESC) AS puesto
FROM v_mensual
WHERE calidad = 'completo' AND extract(month FROM mes) BETWEEN 4 AND 11
  AND extract(year FROM mes) BETWEEN 2022 AND 2025
GROUP BY nombre, extract(year FROM mes) HAVING count(*) = 8
ORDER BY anio, puesto;

-- nombre: santa_elena_escenario
-- Pregunta 1. Tasa de 2025 si Santa Elena conservara los clientes de diciembre de 2023.
-- Es un caso extremo: supone que cambiaron los clientes, pero no sus reclamos.
WITH factor AS (
    SELECT max(clientes) FILTER (WHERE mes = '2023-12-01')::numeric
         / max(clientes) FILTER (WHERE mes = '2024-01-01') AS f
    FROM v_mensual WHERE unidad = 'STE'
)
SELECT round(avg(v.clientes)) AS clientes_2025, round(f, 4) AS factor,
       round(1000.0 * sum(v.reclamos) / avg(v.clientes), 1) AS por_mil_publicado,
       round(1000.0 * sum(v.reclamos) / (avg(v.clientes) * f), 1) AS por_mil_ajustado
FROM v_mensual v CROSS JOIN factor
WHERE v.unidad = 'STE' AND v.calidad = 'completo'
  AND v.mes BETWEEN '2025-01-01' AND '2025-11-01'
GROUP BY f;

-- nombre: santa_elena_antes_despues
-- Pregunta 1. Reclamos y clientes de abril a noviembre, antes y después del salto.
SELECT nombre,
       sum(reclamos) FILTER (WHERE mes < '2024-01-01') AS reclamos_2023,
       sum(reclamos) FILTER (WHERE mes > '2024-01-01') AS reclamos_2024,
       round(100.0 * sum(reclamos) FILTER (WHERE mes > '2024-01-01')
             / sum(reclamos) FILTER (WHERE mes < '2024-01-01') - 100, 1) AS cambio_reclamos,
       round(100.0 * avg(clientes) FILTER (WHERE mes > '2024-01-01')
             / avg(clientes) FILTER (WHERE mes < '2024-01-01') - 100, 1) AS cambio_clientes
FROM v_mensual
WHERE calidad = 'completo' AND unidad NOT IN ('BOL', 'LRS')
  AND extract(year FROM mes) IN (2023, 2024) AND extract(month FROM mes) BETWEEN 4 AND 11
GROUP BY nombre ORDER BY cambio_reclamos;

-- nombre: estacionalidad
-- Pregunta 2. Cada mes frente al promedio de enero a noviembre de su propio año.
-- Solo 2022, 2024 y 2025: los únicos años con esos 11 meses completos. Así ningún mes
-- se compara con años distintos. Sin Bolívar ni Los Ríos (tienen meses incompletos).
-- La tasa diaria corrige que los meses tienen distinta duración.
WITH m AS (
    SELECT mes, extract(year FROM mes)::int AS anio, extract(month FROM mes)::int AS mes_num,
           1000.0 * sum(reclamos) / sum(clientes) AS tasa
    FROM v_mensual
    WHERE calidad = 'completo' AND unidad NOT IN ('BOL', 'LRS')
      AND extract(year FROM mes) IN (2022, 2024, 2025) AND extract(month FROM mes) <= 11
    GROUP BY mes
), d AS (
    SELECT *, tasa / extract(day FROM mes + interval '1 month' - interval '1 day') AS tasa_dia FROM m
)
SELECT anio, mes_num, round(tasa, 2) AS por_mil,
       round(100 * tasa / avg(tasa) OVER (PARTITION BY anio) - 100, 1) AS dif_pct,
       round((100 * tasa_dia / avg(tasa_dia) OVER (PARTITION BY anio) - 100)::numeric, 1) AS dif_pct_dia
FROM d ORDER BY anio, mes_num;

-- nombre: pico_por_zona
-- Pregunta 2. ¿Todas las zonas suben a la vez? Mes más alto de cada zona, promediando
-- los años en que esa zona tiene completos los 11 meses.
WITH base AS (
    SELECT nombre, extract(year FROM mes)::int AS anio, extract(month FROM mes)::int AS mes_num,
           reclamos_por_mil AS tasa,
           count(*) OVER (PARTITION BY nombre, extract(year FROM mes)) AS n,
           avg(reclamos_por_mil) OVER (PARTITION BY nombre, extract(year FROM mes)) AS media
    FROM v_mensual
    WHERE calidad = 'completo' AND extract(year FROM mes) IN (2022, 2024, 2025)
      AND extract(month FROM mes) <= 11
), z AS (
    SELECT nombre, mes_num, count(*) AS anios, avg(100 * tasa / media - 100) AS dif
    FROM base WHERE n = 11 GROUP BY nombre, mes_num
)
SELECT DISTINCT ON (nombre) nombre, anios, mes_num AS mes_pico, round(dif, 1) AS dif_pct
FROM z ORDER BY nombre, dif DESC;

-- nombre: familias
-- Pregunta 3. Peso de cada familia en la zona y diferencia con el promedio, en puntos.
-- Promedio simple de las 11 zonas: si se ponderara, Guayaquil (21 % de los reclamos)
-- pesaría en la misma referencia con la que se compara. Se incluye también el ponderado.
WITH r AS (
    SELECT v.unidad, v.nombre, f.familia, sum(f.reclamos) AS n
    FROM v_mensual v JOIN v_mensual_familia f USING (mes, unidad)
    WHERE v.calidad = 'completo' AND v.mes BETWEEN '2025-01-01' AND '2025-11-01'
    GROUP BY v.unidad, v.nombre, f.familia
), c AS (
    SELECT unidad, nombre, avg(clientes) AS clientes FROM v_mensual
    WHERE calidad = 'completo' AND mes BETWEEN '2025-01-01' AND '2025-11-01'
    GROUP BY unidad, nombre
), t AS (
    SELECT c.unidad, c.nombre, k.familia, coalesce(r.n, 0) AS n, c.clientes,
           100.0 * coalesce(r.n, 0) / sum(r.n) OVER (PARTITION BY c.unidad) AS peso
    FROM c CROSS JOIN (SELECT DISTINCT familia FROM clasificaciones) k
    LEFT JOIN r ON r.unidad = c.unidad AND r.familia = k.familia
)
SELECT nombre, familia, n AS reclamos, round(peso, 1) AS peso,
       round(avg(peso) OVER (PARTITION BY familia), 1) AS promedio,
       round(peso - avg(peso) OVER (PARTITION BY familia), 1) AS diferencia,
       round(peso - 100.0 * sum(n) OVER (PARTITION BY familia) / sum(n) OVER (), 1) AS diferencia_ponderada,
       round(1000.0 * n / clientes, 1) AS por_mil
FROM t ORDER BY nombre, diferencia DESC;

-- nombre: familias_por_anio
-- Pregunta 3. ¿Las diferencias se repiten? Mismos meses (abril a noviembre) de cada año.
WITH r AS (
    SELECT v.nombre, extract(year FROM v.mes)::int AS anio, f.familia, sum(f.reclamos) AS n,
           count(DISTINCT v.mes) AS meses
    FROM v_mensual v JOIN v_mensual_familia f USING (mes, unidad)
    WHERE v.calidad = 'completo' AND extract(month FROM v.mes) BETWEEN 4 AND 11
      AND extract(year FROM v.mes) BETWEEN 2022 AND 2025
      AND v.unidad NOT IN ('BOL', 'LRS')
    GROUP BY 1, 2, 3
), p AS (
    SELECT *, 100.0 * n / sum(n) OVER (PARTITION BY nombre, anio) AS peso FROM r
)
SELECT anio, familia, nombre, round(peso, 1) AS peso,
       round(peso - avg(peso) OVER (PARTITION BY anio, familia), 1) AS diferencia,
       rank() OVER (PARTITION BY anio, familia ORDER BY peso DESC) AS puesto
FROM p WHERE familia IN ('Sin servicio', 'Facturación', 'Voltaje y fases')
ORDER BY familia, anio, puesto;

-- nombre: mapa
SELECT u.unidad, u.nombre, u.latitud, u.longitud,
       round(1000.0 * sum(v.reclamos) / avg(v.clientes)) AS por_mil
FROM v_mensual v JOIN unidades u USING (unidad)
WHERE v.calidad = 'completo' AND v.mes BETWEEN '2025-01-01' AND '2025-11-01'
GROUP BY u.unidad, u.nombre, u.latitud, u.longitud ORDER BY por_mil DESC;
