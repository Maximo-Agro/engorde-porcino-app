# app.py
# Responsabilidad única: renderizado.
# Ningún cálculo económico vive acá.

import streamlit as st
from datetime import datetime

from core import (
    procesar_lote,
    aplicar_herencia_peso,
    simular_escenario,
    precio_minimo_equilibrio,
    mortalidad_maxima_tolerable,
    kg_minimos_para_cubrir_costos,
    categoria_score,
)
from storage import cargar_lotes, guardar_lotes, nuevo_lote_base
from analytics import (
    semaforo_rentabilidad,
    semaforo_ca,
    semaforo_riesgo_financiero,
    semaforo_eficiencia_productiva,
    calcular_metricas_globales,
)
from config import (
    SIM_PRECIO_MIN, SIM_PRECIO_MAX, SIM_PRECIO_STEP,
    SIM_MORT_ADICIONAL_MIN, SIM_MORT_ADICIONAL_MAX, SIM_MORT_ADICIONAL_STEP,
    SIM_COSTO_ALIM_MIN, SIM_COSTO_ALIM_MAX, SIM_COSTO_ALIM_STEP,
)

# ------------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------------

st.set_page_config(
    page_title="Sistema Porcino Pro",
    page_icon="🐷",
    layout="wide",
)

# ------------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------------

if "lotes" not in st.session_state:
    st.session_state.lotes = cargar_lotes()

if "cantidad_fases" not in st.session_state:
    st.session_state.cantidad_fases = 1


# ==================================================================
# FUNCIONES DE RENDERIZADO
# ==================================================================

def _render_fase(i: int, cantidad_fases: int, peso_fin_anterior: float) -> dict:
    """Renderiza el formulario de una fase. Devuelve el dict de datos."""
    with st.expander(f"📌 Fase {i + 1}", expanded=(i == 0)):
        nombre_fase = st.text_input("Nombre de la fase", value=f"Fase {i + 1}", key=f"nf_{i}")
        dias = st.number_input("Días de duración", min_value=1, value=30, key=f"dias_{i}")

        col_a, col_b = st.columns(2)
        with col_a:
            if i == 0:
                peso_inicio = st.number_input(
                    "Peso inicio (kg)", min_value=0.0, value=25.0, step=0.5, key=f"pi_{i}"
                )
            else:
                peso_inicio = peso_fin_anterior
                st.markdown("**Peso inicio (kg)**")
                st.info(f"🔗 Heredado: **{peso_inicio} kg**")

            consumo_total = st.number_input(
                "Alimento consumido (kg)", min_value=0.0, value=0.0, step=10.0, key=f"cons_{i}"
            )

        with col_b:
            peso_fin = st.number_input(
                "Peso fin (kg)",
                min_value=0.0,
                value=round(peso_inicio + 35.0, 1),
                step=0.5,
                key=f"pf_{i}",
            )
            costo_alimento = st.number_input(
                "Costo alimento ($)", min_value=0.0, value=0.0, step=100.0, key=f"ca_{i}"
            )

        col_c, col_d = st.columns(2)
        with col_c:
            costo_sanitario = st.number_input(
                "Costo sanitario ($)", min_value=0.0, value=0.0, step=50.0, key=f"cs_{i}"
            )
        with col_d:
            otros_costos = st.number_input(
                "Otros costos ($)", min_value=0.0, value=0.0, step=50.0, key=f"oc_{i}"
            )

        cantidad_bajas = st.number_input("Bajas en esta fase", min_value=0, value=0, key=f"baj_{i}")

        precio_venta = 0.0
        if i == cantidad_fases - 1:
            precio_venta = st.number_input(
                "💲 Precio de venta ($/kg) — solo fase final",
                min_value=0.0, value=0.0, step=50.0, key=f"pv_{i}"
            )

        observaciones_fase = st.text_area("Observaciones", key=f"obs_{i}", height=68)

    return {
        "nombre_fase": nombre_fase,
        "dias": dias,
        "peso_inicio": peso_inicio,
        "peso_fin": peso_fin,
        "consumo_total": consumo_total,
        "costo_alimento_total": costo_alimento,
        "costo_sanitario": costo_sanitario,
        "otros_costos": otros_costos,
        "precio_venta_kg": precio_venta,
        "cantidad_bajas": cantidad_bajas,
        "observaciones_fase": observaciones_fase,
    }


