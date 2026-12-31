-- Se puede ejecutar varias veces: borra y vuelve a crear solo el esquema "cnel".
DROP SCHEMA IF EXISTS cnel CASCADE;
CREATE SCHEMA cnel;
SET search_path TO cnel;

CREATE TABLE unidades (
    unidad            char(3) PRIMARY KEY,
    nombre            text NOT NULL,
    ciudad_referencia text NOT NULL,
    latitud           numeric(6,3) NOT NULL,
    longitud          numeric(6,3) NOT NULL
);

CREATE TABLE meses (
    mes     date PRIMARY KEY CHECK (extract(day FROM mes) = 1),
    calidad text NOT NULL CHECK (calidad IN ('completo', 'parcial', 'sospechoso', 'sin datos')),
    sistema text NOT NULL CHECK (sistema IN ('anterior', 'nuevo')),
    nota    text
);

-- Meses en que una unidad concreta tiene registros incompletos.
CREATE TABLE unidades_incompletas (
    mes    date NOT NULL REFERENCES meses,
    unidad char(3) NOT NULL REFERENCES unidades,
    motivo text NOT NULL,
    PRIMARY KEY (mes, unidad)
);

CREATE TABLE clasificaciones (
    clasificacion_id smallint PRIMARY KEY,
    tipo             text NOT NULL,
    familia          text NOT NULL,
    clasificacion    text NOT NULL,
    UNIQUE (tipo, familia, clasificacion)
);

CREATE TABLE clientes (
    mes      date NOT NULL REFERENCES meses,
    unidad   char(3) NOT NULL REFERENCES unidades,
    clientes integer NOT NULL CHECK (clientes > 0),
    estimado boolean NOT NULL,
    PRIMARY KEY (mes, unidad)
);

CREATE TABLE reclamos (
    id_tramite       bigint PRIMARY KEY,
    unidad           char(3) NOT NULL REFERENCES unidades,
    mes              date NOT NULL REFERENCES meses,
    estado           text NOT NULL CHECK (estado IN ('Cerrado', 'Abierto', 'En proceso', 'Invalidado')),
    clasificacion_id smallint NOT NULL REFERENCES clasificaciones
);
