"""Tablas de equivalencias: todo lo que se decidió a mano está aquí."""

# código: (nombre, ciudad de referencia, latitud, longitud)
# Las coordenadas son aproximadas y solo sirven para ubicar la unidad en el mapa.
UNIDADES = {
    "BOL": ("Bolívar", "Guaranda", -1.59, -79.00),
    "EOR": ("El Oro", "Machala", -3.26, -79.96),
    "ESM": ("Esmeraldas", "Esmeraldas", 0.97, -79.65),
    "GLR": ("Guayas Los Ríos", "Daule", -1.86, -79.98),
    "GYE": ("Guayaquil", "Guayaquil", -2.19, -79.89),
    "LRS": ("Los Ríos", "Babahoyo", -1.80, -79.53),
    "MAN": ("Manabí", "Portoviejo", -1.05, -80.45),
    "MLG": ("Milagro", "Milagro", -2.13, -79.59),
    "STD": ("Santo Domingo", "Santo Domingo", -0.25, -79.17),
    "STE": ("Santa Elena", "Santa Elena", -2.23, -80.86),
    "SUC": ("Sucumbíos", "Nueva Loja", 0.09, -76.89),
}

# Entre abril y junio de 2025 parte de los registros trae el nombre largo.
ALIAS_UNIDAD = {
    "guayaquil (cnel)": "GYE", "manabi (cnel)": "MAN",
    "guayas los rios (cnel)": "GLR", "sta. elena (cnel)": "STE",
    "el oro (cnel)": "EOR", "los rios (cnel)": "LRS",
    "esmeraldas (cnel)": "ESM", "milagro (cnel)": "MLG",
    "santo domingo (cnel)": "STD", "sucumbios (cnel)": "SUC",
    "bolivar (cnel)": "BOL", "stdo": "STD",
}

# Agrupación según el diccionario de datos oficial.
ESTADOS = {
    "finalizado": "Cerrado", "cerrado": "Cerrado",
    "nuevo": "Abierto", "abierto": "Abierto",
    "asignado": "En proceso", "en proceso": "En proceso",
    "pendientes": "En proceso", "invalidado": "Invalidado",
}

TIPOS = {
    "tecnicos": "Técnico", "t?cnicos": "Técnico",
    "comerciales": "Comercial", "reclamos comerciales": "Comercial",
    "dano equipo": "Daño de equipos", "dano equipos": "Daño de equipos",
    "reclamos danoequipos": "Daño de equipos",
}

