# analytics.py

from config import (
    SEMAFORO_MARGEN_VERDE, SEMAFORO_MARGEN_AMARILLO,
    SEMAFORO_CA_VERDE, SEMAFORO_CA_AMARILLO,
    SEMAFORO_RIESGO_VERDE, SEMAFORO_RIESGO_AMARILLO,
)


# ==================================================================
# SEMÁFOROS — devuelven siempre (emoji_label, descripción)
# ==================================================================

def semaforo_rentabilidad(margen_porcentual: float) -> tuple:
    """Semáforo de rentabilidad basado en margen %."""
    if margen_porcentual >= SEMAFORO_MARGEN_VERDE:
        return "🟢", "Muy rentable"
    elif margen_porcentual >= SEMAFORO_MARGEN_AMARILLO:
        return "🟡", "Margen ajustado"
    elif margen_porcentual >= 0:
        return "🔴", "Riesgo financiero"
    else:
        return "⚫", "Pérdida neta"


def semaforo_ca(ca: float) -> tuple:
    """Semáforo de conversión alimenticia."""
    if ca <= 0:
        return "⚪", "Sin datos"
    elif ca <= SEMAFORO_CA_VERDE:
        return "🟢", "CA Excelente"
    elif ca <= SEMAFORO_CA_AMARILLO:
        return "🟡", "CA Aceptable"
    else:
        return "🔴", "CA Ineficiente"


def semaforo_riesgo_financiero(precio_actual: float, precio_equilibrio: float) -> tuple:
    """
    Compara el precio real contra el precio mínimo de equilibrio.
    Mide cuánto margen de seguridad tiene el lote ante caída de precios.
    """
    if precio_equilibrio <= 0:
        return "⚪", "Sin datos"
    ratio = precio_actual / precio_equilibrio
    if ratio >= SEMAFORO_RIESGO_VERDE:
        return "🟢", f"Margen seguro ({ratio:.0%} sobre equilibrio)"
    elif ratio >= SEMAFORO_RIESGO_AMARILLO:
        return "🟡", f"Margen ajustado ({ratio:.0%} sobre equilibrio)"
    else:
        return "🔴", f"Precio peligrosamente cerca del equilibrio ({ratio:.0%})"


def semaforo_eficiencia_productiva(ca: float, tasa_mortalidad: float) -> tuple:
    """
    Semáforo compuesto: combina CA y mortalidad.
    Ambos deben estar en zona verde para que el conjunto sea verde.
    """
    icono_ca, _ = semaforo_ca(ca)
    es_ca_ok = icono_ca == "🟢"
    es_mort_ok = tasa_mortalidad <= 3.0

    if es_ca_ok and es_mort_ok:
        return "🟢", "Producción eficiente"
    elif es_ca_ok or es_mort_ok:
        return "🟡", "Eficiencia parcial"
    else:
        return "🔴", "Producción ineficiente"


# ==================================================================
# MÉTRICAS GLOBALES
# Recibe lotes ya procesados por procesar_lote() — una sola fuente de verdad
# ==================================================================

def calcular_metricas_globales(lotes_procesados: list) -> dict | None:
    if not lotes_procesados:
        return None

    margenes = [l["margen_total"] for l in lotes_procesados]
    ingresos = [l["ingreso_total"] for l in lotes_procesados]
    costos = [l["total_costos"] for l in lotes_procesados]
    cas = [l["ca"] for l in lotes_procesados if l["ca"] > 0]
    scores = [l["score"]["total"] for l in lotes_procesados]

    margen_total_global = sum(margenes)
    n = len(lotes_procesados)

    mejor_lote = max(lotes_procesados, key=lambda x: x["margen_total"])
    peor_lote = min(lotes_procesados, key=lambda x: x["margen_total"])
    mejor_score = max(lotes_procesados, key=lambda x: x["score"]["total"])

    return {
        "margen_total_global": round(margen_total_global, 2),
        "margen_promedio": round(margen_total_global / n, 2),
        "ingreso_total_global": round(sum(ingresos), 2),
        "costo_total_global": round(sum(costos), 2),
        "ca_promedio": round(sum(cas) / len(cas), 2) if cas else 0.0,
        "score_promedio": round(sum(scores) / n, 1),
        "cantidad_lotes": n,
        "mejor_lote": {
            "nombre": mejor_lote["nombre"],
            "margen": mejor_lote["margen_total"],
        },
        "peor_lote": {
            "nombre": peor_lote["nombre"],
            "margen": peor_lote["margen_total"],
        },
        "mejor_score": {
            "nombre": mejor_score["nombre"],
            "score": mejor_score["score"]["total"],
        },
    }


# Compatibilidad con código anterior que llame semaforo_margen como str
def semaforo_margen(margen_porcentual: float) -> str:
    icono, label = semaforo_rentabilidad(margen_porcentual)
    return f"{icono} {label}"
