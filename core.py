# core.py

from config import (
    SCORE_MARGEN_PESO, SCORE_MARGEN_OPTIMO,
    SCORE_CA_PESO, SCORE_CA_OPTIMO, SCORE_CA_LIMITE,
    SCORE_MORT_PESO, SCORE_MORT_UMBRAL_IDEAL, SCORE_MORT_UMBRAL_CRITICO,
    SCORE_DIAS_PESO, SCORE_DIAS_MINIMO, SCORE_DIAS_MAXIMO,
    SCORE_ELITE, SCORE_BUENO, SCORE_ACEPTABLE, SCORE_DEFICIENTE,
)


# ==================================================================
# CONTRATO FIJO — procesar_lote()
# Siempre devuelve la misma estructura. Sin KeyError posibles.
# ==================================================================

def procesar_lote(lote: dict) -> dict:
    """
    Función pura. Recibe un lote crudo y devuelve el contrato fijo.
    Todos los campos tienen valor por defecto. Nunca None, nunca ausente.
    """
    animales_actuales: int = lote["cantidad_inicial"]
    total_costos: float = 0.0
    ingreso_total: float = 0.0
    total_kg_ganados: float = 0.0
    total_alimento: float = 0.0
    dias_totales: int = 0
    costo_acumulado_por_animal: float = 0.0
    perdida_mortalidad: float = 0.0
    costo_alimento_total: float = 0.0
    peso_inicio_lote: float = 0.0
    peso_fin_lote: float = 0.0

    fases_procesadas = []

    for idx, fase in enumerate(lote.get("fases", [])):
        bajas: int = int(fase.get("cantidad_bajas", 0))
        animales_inicio: int = animales_actuales
        dias_fase: int = int(fase.get("dias", 0))

        c_alimento: float = float(fase.get("costo_alimento_total", 0.0))
        c_sanitario: float = float(fase.get("costo_sanitario", 0.0))
        c_otros: float = float(fase.get("otros_costos", 0.0))
        costo_fase: float = c_alimento + c_sanitario + c_otros

        consumo_fase: float = float(fase.get("consumo_total", 0.0))
        peso_inicio: float = float(fase.get("peso_inicio", 0.0))
        peso_fin: float = float(fase.get("peso_fin", 0.0))
        precio_venta_kg: float = float(fase.get("precio_venta_kg", 0.0))

        if idx == 0:
            peso_inicio_lote = peso_inicio
        peso_fin_lote = peso_fin

        peso_ganado: float = max(0.0, peso_fin - peso_inicio)
        animales_fin: int = max(0, animales_inicio - bajas)
        kg_producidos_fase: float = peso_ganado * animales_fin

        costo_fase_por_animal: float = (
            costo_fase / animales_inicio if animales_inicio > 0 else 0.0
        )

        # Costo hundido: fases previas + 50% de esta fase
        if bajas > 0:
            perdida_mortalidad += bajas * (
                costo_acumulado_por_animal + costo_fase_por_animal * 0.5
            )

        costo_acumulado_por_animal += costo_fase_por_animal

        costo_por_kg: float = 0.0
        if kg_producidos_fase > 0:
            costo_por_kg = round(costo_fase / kg_producidos_fase, 2)

        total_costos += costo_fase
        costo_alimento_total += c_alimento
        total_kg_ganados += kg_producidos_fase
        total_alimento += consumo_fase
        dias_totales += dias_fase
        animales_actuales = animales_fin

        if precio_venta_kg > 0:
            ingreso_total = animales_fin * peso_fin * precio_venta_kg

        fases_procesadas.append({
            "nombre_fase": str(fase.get("nombre_fase", f"Fase {idx + 1}")),
            "dias": dias_fase,
            "peso_inicio": round(peso_inicio, 2),
            "peso_fin": round(peso_fin, 2),
            "peso_ganado": round(peso_ganado, 2),
            "consumo_total": round(consumo_fase, 2),
            "costo_alimento_total": round(c_alimento, 2),
            "costo_sanitario": round(c_sanitario, 2),
            "otros_costos": round(c_otros, 2),
            "costo_total_fase": round(costo_fase, 2),
            "costo_por_kg_ganado": costo_por_kg,
            "cantidad_bajas": bajas,
            "animales_inicio": animales_inicio,
            "animales_fin": animales_fin,
            "precio_venta_kg": round(precio_venta_kg, 2),
            "observaciones_fase": str(fase.get("observaciones_fase", "")),
        })

    muertos_totales: int = lote["cantidad_inicial"] - animales_actuales
    tasa_mortalidad: float = (
        muertos_totales / lote["cantidad_inicial"] * 100
        if lote["cantidad_inicial"] > 0 else 0.0
    )
    margen_total: float = ingreso_total - total_costos
    margen_porcentual: float = (
        margen_total / ingreso_total * 100 if ingreso_total > 0 else 0.0
    )
    costo_unitario: float = (
        total_costos / animales_actuales if animales_actuales > 0 else 0.0
    )
    ca: float = (
        round(total_alimento / total_kg_ganados, 2) if total_kg_ganados > 0 else 0.0
    )

    score = calcular_score(
        margen_porcentual=margen_porcentual,
        ca=ca,
        tasa_mortalidad=tasa_mortalidad,
        dias_totales=dias_totales,
    )

    return {
        "id": str(lote.get("id", "")),
        "nombre": str(lote.get("nombre", "")),
        "fecha": str(lote.get("fecha", "")),
        "cantidad_inicial": int(lote["cantidad_inicial"]),
        "animales_vivos": animales_actuales,
        "muertos_totales": muertos_totales,
        "tasa_mortalidad": round(tasa_mortalidad, 2),
        "total_costos": round(total_costos, 2),
        "costo_alimento_total": round(costo_alimento_total, 2),
        "ingreso_total": round(ingreso_total, 2),
        "margen_total": round(margen_total, 2),
        "margen_porcentual": round(margen_porcentual, 2),
        "costo_unitario": round(costo_unitario, 2),
        "total_kg_ganados": round(total_kg_ganados, 2),
        "peso_inicio_lote": round(peso_inicio_lote, 2),
        "peso_fin_lote": round(peso_fin_lote, 2),
        "ca": ca,
        "dias_totales": dias_totales,
        "perdida_mortalidad": round(perdida_mortalidad, 2),
        "score": score,
        "fases": fases_procesadas,
    }