# familia: {clasificación normalizada: nombre final}
# La familia permite comparar antes y después de abril de 2026, cuando CNEL
# cambió la lista de clasificaciones.
FAMILIAS = {
    "Sin servicio": {
        "sin luz en sector/corto circuito": "Sin luz en sector/corto circuito",
        "sin luz en domicilio": "Sin luz en domicilio",
        "no programadas sin servicio": "No programadas sin servicio",
        "sector sin servicio": "Sector sin servicio",
        "falta de servicio": "Falta de servicio",
    },
    "Alumbrado público": {
        "luminaria apagada en la noche": "Luminaria apagada en la noche",
        "luminaria danada": "Luminaria dañada",
        "luminaria prendida en el dia": "Luminaria prendida en el día",
        "luminaria prendida en el d?a": "Luminaria prendida en el día",
        "fallo de la alumbrado publico": "Fallo del alumbrado público",
        "alumbrado publico apagado en la noche": "Alumbrado público apagado en la noche",
        "alumbrado publico intermitente": "Alumbrado público intermitente",
        "alumbrado publico encendido en el dia": "Alumbrado público encendido en el día",
    },
    "Voltaje y fases": {
        "variacion de voltaje": "Variación de voltaje",
        "fluctuaciones de voltaje": "Fluctuaciones de voltaje",
        "bajo voltaje": "Bajo voltaje",
        "voltaje bajo": "Bajo voltaje",
        "voltaje alto": "Alto voltaje",
        "servicio sin una fase": "Servicio sin una fase",
        "falta de fase": "Servicio sin una fase",
    },
    "Redes y postes": {
        "chispas en acometida/red/medidor": "Chispas en acometida/red/medidor",
        "linea en el suelo": "Línea en el suelo",
        "linea baja": "Línea baja",
        "lineas rotas/arrancadas": "Líneas rotas/arrancadas",
        "acometida en el suelo": "Acometida en el suelo",
        "acometida baja": "Acometida baja",
        "poste en mal estado": "Poste en mal estado",
        "poste desplomado o en mal estado": "Poste desplomado o en mal estado",
        "poste chocado": "Poste chocado",
        "vegetacion sobre lineas/podar arboles": "Vegetación sobre líneas/podar árboles",
        "cortocircuito en la red": "Cortocircuito en la red",
        "cortocircuito en la acometida / medidor": "Cortocircuito en la acometida/medidor",
        "da?o en redes subterraneas": "Daño en redes subterráneas",
        "fusibles quemados o automatico actuado": "Fusibles quemados o automático actuado",
    },
    "Facturación": {
        "reclamo por facturacion": "Reclamo por facturación",
        "reclamos facturacion": "Reclamo por facturación",
        "mala aplicacion de tarifa": "Mala aplicación de tarifa",
        "duplicado de planilla": "Duplicado de planilla",
        "no recibe la planilla/factura": "No recibe la planilla/factura",
        "pago no reflejado": "Pago no reflejado",
        "cobro de cortes no realizados": "Cobro de cortes no realizados",
        "liquidacion de infracciones": "Liquidación de infracciones",
        "reclamos recaudacion": "Reclamos de recaudación",
    },
    "Atención y medidores": {
        "fallas en el medidor": "Fallas en el medidor",
        "revision del medidor": "Revisión del medidor",
        "demora en atencion a solicitudes": "Demora en atención a solicitudes",
        "no le reconectan el servicio": "No le reconectan el servicio",
        "reconexion del servicio": "Reconexión del servicio",
        "reclamos para trabajo de campo": "Reclamos para trabajo de campo",
        "servicio duplicado": "Servicio duplicado",
        "pec": "Reclamos PEC", "reclamos pec": "Reclamos PEC",
    },
    "Daño de equipos": {
        "dano de equipos": "Daño de equipos", "dano equipos": "Daño de equipos",
    },
    "Otros": {
        "no programadas con servicio": "No programadas con servicio",
        "programadas": "Programadas",
        "emergencias ecu 911/ bomberos/ policia nacional": "Emergencias ECU 911/bomberos/policía",
        "otros": "Otros", "servicio normal": "Servicio normal",
        "": "Sin clasificar",
    },
}
CLASIFICACIONES = {k: (nombre, fam) for fam, d in FAMILIAS.items() for k, nombre in d.items()}

# Meses que no se deben usar para entrenar ni comparar sin aclararlo.
MESES_ESPECIALES = {
    "2024-12": ("parcial", "El archivo se creó el 18-dic-2024, antes de cerrar el mes."),
    "2025-12": ("sospechoso", "Baja brusca sin explicación en los metadatos (creado el 20-ene-2026)."),
    "2026-09": ("parcial", "El archivo se creó el 7-sep-2026, al inicio del mes."),
}
# Último mes cuya calidad se revisó a mano. limpiar.py se detiene si llegan meses posteriores.
REVISADO_HASTA = "2026-09"
# Problemas que afectan solo a una unidad: (unidad, desde, hasta, motivo).
UNIDADES_INCOMPLETAS = [
    ("BOL", "2021-07", "2024-06", "Casi sin reclamos registrados; el registro es regular desde 2024-07."),
    ("LRS", "2024-04", "2024-06", "No hay ningún reclamo técnico registrado en estos meses."),
]
CAMBIO_SISTEMA = "2026-04"  # nuevos códigos de trámite y nuevas clasificaciones
