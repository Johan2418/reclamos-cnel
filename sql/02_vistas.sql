SET search_path TO cnel;

CREATE INDEX idx_reclamos_mes_unidad ON reclamos (mes, unidad);

-- Una fila por mes y unidad. Es la base del modelo de predicción.
-- En los meses sin datos, reclamos queda en NULL: no publicaron, no es cero.
CREATE MATERIALIZED VIEW v_mensual AS
SELECT m.mes, u.unidad, u.nombre,
       CASE WHEN m.calidad = 'completo' AND i.unidad IS NOT NULL THEN 'parcial'
            ELSE m.calidad END AS calidad,
       m.sistema,
       CASE WHEN m.calidad <> 'sin datos' THEN coalesce(r.total, 0) END AS reclamos,
       c.clientes, c.estimado AS clientes_estimado,
       CASE WHEN m.calidad <> 'sin datos'
            THEN round(1000.0 * coalesce(r.total, 0) / c.clientes, 2) END AS reclamos_por_mil
FROM meses m
CROSS JOIN unidades u
JOIN clientes c ON c.mes = m.mes AND c.unidad = u.unidad
LEFT JOIN unidades_incompletas i ON i.mes = m.mes AND i.unidad = u.unidad
LEFT JOIN (SELECT mes, unidad, count(*) AS total FROM reclamos GROUP BY mes, unidad) r
       ON r.mes = m.mes AND r.unidad = u.unidad;

-- Detalle por familia: comparable antes y después de abril de 2026.
CREATE MATERIALIZED VIEW v_mensual_familia AS
SELECT r.mes, r.unidad, k.tipo, k.familia, count(*) AS reclamos
FROM reclamos r JOIN clasificaciones k USING (clasificacion_id)
GROUP BY r.mes, r.unidad, k.tipo, k.familia;