def _render_score(score: dict, nombre_lote: str) -> None:
    """Renderiza el score con desglose visual."""
    total = score["total"]
    categoria, _ = categoria_score(total)

    st.markdown("### 🏅 Score del Lote")
    col1, col2 = st.columns([1, 2])

    with col1:
        st.metric("Score Global", f"{total} / 100")
        st.caption(categoria)

    with col2:
        col_a, col_b, col_c, col_d = st.columns(4)
        col_a.metric("Margen", f"{score['margen']}/40")
        col_b.metric("CA", f"{score['ca']}/30")
        col_c.metric("Mortalidad", f"{score['mortalidad']}/20")
        col_d.metric("Ciclo", f"{score['dias']}/10")

    # Barra de progreso
    st.progress(int(total))


def _render_semaforos(lote_procesado: dict) -> None:
    """Renderiza los 3 semáforos estratégicos."""
    st.markdown("### 🚦 Semáforos Estratégicos")

    precio_eq = precio_minimo_equilibrio(
        lote_procesado["total_costos"],
        lote_procesado["peso_fin_lote"],
        lote_procesado["animales_vivos"],
    )

    precio_real = lote_procesado["fases"][-1]["precio_venta_kg"] if lote_procesado["fases"] else 0

    icono_rent, label_rent = semaforo_rentabilidad(lote_procesado["margen_porcentual"])
    icono_riesgo, label_riesgo = semaforo_riesgo_financiero(precio_real, precio_eq)
    icono_ef, label_ef = semaforo_eficiencia_productiva(
        lote_procesado["ca"], lote_procesado["tasa_mortalidad"]
    )

    col1, col2, col3 = st.columns(3)
    col1.metric(f"{icono_rent} Rentabilidad", label_rent, f"{lote_procesado['margen_porcentual']:.1f}%")
    col2.metric(f"{icono_riesgo} Riesgo Financiero", label_riesgo, f"Eq: ${precio_eq:,.0f}/kg")
    col3.metric(f"{icono_ef} Eficiencia Productiva", label_ef, f"CA: {lote_procesado['ca']}")


def _render_punto_equilibrio(lote_procesado: dict) -> None:
    """Renderiza métricas de punto de equilibrio."""
    st.markdown("### ⚖️ Punto de Equilibrio")

    precio_eq = precio_minimo_equilibrio(
        lote_procesado["total_costos"],
        lote_procesado["peso_fin_lote"],
        lote_procesado["animales_vivos"],
    )

    precio_real = lote_procesado["fases"][-1]["precio_venta_kg"] if lote_procesado["fases"] else 0

    mort_max = mortalidad_maxima_tolerable(
        lote_procesado["total_costos"],
        precio_real,
        lote_procesado["peso_fin_lote"],
        lote_procesado["cantidad_inicial"],
    )

    kg_min = kg_minimos_para_cubrir_costos(lote_procesado["total_costos"], precio_real)

    col1, col2, col3 = st.columns(3)
    col1.metric("Precio mínimo de venta", f"${precio_eq:,.2f}/kg")
    col2.metric("Mortalidad máxima tolerable", f"{mort_max} animales")
    col3.metric("Kg mínimos a vender", f"{kg_min:,.0f} kg")