# ==================================================================
# SCORE GLOBAL DEL LOTE (0–100)
# ==================================================================

def calcular_score(
    margen_porcentual: float,
    ca: float,
    tasa_mortalidad: float,
    dias_totales: int,
) -> dict:
    """Devuelve score desglosado y total. Cada componente es auditable."""

    s_margen = min(
        max(margen_porcentual, 0) / SCORE_MARGEN_OPTIMO * SCORE_MARGEN_PESO,
        float(SCORE_MARGEN_PESO),
    )

    if ca <= 0:
        s_ca = 0.0
    elif ca <= SCORE_CA_OPTIMO:
        s_ca = float(SCORE_CA_PESO)
    elif ca <= SCORE_CA_LIMITE:
        s_ca = (SCORE_CA_LIMITE - ca) / (SCORE_CA_LIMITE - SCORE_CA_OPTIMO) * SCORE_CA_PESO
    else:
        s_ca = 0.0

    if tasa_mortalidad <= SCORE_MORT_UMBRAL_IDEAL:
        s_mort = float(SCORE_MORT_PESO)
    elif tasa_mortalidad <= SCORE_MORT_UMBRAL_CRITICO:
        rango = SCORE_MORT_UMBRAL_CRITICO - SCORE_MORT_UMBRAL_IDEAL
        exceso = tasa_mortalidad - SCORE_MORT_UMBRAL_IDEAL
        s_mort = SCORE_MORT_PESO - (exceso / rango * (SCORE_MORT_PESO * 0.75))
    else:
        exceso_critico = tasa_mortalidad - SCORE_MORT_UMBRAL_CRITICO
        s_mort = max(0.0, SCORE_MORT_PESO * 0.25 - exceso_critico * 2)

    if dias_totales <= SCORE_DIAS_MINIMO:
        s_dias = float(SCORE_DIAS_PESO)
    elif dias_totales >= SCORE_DIAS_MAXIMO:
        s_dias = 0.0
    else:
        rango = SCORE_DIAS_MAXIMO - SCORE_DIAS_MINIMO
        exceso = dias_totales - SCORE_DIAS_MINIMO
        s_dias = (1 - exceso / rango) * SCORE_DIAS_PESO

    total = round(min(s_margen + s_ca + s_mort + s_dias, 100.0), 1)

    return {
        "total": total,
        "margen": round(s_margen, 1),
        "ca": round(s_ca, 1),
        "mortalidad": round(s_mort, 1),
        "dias": round(s_dias, 1),
    }


