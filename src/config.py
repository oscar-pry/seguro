"""
Reglas editables de estandarización.

Objetivo: que el dashboard sea mantenible (cambios de categorías sin tocar lógica).
"""

# Unificación explícita de IPS + variantes frecuentes
INSURANCE_MAP = {
    "ips": "IPS",
    "i.p.s": "IPS",
    "i p s": "IPS",
    "instituto de previsión social": "IPS",
    "instituto de prevision social": "IPS",
    "seguro ips": "IPS",
}

# Zona: variantes → estándar
ZONE_MAP = {
    "urbana": "Urbana",
    "rural": "Rural",
    # si aparece otra cosa → "Desconocido"
}

# Departamento: ejemplos (se puede ampliar si el dataset trae variantes)
DEPT_MAP = {
    "pdte. hayes": "Presidente Hayes",
    "pdte hayes": "Presidente Hayes",
    "pte. hayes": "Presidente Hayes",
    "pte hayes": "Presidente Hayes",
}