def _render_simulador(lote: dict, lote_procesado: dict) -> None:
    """
    Simulador multi-variable. Toda la lógica va a core.simular_escenario().
    app.py solo renderiza inputs y resultados.
    Usa lote['id'] como base de key → nunca duplicados.
    """
    lote_id = lote["id"]
    ultima_fase = lote_procesado["fases"][-1] if lote_procesado["fases"] else {}
    precio_real = ultima_fase.get("precio_venta_kg", 0.0)
    precio_base = max(SIM_PRECIO_MIN, min(int(precio_real or 1000), SIM_PRECIO_MAX))

    st.markdown("### 🎯 Simulador de Escenarios")

    col1, col2, col3 = st.columns(3)

    with col1:
        precio_sim = st.slider(
            "💲 Precio de venta ($/kg)",
            min_value=SIM_PRECIO_MIN,
            max_value=SIM_PRECIO_MAX,
            value=precio_base,
            step=SIM_PRECIO_STEP,
            key=f"sim_precio_{lote_id}",  # UUID — nunca duplicado
        )

    with col2:
        mort_sim = st.slider(
            "💀 Mortalidad adicional (%)",
            min_value=SIM_MORT_ADICIONAL_MIN,
            max_value=SIM_MORT_ADICIONAL_MAX,
            value=0.0,
            step=SIM_MORT_ADICIONAL_STEP,
            key=f"sim_mort_{lote_id}",
        )

    with col3:
        costo_alim_sim = st.slider(
            "🌽 Variación costo alimento (%)",
            min_value=SIM_COSTO_ALIM_MIN,
            max_value=SIM_COSTO_ALIM_MAX,
            value=0.0,
            step=SIM_COSTO_ALIM_STEP,
            key=f"sim_alim_{lote_id}",
        )

    # Todo el cálculo en core.py
    resultado = simular_escenario(
        lote_procesado=lote_procesado,
        precio_kg=precio_sim,
        mortalidad_adicional_pct=mort_sim,
        variacion_costo_alimento_pct=costo_alim_sim,
    )

    # Renderizado de resultados
    st.markdown("---")
    col_r1, col_r2, col_r3, col_r4 = st.columns(4)

    col_r1.metric("Ingreso simulado", f"${resultado['ingreso_simulado']:,.0f}")
    col_r2.metric("Margen simulado", f"{resultado['margen_porcentual']:.1f}%")
    col_r3.metric(
        "Impacto vs real",
        f"${resultado['impacto_vs_real']:,.0f}",
        delta=f"${resultado['impacto_vs_real']:,.0f}",
        delta_color="normal",
    )
    col_r4.metric("Precio de equilibrio", f"${resultado['precio_equilibrio']:,.2f}/kg")

    if resultado["es_rentable"]:
        st.success(f"✅ Escenario rentable — {resultado['animales_vivos_simulados']} animales vivos")
    else:
        st.error(f"❌ Escenario en pérdida — {resultado['animales_vivos_simulados']} animales vivos")

    if resultado["bajas_adicionales"] > 0:
        st.caption(f"⚠️ Bajas adicionales simuladas: {resultado['bajas_adicionales']} animales")


def _render_detalle_fases(fases_procesadas: list) -> None:
    st.markdown("### 📋 Detalle por Fase")
    for fase in fases_procesadas:
        with st.container():
            col1, col2, col3, col4 = st.columns(4)
            col1.markdown(f"**{fase['nombre_fase']}**")
            col2.metric("Peso ganado", f"{fase['peso_ganado']} kg")
            col3.metric("Costo fase", f"${fase['costo_total_fase']:,.0f}")
            col4.metric("Bajas", fase["cantidad_bajas"])


# ==================================================================
# SECCIÓN: CREAR LOTE
# ==================================================================

st.title("🐷 Sistema Porcino Pro")

with st.container():
    st.markdown("## ➕ Crear Nuevo Lote")

    col1, col2 = st.columns(2)
    with col1:
        nombre_lote = st.text_input("Nombre del lote", placeholder="Ej: Lote Enero 2025")
        cantidad_inicial = st.number_input("Cantidad inicial de animales", min_value=1, value=100)
    with col2:
        fecha = st.date_input("Fecha de inicio", value=datetime.today())
        nueva_cantidad = st.number_input(
            "Cantidad de fases", min_value=1, max_value=6,
            value=st.session_state.cantidad_fases, key="n_fases_input"
        )
        if nueva_cantidad != st.session_state.cantidad_fases:
            st.session_state.cantidad_fases = nueva_cantidad
            st.rerun()

    cantidad_fases = st.session_state.cantidad_fases

    st.markdown("---")
    st.subheader("📊 Fases del Lote")

    fases = []
    peso_fin_acumulado = 25.0

    for i in range(cantidad_fases):
        fase_data = _render_fase(i, cantidad_fases, peso_fin_acumulado)
        fases.append(fase_data)
        peso_fin_acumulado = fase_data["peso_fin"]

    st.markdown("---")
    observaciones_generales = st.text_area("📝 Observaciones generales del lote", height=80)

    if st.button("💾 Guardar Lote", type="primary"):
        if not nombre_lote.strip():
            st.warning("⚠️ Ingresá un nombre para el lote antes de guardar.")
        else:
            nuevo_lote = nuevo_lote_base(
                nombre=nombre_lote.strip(),
                fecha=str(fecha),
                cantidad_inicial=cantidad_inicial,
                observaciones=observaciones_generales,
                fases=fases,
            )
            st.session_state.lotes.append(nuevo_lote)
            guardar_lotes(st.session_state.lotes)
            st.success(f"✅ Lote **{nombre_lote}** guardado correctamente.")
            st.rerun()