def categoria_score(score_total: float) -> tuple:
    if score_total >= SCORE_ELITE:
        return "🟢 Lote de élite", "green"
    elif score_total >= SCORE_BUENO:
        return "🟡 Buen desempeño", "gold"
    elif score_total >= SCORE_ACEPTABLE:
        return "🟠 Desempeño aceptable", "orange"
    elif score_total >= SCORE_DEFICIENTE:
        return "🔴 Lote deficiente", "red"
    else:
        return "⚫ Crítico", "black"


# ==================================================================
# PUNTO DE EQUILIBRIO
# ==================================================================

def precio_minimo_equilibrio(
    total_costos: float,
    peso_fin: float,
    animales_vivos: int,
) -> float:
    kg_totales = peso_fin * animales_vivos
    if kg_totales <= 0:
        return 0.0
    return round(total_costos / kg_totales, 2)


def mortalidad_maxima_tolerable(
    total_costos: float,
    precio_kg: float,
    peso_fin: float,
    cantidad_inicial: int,
) -> int:
    if precio_kg <= 0 or peso_fin <= 0:
        return 0
    ingreso_por_animal = precio_kg * peso_fin
    animales_minimos = total_costos / ingreso_por_animal
    return max(0, int(cantidad_inicial - animales_minimos))


def kg_minimos_para_cubrir_costos(total_costos: float, precio_kg: float) -> float:
    if precio_kg <= 0:
        return 0.0
    return round(total_costos / precio_kg, 2)


# ==================================================================
# SIMULADOR MULTI-VARIABLE
# ==================================================================

def simular_escenario(
    lote_procesado: dict,
    precio_kg: float,
    mortalidad_adicional_pct: float,
    variacion_costo_alimento_pct: float,
) -> dict:
    """
    Simula un escenario sobre un lote ya procesado.
    app.py solo renderiza el resultado, no hace cálculos.

    - precio_kg: precio de venta simulado
    - mortalidad_adicional_pct: % adicional sobre cantidad_inicial (ej: 2.0 = +2%)
    - variacion_costo_alimento_pct: % cambio en costo alimento (ej: 10.0 = +10%)
    """
    cantidad_inicial: int = lote_procesado["cantidad_inicial"]
    animales_vivos_real: int = lote_procesado["animales_vivos"]
    total_costos_real: float = lote_procesado["total_costos"]
    costo_alimento_real: float = lote_procesado["costo_alimento_total"]
    peso_fin: float = lote_procesado["peso_fin_lote"]

    bajas_adicionales: int = int(cantidad_inicial * mortalidad_adicional_pct / 100)
    animales_vivos_sim: int = max(0, animales_vivos_real - bajas_adicionales)

    costo_alimento_sim: float = costo_alimento_real * (
        1 + variacion_costo_alimento_pct / 100
    )
    delta_alimento: float = costo_alimento_sim - costo_alimento_real
    costo_sim: float = total_costos_real + delta_alimento

    ingreso_sim: float = animales_vivos_sim * peso_fin * precio_kg
    margen_abs_sim: float = ingreso_sim - costo_sim
    margen_pct_sim: float = (
        margen_abs_sim / ingreso_sim * 100 if ingreso_sim > 0 else 0.0
    )

    precio_eq: float = precio_minimo_equilibrio(costo_sim, peso_fin, animales_vivos_sim)
    impacto_vs_real: float = margen_abs_sim - lote_procesado["margen_total"]

    return {
        "animales_vivos_simulados": animales_vivos_sim,
        "bajas_adicionales": bajas_adicionales,
        "costo_simulado": round(costo_sim, 2),
        "ingreso_simulado": round(ingreso_sim, 2),
        "margen_absoluto": round(margen_abs_sim, 2),
        "margen_porcentual": round(margen_pct_sim, 2),
        "precio_equilibrio": precio_eq,
        "impacto_vs_real": round(impacto_vs_real, 2),
        "es_rentable": margen_abs_sim > 0,
    }


# ==================================================================
# UTILIDADES
# ==================================================================

def aplicar_herencia_peso(fases: list) -> list:
    for i in range(1, len(fases)):
        fases[i]["peso_inicio"] = fases[i - 1]["peso_fin"]
    return fases


def calcular_ingreso(peso_final: float, precio_kg: float, cantidad_vivos: int) -> float:
    return round(peso_final * precio_kg * cantidad_vivos, 2)


def calcular_margen(ingreso: float, costo_total: float) -> float:
    if ingreso == 0:
        return 0.0
    return round((ingreso - costo_total) / ingreso * 100, 2)