# ==================================================================
# SECCIÓN: DASHBOARD GENERAL
# ==================================================================

st.markdown("---")
st.title("📊 Dashboard General")

if not st.session_state.lotes:
    st.info("No hay lotes cargados todavía.")
else:
    lotes_procesados = [procesar_lote(l) for l in st.session_state.lotes]
    metricas = calcular_metricas_globales(lotes_procesados)

    if metricas:
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Margen Total", f"${metricas['margen_total_global']:,.0f}")
        col2.metric("Margen Promedio", f"${metricas['margen_promedio']:,.0f}")
        col3.metric("Ingreso Global", f"${metricas['ingreso_total_global']:,.0f}")
        col4.metric("CA Promedio", f"{metricas['ca_promedio']:.2f}")
        col5.metric("Score Promedio", f"{metricas['score_promedio']:.0f}/100")

        icono_ca, label_ca = semaforo_ca(metricas["ca_promedio"])
        st.caption(f"{icono_ca} {label_ca}")

        st.markdown("### 🏆 Ranking")
        col_a, col_b, col_c = st.columns(3)
        col_a.success(
            f"🥇 **Mejor margen:** {metricas['mejor_lote']['nombre']} "
            f"— ${metricas['mejor_lote']['margen']:,.0f}"
        )
        col_b.error(
            f"🔴 **Peor margen:** {metricas['peor_lote']['nombre']} "
            f"— ${metricas['peor_lote']['margen']:,.0f}"
        )
        col_c.info(
            f"🏅 **Mejor score:** {metricas['mejor_score']['nombre']} "
            f"— {metricas['mejor_score']['score']}/100"
        )


# ==================================================================
# SECCIÓN: HISTORIAL DE LOTES
# ==================================================================

st.markdown("---")
st.title("📚 Historial de Lotes")

if not st.session_state.lotes:
    st.info("No hay lotes guardados todavía.")
else:
    for lote in st.session_state.lotes:
        # Seguridad: garantizar ID en memoria si falta (datos muy viejos)
        if "id" not in lote:
            import uuid as _uuid
            lote["id"] = str(_uuid.uuid4())

        lote_procesado = procesar_lote(lote)
        score = lote_procesado["score"]
        categoria, _ = categoria_score(score["total"])

        with st.expander(
            f"🐷 {lote_procesado['nombre']}  |  {lote_procesado['fecha']}  "
            f"|  Score: {score['total']}/100  |  Margen: ${lote_procesado['margen_total']:,.0f}",
            expanded=False,
        ):
            # Métricas principales
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Costo Total", f"${lote_procesado['total_costos']:,.0f}")
            col2.metric("Ingreso Total", f"${lote_procesado['ingreso_total']:,.0f}")
            col3.metric("Margen Total", f"${lote_procesado['margen_total']:,.0f}")
            col4.metric("Margen %", f"{lote_procesado['margen_porcentual']:.1f}%")

            col5, col6, col7 = st.columns(3)
            col5.metric("Animales vivos", lote_procesado["animales_vivos"])
            col6.metric("Mortalidad", f"{lote_procesado['tasa_mortalidad']:.1f}%")
            col7.metric("CA Global", lote_procesado["ca"])

            st.markdown("---")
            _render_score(score, lote_procesado["nombre"])

            st.markdown("---")
            _render_semaforos(lote_procesado)

            st.markdown("---")
            _render_punto_equilibrio(lote_procesado)

            st.markdown("---")
            _render_simulador(lote, lote_procesado)

            st.markdown("---")
            _render_detalle_fases(lote_procesado["fases"])

            if lote.get("observaciones_generales"):
                st.markdown("### 📝 Observaciones")
                st.info(lote["observaciones_generales"])

            if lote_procesado["perdida_mortalidad"] > 0:
                st.warning(
                    f"💀 Pérdida acumulada por mortalidad: "
                    f"${lote_procesado['perdida_mortalidad']:,.0f}"
                )
