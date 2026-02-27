"""
╔══════════════════════════════════════════════════════════════════╗
║     SISTEMA INTELIGENTE DE ENGORDE PORCINO                      ║
║     Versión 2.0 — Dashboard Profesional                         ║
║     Ejecutar: py -m streamlit run app.py                        ║
╚══════════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import pandas as pd
import os
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURACIÓN DE PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Sistema Inteligente de Engorde Porcino",
    page_icon="🐷",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
#  ESTILOS CSS — ESTÉTICA RURAL PROFESIONAL
# ─────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Source+Sans+3:wght@300;400;600;700&display=swap');

  /* ── Variables de color ── */
  :root {
    --verde-oscuro:  #1a3a2a;
    --verde-medio:   #2d6a4f;
    --verde-claro:   #52b788;
    --beige:         #f5efe6;
    --beige-oscuro:  #e8dcc8;
    --blanco:        #fafaf8;
    --marron:        #6b4226;
    --dorado:        #c9a84c;
    --rojo-alerta:   #c0392b;
    --texto-oscuro:  #1a2420;
    --texto-medio:   #3d5a4a;
  }

  /* ── Reset y base ── */
  .stApp {
    background-color: var(--beige);
    font-family: 'Source Sans 3', sans-serif;
  }

  /* Ocultar elementos de Streamlit por defecto */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 1.5rem 2.5rem 2rem; max-width: 1400px; }

  /* ── HEADER PRINCIPAL ── */
  .main-header {
    background: linear-gradient(135deg, var(--verde-oscuro) 0%, var(--verde-medio) 60%, #3a7a5a 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(26,58,42,0.35);
  }
  .main-header::before {
    content: "";
    position: absolute;
    top: -40px; right: -40px;
    width: 220px; height: 220px;
    border-radius: 50%;
    background: rgba(255,255,255,0.04);
  }
  .main-header::after {
    content: "";
    position: absolute;
    bottom: -60px; left: 30%;
    width: 300px; height: 300px;
    border-radius: 50%;
    background: rgba(255,255,255,0.03);
  }
  .main-header h1 {
    font-family: 'Playfair Display', serif;
    color: var(--blanco);
    font-size: 2.2rem;
    margin: 0 0 0.3rem 0;
    letter-spacing: -0.5px;
  }
  .main-header p {
    color: rgba(255,255,255,0.7);
    font-size: 0.95rem;
    margin: 0;
    font-weight: 300;
  }
  .header-badge {
    display: inline-block;
    background: var(--dorado);
    color: var(--verde-oscuro);
    font-weight: 700;
    font-size: 0.7rem;
    padding: 3px 10px;
    border-radius: 20px;
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-bottom: 0.7rem;
  }

  /* ── SECCIONES / CARDS ── */
  .section-card {
    background: var(--blanco);
    border-radius: 12px;
    padding: 1.6rem 1.8rem;
    margin-bottom: 1.2rem;
    border: 1px solid var(--beige-oscuro);
    box-shadow: 0 2px 12px rgba(26,58,42,0.07);
  }
  .section-title {
    font-family: 'Playfair Display', serif;
    color: var(--verde-oscuro);
    font-size: 1.15rem;
    font-weight: 700;
    margin-bottom: 1rem;
    padding-bottom: 0.6rem;
    border-bottom: 2px solid var(--beige-oscuro);
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  /* ── MÉTRICAS ── */
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 1rem;
    margin: 1rem 0;
  }
  .metric-box {
    background: linear-gradient(145deg, var(--beige) 0%, var(--blanco) 100%);
    border-radius: 10px;
    padding: 1.1rem 1rem;
    text-align: center;
    border: 1px solid var(--beige-oscuro);
    transition: transform 0.2s, box-shadow 0.2s;
  }
  .metric-box:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(26,58,42,0.1); }
  .metric-box.green { border-left: 4px solid var(--verde-claro); }
  .metric-box.red   { border-left: 4px solid var(--rojo-alerta); }
  .metric-box.gold  { border-left: 4px solid var(--dorado); }
  .metric-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: var(--texto-medio);
    margin-bottom: 0.4rem;
  }
  .metric-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.7rem;
    font-weight: 900;
    color: var(--verde-oscuro);
    line-height: 1;
  }
  .metric-sub {
    font-size: 0.75rem;
    color: #888;
    margin-top: 0.3rem;
  }

  /* ── ANÁLISIS / CONCLUSIÓN ── */
  .analysis-block {
    background: var(--verde-oscuro);
    color: var(--blanco);
    border-radius: 12px;
    padding: 1.5rem 1.8rem;
    margin: 1rem 0;
    line-height: 1.7;
  }
  .analysis-block h3 {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    margin: 0 0 0.8rem 0;
    color: var(--dorado);
  }
  .analysis-block ul {
    margin: 0.5rem 0 0 1.2rem;
    padding: 0;
  }
  .analysis-block li { margin-bottom: 0.4rem; font-size: 0.93rem; }

  /* ── ALERTA / BADGE ESTADOS ── */
  .badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
  }
  .badge-ok      { background: #d4edda; color: #1a5c2a; }
  .badge-warning { background: #fff3cd; color: #7d5a00; }
  .badge-danger  { background: #f8d7da; color: #7a1a1a; }
  .badge-best    { background: var(--dorado); color: var(--verde-oscuro); }

  /* ── SEPARADORES ── */
  .sep {
    border: none;
    border-top: 1px solid var(--beige-oscuro);
    margin: 1.2rem 0;
  }

  /* ── BOTÓN PRINCIPAL ── */
  .stButton > button {
    background: linear-gradient(135deg, var(--verde-oscuro), var(--verde-medio)) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 2rem !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.5px !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 14px rgba(26,58,42,0.25) !important;
  }
  .stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(26,58,42,0.35) !important;
  }

  /* ── INPUTS ── */
  .stTextInput > div > div > input,
  .stNumberInput > div > div > input,
  .stSelectbox > div > div {
    border-radius: 8px !important;
    border: 1px solid var(--beige-oscuro) !important;
    background: var(--blanco) !important;
    font-family: 'Source Sans 3', sans-serif !important;
  }
  .stTextInput > div > div > input:focus,
  .stNumberInput > div > div > input:focus {
    border-color: var(--verde-claro) !important;
    box-shadow: 0 0 0 3px rgba(82,183,136,0.15) !important;
  }

  /* ── TABS ── */
  .stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background: transparent;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0 !important;
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    color: var(--texto-medio) !important;
    background: var(--beige-oscuro) !important;
    border: none !important;
    padding: 0.5rem 1.2rem !important;
  }
  .stTabs [aria-selected="true"] {
    background: var(--verde-oscuro) !important;
    color: white !important;
  }

  /* ── TABLA ── */
  .dataframe { font-size: 0.85rem !important; }

  /* ── BANNER MEJOR LOTE ── */
  .best-lote-banner {
    background: linear-gradient(135deg, var(--dorado), #e8c05a);
    color: var(--verde-oscuro);
    border-radius: 10px;
    padding: 1rem 1.5rem;
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 1rem;
    font-weight: 700;
    font-size: 0.95rem;
    box-shadow: 0 4px 16px rgba(201,168,76,0.3);
  }
  .best-lote-banner .trophy { font-size: 1.8rem; }

</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  INICIALIZAR SESSION STATE
# ─────────────────────────────────────────────
if "lotes" not in st.session_state:
    if os.path.exists("lotes.csv"):
        df = pd.read_csv("lotes.csv")
        st.session_state.lotes = df.to_dict("records")
    else:
        st.session_state.lotes = []


# ─────────────────────────────────────────────
#  FUNCIONES DE CÁLCULO
# ─────────────────────────────────────────────
def calcular_lote(datos: dict) -> dict:
    """Calcula todos los indicadores productivos y económicos del lote."""
    d = datos

    # Animales vivos al final
    muertos        = round(d["cantidad"] * d["mortalidad_pct"] / 100)
    vivos          = d["cantidad"] - muertos
    mortalidad_pct = round((muertos / d["cantidad"]) * 100, 2)

    # Producción de carne
    kg_entrada     = d["cantidad"] * d["peso_entrada"]
    kg_salida      = vivos * d["peso_salida"]
    kg_ganados     = kg_salida - kg_entrada

    # Conversión alimenticia
    consumo_total  = d["cantidad"] * d["consumo_dia"] * d["dias"]
    ca             = round(consumo_total / kg_ganados, 2) if kg_ganados > 0 else 0

    # Costos
    costo_lechones  = d["cantidad"] * d["costo_lechon"]
    costo_alimento  = consumo_total * d["costo_alimento_kg"]
    costo_otros     = d["otros_costos"]
    costo_total     = round(costo_lechones + costo_alimento + costo_otros, 2)
    costo_x_kg      = round(costo_total / kg_salida, 2) if kg_salida > 0 else 0

    # Ingresos
    ingreso_total   = round(vivos * d["peso_salida"] * d["precio_venta_kg"], 2)

    # Márgenes
    margen_total    = round(ingreso_total - costo_total, 2)
    margen_x_cerdo  = round(margen_total / vivos, 2) if vivos > 0 else 0

    return {
        "muertos":        muertos,
        "vivos":          vivos,
        "mortalidad_pct": mortalidad_pct,
        "kg_entrada":     round(kg_entrada, 1),
        "kg_salida":      round(kg_salida, 1),
        "kg_ganados":     round(kg_ganados, 1),
        "consumo_total":  round(consumo_total, 1),
        "ca":             ca,
        "costo_lechones": round(costo_lechones, 2),
        "costo_alimento": round(costo_alimento, 2),
        "costo_otros":    round(costo_otros, 2),
        "costo_total":    costo_total,
        "costo_x_kg":     costo_x_kg,
        "ingreso_total":  ingreso_total,
        "margen_total":   margen_total,
        "margen_x_cerdo": margen_x_cerdo,
    }

def guardar_lote_csv(lote):
    archivo = "lotes.csv"

    df_nuevo = pd.DataFrame([lote])

    if os.path.exists(archivo):
        df_existente = pd.read_csv(archivo)
        df_total = pd.concat([df_existente, df_nuevo], ignore_index=True)
    else:
        df_total = df_nuevo

    df_total.to_csv(archivo, index=False)

def comparar_con_anterior(lotes):
    if len(lotes) < 2:
        return None

    actual = lotes[-1]
    anterior = lotes[-2]

    comparacion = {
        "dif_margen": actual["margen_total"] - anterior["margen_total"],
        "dif_ca": actual["ca"] - anterior["ca"],
        "dif_mortalidad": actual["mortalidad_pct"] - anterior["mortalidad_pct"]
    }

    return comparacion

def clasificar_ca(ca: float) -> tuple:
    """Devuelve (texto, color_badge) según la conversión alimenticia."""
    if ca <= 2.5:
        return "Excelente", "badge-ok"
    elif ca <= 2.9:
        return "Buena", "badge-ok"
    elif ca <= 3.3:
        return "Normal", "badge-warning"
    else:
        return "Deficiente ⚠️", "badge-danger"


def clasificar_mortalidad(pct: float) -> tuple:
    if pct <= 1.0:
        return "Muy baja", "badge-ok"
    elif pct <= 3.0:
        return "Aceptable", "badge-warning"
    else:
        return "Alta ⚠️", "badge-danger"


def clasificar_margen(margen_pct: float) -> tuple:
    if margen_pct >= 20:
        return "Saludable", "badge-ok"
    elif margen_pct >= 10:
        return "Ajustado", "badge-warning"
    else:
        return "Riesgo ⚠️", "badge-danger"


def generar_conclusion(d_input: dict, r: dict) -> dict:
    """Genera conclusiones automáticas detalladas."""
    margen_pct = round((r["margen_total"] / r["ingreso_total"]) * 100, 1) if r["ingreso_total"] else 0
    ca_texto, _ = clasificar_ca(r["ca"])
    mort_texto, _ = clasificar_mortalidad(r["mortalidad_pct"])

    # Punto de equilibrio (precio de venta que cubre costos)
    pe_precio = round(r["costo_total"] / r["kg_salida"], 2) if r["kg_salida"] else 0

    # Simulaciones
    costo_alim_extra = r["costo_alimento"] * 0.10
    impacto_alimento = round(r["margen_total"] - costo_alim_extra, 2)

    ingreso_reducido = round(r["ingreso_total"] * 0.95, 2)
    impacto_precio   = round(ingreso_reducido - r["costo_total"], 2)

    # Recomendación de venta
    dias_extra = 15
    kg_extra   = r["vivos"] * 0.7 * dias_extra / 30  # ~0.7kg/día estimado
    kg_nueva   = r["kg_salida"] + kg_extra
    costo_ext  = kg_extra / (d_input["consumo_dia"] / d_input["peso_entrada"]) * d_input["costo_alimento_kg"] if d_input["peso_entrada"] else 0
    ingreso_ext = kg_nueva * d_input["precio_venta_kg"]
    margen_ext  = round(ingreso_ext - r["costo_total"] - costo_ext, 2)

    conviene_esperar = margen_ext > r["margen_total"]

    # Resumen ejecutivo
    if r["margen_total"] > 0 and r["ca"] <= 2.9 and r["mortalidad_pct"] <= 2:
        estado_general = "✅ LOTE RENTABLE Y EFICIENTE"
        color_estado   = "badge-ok"
    elif r["margen_total"] > 0:
        estado_general = "⚠️ LOTE RENTABLE CON ÁREAS DE MEJORA"
        color_estado   = "badge-warning"
    else:
        estado_general = "🚨 LOTE EN PÉRDIDA — REVISAR URGENTE"
        color_estado   = "badge-danger"

    return {
        "estado_general":    estado_general,
        "color_estado":      color_estado,
        "margen_pct":        margen_pct,
        "ca_texto":          ca_texto,
        "mort_texto":        mort_texto,
        "pe_precio":         pe_precio,
        "impacto_alimento":  impacto_alimento,
        "impacto_precio":    impacto_precio,
        "conviene_esperar":  conviene_esperar,
        "margen_ext":        margen_ext,
    }


# ─────────────────────────────────────────────
#  HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
  <div class="header-badge">v2.0 Pro</div>
  <h1>🐷 Sistema Inteligente de Engorde Porcino</h1>
  <p>Análisis productivo · Control de costos · Decisión estratégica · Historial de lotes</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  TABS PRINCIPALES
# ─────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📋  Ingresar Lote", "📊  Dashboard & Comparativa", "📈  Gráficos"])


# ══════════════════════════════════════════════
#  TAB 1 — FORMULARIO DE INGRESO
# ══════════════════════════════════════════════
with tab1:

    col_form, col_info = st.columns([2, 1], gap="large")

    with col_form:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🌾 Datos del Lote</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            nombre_lote     = st.text_input("Nombre del lote", placeholder="Ej: Lote A — Marzo 2025")
            proveedor       = st.text_input("Proveedor / Origen", placeholder="Ej: Granja San Pedro")
            cantidad        = st.number_input("Cantidad de animales", min_value=1, value=100, step=1)
            peso_entrada    = st.number_input("Peso entrada promedio (kg)", min_value=1.0, value=25.0, step=0.5)
            peso_salida     = st.number_input("Peso salida promedio (kg)", min_value=1.0, value=110.0, step=0.5)
        with c2:
            dias            = st.number_input("Días en engorde", min_value=1, value=120, step=1)
            mortalidad_pct  = st.number_input("Mortalidad (%)", min_value=0.0, max_value=100.0, value=2.0, step=0.1)
            consumo_dia     = st.number_input("Consumo diario por animal (kg)", min_value=0.1, value=2.5, step=0.1)
            costo_lechon    = st.number_input("Costo por lechón / animal ($)", min_value=0.0, value=45000.0, step=100.0)
            costo_alim      = st.number_input("Costo por kg de alimento ($)", min_value=0.0, value=400.0, step=1.0)

        st.markdown('<hr class="sep">', unsafe_allow_html=True)

        c3, c4 = st.columns(2)
        with c3:
            precio_venta    = st.number_input("Precio de venta ($ por kg en pie)", min_value=0.0, value=1100.0, step=10.0)
        with c4:
            otros_costos    = st.number_input("Otros costos totales del lote ($)", min_value=0.0, value=50000.0, step=500.0)

        st.markdown('</div>', unsafe_allow_html=True)

        analizar = st.button("🔍  Analizar Lote", use_container_width=True)

    with col_info:
        st.markdown("""
        <div class="section-card" style="background: var(--verde-oscuro); color: white; height: fit-content;">
          <div class="section-title" style="color: var(--dorado); border-color: rgba(255,255,255,0.1);">
            💡 Guía de Valores
          </div>
          <p style="font-size:0.85rem; line-height:1.7; margin:0; color: rgba(255,255,255,0.85);">
            <b style="color:var(--dorado)">Conversión alimenticia:</b><br>
            🟢 &lt;2.5 → Excelente<br>
            🟡 2.5–3.0 → Normal<br>
            🔴 &gt;3.0 → Revisar<br><br>
            <b style="color:var(--dorado)">Mortalidad:</b><br>
            🟢 &lt;1% → Muy baja<br>
            🟡 1–3% → Aceptable<br>
            🔴 &gt;3% → Alta<br><br>
            <b style="color:var(--dorado)">Margen sobre ingreso:</b><br>
            🟢 &gt;20% → Saludable<br>
            🟡 10–20% → Ajustado<br>
            🔴 &lt;10% → Riesgo
          </p>
        </div>
        """, unsafe_allow_html=True)

    # ── ANÁLISIS DEL LOTE ──
    if analizar:
        if not nombre_lote.strip():
            st.error("⚠️ Por favor ingresá un nombre para el lote.")
        else:
            datos_input = {
                "nombre_lote":      nombre_lote.strip(),
                "proveedor":        proveedor.strip() or "Sin especificar",
                "cantidad":         cantidad,
                "peso_entrada":     peso_entrada,
                "peso_salida":      peso_salida,
                "dias":             dias,
                "mortalidad_pct":   mortalidad_pct,
                "consumo_dia":      consumo_dia,
                "costo_lechon":     costo_lechon,
                "costo_alimento_kg":costo_alim,
                "precio_venta_kg":  precio_venta,
                "otros_costos":     otros_costos,
                "fecha":            datetime.now().strftime("%d/%m/%Y %H:%M"),
            }

            resultados  = calcular_lote(datos_input)
            conclusion  = generar_conclusion(datos_input, resultados)
            ca_txt, ca_badge = clasificar_ca(resultados["ca"])
            mt_txt, mt_badge = clasificar_mortalidad(resultados["mortalidad_pct"])
            mg_txt, mg_badge = clasificar_margen(conclusion["margen_pct"])

            # Guardar en historial
            registro = {**datos_input, **resultados, **{"margen_pct": conclusion["margen_pct"]}}
            st.session_state.lotes.append(registro)
            guardar_lote_csv(registro)

            # ── ENCABEZADO DEL INFORME ──
            st.markdown("---")
            st.markdown(f"""
            <div style="display:flex; align-items:center; gap:1rem; margin:1rem 0;">
              <div style="font-family:'Playfair Display',serif; font-size:1.6rem; font-weight:900;
                          color:var(--verde-oscuro);">
                📋 Informe: {nombre_lote}
              </div>
              <span class="badge {conclusion['color_estado']}">{conclusion['estado_general']}</span>
            </div>
            <p style="color:var(--texto-medio); font-size:0.85rem; margin:0 0 1rem 0;">
              Proveedor: <b>{proveedor or 'Sin especificar'}</b> &nbsp;·&nbsp; Fecha: <b>{datos_input['fecha']}</b>
            </p>
            """, unsafe_allow_html=True)

            # ── MÉTRICAS CLAVE ──
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">⚖️ Indicadores Clave</div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="metric-grid">
              <div class="metric-box green">
                <div class="metric-label">Conversión Alim.</div>
                <div class="metric-value">{resultados['ca']}</div>
                <div class="metric-sub"><span class="badge {ca_badge}">{ca_txt}</span></div>
              </div>
              <div class="metric-box {'red' if resultados['margen_total'] < 0 else 'green'}">
                <div class="metric-label">Margen Total</div>
                <div class="metric-value">${resultados['margen_total']:,.0f}</div>
                <div class="metric-sub"><span class="badge {mg_badge}">{mg_txt}</span></div>
              </div>
              <div class="metric-box gold">
                <div class="metric-label">Margen por Cerdo</div>
                <div class="metric-value">${resultados['margen_x_cerdo']:,.0f}</div>
                <div class="metric-sub">{resultados['vivos']} animales vendidos</div>
              </div>
              <div class="metric-box green">
                <div class="metric-label">Costo / Kg</div>
                <div class="metric-value">${resultados['costo_x_kg']:,.0f}</div>
                <div class="metric-sub">Precio venta: ${precio_venta:,.0f}/kg</div>
              </div>
              <div class="metric-box {'red' if resultados['mortalidad_pct'] > 3 else 'green'}">
                <div class="metric-label">Mortalidad</div>
                <div class="metric-value">{resultados['mortalidad_pct']}%</div>
                <div class="metric-sub"><span class="badge {mt_badge}">{mt_txt}</span></div>
              </div>
              <div class="metric-box">
                <div class="metric-label">Costo Total Lote</div>
                <div class="metric-value">${resultados['costo_total']:,.0f}</div>
                <div class="metric-sub">Ingreso: ${resultados['ingreso_total']:,.0f}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── ANÁLISIS PRODUCTIVO ──
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🌾 Análisis Productivo</div>', unsafe_allow_html=True)

            obs_ca = ""
            if resultados["ca"] <= 2.5:
                obs_ca = f"La conversión de <b>{resultados['ca']}</b> es excelente. Estás aprovechando muy bien el alimento — esto es un diferencial competitivo claro."
            elif resultados["ca"] <= 2.9:
                obs_ca = f"La conversión de <b>{resultados['ca']}</b> es buena y está dentro del rango productivo normal para engorde intensivo."
            elif resultados["ca"] <= 3.3:
                obs_ca = f"La conversión de <b>{resultados['ca']}</b> es normal pero mejorable. Revisá sanidad, calidad de alimento y densidad de animales."
            else:
                obs_ca = f"⚠️ La conversión de <b>{resultados['ca']}</b> es deficiente. Esto está impactando fuertemente la rentabilidad. Revisá con urgencia: sanidad, formulación de ración y manejo."

            pct_alim = round((resultados["costo_alimento"] / resultados["costo_total"]) * 100, 1)
            obs_mort = f"La mortalidad del <b>{resultados['mortalidad_pct']}%</b> ({resultados['muertos']} animales perdidos) es {conclusion['mort_texto'].lower()}."

            st.markdown(f"""
            <p style="line-height:1.8; color:var(--texto-oscuro);">
              {obs_ca}<br><br>
              {obs_mort}<br><br>
              El alimento representa el <b>{pct_alim}%</b> del costo total del lote — 
              {"el principal punto a optimizar." if pct_alim > 60 else "una proporción razonable en el mix de costos."}<br><br>
              Kg totales producidos: <b>{resultados['kg_salida']:,.0f} kg</b> 
              (ganancia de <b>{resultados['kg_ganados']:,.0f} kg</b> sobre entrada). 
              Consumo total de ración: <b>{resultados['consumo_total']:,.0f} kg</b>.
            </p>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── ANÁLISIS ECONÓMICO ──
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">💰 Análisis Económico y Simulaciones</div>', unsafe_allow_html=True)

            c_eco1, c_eco2 = st.columns(2)
            with c_eco1:
                st.markdown(f"""
                <b style="color:var(--verde-oscuro)">📍 Situación actual</b><br>
                <span style="font-size:0.9rem; line-height:1.8;">
                  Margen sobre ventas: <b>{conclusion['margen_pct']}%</b><br>
                  Punto de equilibrio: <b>${conclusion['pe_precio']:,.0f}/kg</b><br>
                  Margen de seguridad sobre precio de venta: <b>${precio_venta - conclusion['pe_precio']:,.0f}/kg</b>
                </span>
                """, unsafe_allow_html=True)
            with c_eco2:
                color_sim1 = "color:#1a5c2a" if conclusion["impacto_alimento"] > 0 else "color:#c0392b"
                color_sim2 = "color:#1a5c2a" if conclusion["impacto_precio"] > 0 else "color:#c0392b"
                st.markdown(f"""
                <b style="color:var(--verde-oscuro)">🔮 Simulaciones de escenario</b><br>
                <span style="font-size:0.9rem; line-height:1.8;">
                  Si el alimento sube 10%: margen → <b style="{color_sim1}">${conclusion['impacto_alimento']:,.0f}</b><br>
                  Si el precio de venta baja 5%: margen → <b style="{color_sim2}">${conclusion['impacto_precio']:,.0f}</b>
                </span>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── DECISIÓN ESTRATÉGICA ──
            rec_venta = (
                f"Estirando 15 días más el margen proyectado sería <b>${conclusion['margen_ext']:,.0f}</b>. "
                + ("**Conviene esperar — la ganancia de peso adicional supera el costo extra.**" if conclusion["conviene_esperar"]
                   else "No conviene esperar — el costo extra no compensa la ganancia de peso. **Vendé ahora.**")
            )
            st.markdown('<div class="analysis-block">', unsafe_allow_html=True)
            st.markdown(f"""
            <h3>📈 Decisión Estratégica</h3>
            <ul>
              <li><b>¿Conviene mantener este esquema?</b> 
                {"Sí, el sistema está funcionando bien. Replicar estas condiciones." if resultados['margen_total'] > 0 and resultados['ca'] <= 2.9
                  else "Revisar puntos críticos antes de repetir el esquema: conversión, mortalidad o costos fuera de rango."}</li>
              <li><b>¿Qué ajustar?</b>
                {"Foco en reducir costo de alimento (-% compras a granel o reformulación)." if pct_alim > 65
                  else "Revisar sanidad y manejo preventivo para bajar mortalidad y mejorar conversión."
                  if resultados['mortalidad_pct'] > 2
                  else "El lote está bien equilibrado. Mantener el protocolo actual."}</li>
              <li><b>¿Vender ahora o estirar peso?</b> {rec_venta}</li>
            </ul>
            """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # ── CONCLUSIÓN DIRECTA (30 segundos) ──
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🔥 Conclusión Directa</div>', unsafe_allow_html=True)

            if resultados["margen_total"] > 0:
                concl_texto = (
                    f"Este lote cierra <b>positivo con ${resultados['margen_total']:,.0f} de ganancia</b> "
                    f"({conclusion['margen_pct']}% sobre ventas). "
                    f"La conversión es {ca_txt.lower()} ({resultados['ca']}) y la mortalidad está {conclusion['mort_texto'].lower()}. "
                    f"El costo por kilo producido es <b>${resultados['costo_x_kg']:,.0f}</b> contra un precio de venta de <b>${precio_venta:,.0f}/kg</b>. "
                    f"{'Esquema rentable — repetir y escalar.' if resultados['margen_total'] > 0 and resultados['ca'] <= 2.9 else 'Hay margen de mejora en eficiencia — ajustar para el próximo lote.'}"
                )
            else:
                concl_texto = (
                    f"⚠️ <b>Este lote cerró en pérdida: ${abs(resultados['margen_total']):,.0f} negativos.</b> "
                    f"El costo por kilo (${resultados['costo_x_kg']:,.0f}) supera el precio de venta (${precio_venta:,.0f}/kg). "
                    f"Revisión urgente de costos y esquema productivo antes del próximo lote."
                )

            st.markdown(f'<p style="font-size:1rem; line-height:1.8; color:var(--texto-oscuro);">{concl_texto}</p>',
                        unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════
#  TAB 2 — DASHBOARD & COMPARATIVA
# ══════════════════════════════════════════════
with tab2:
    if not st.session_state.lotes:
        st.markdown("""
        <div class="section-card" style="text-align:center; padding:3rem;">
          <div style="font-size:3rem;">📋</div>
          <h3 style="color:var(--verde-oscuro); font-family:'Playfair Display',serif;">Sin lotes registrados aún</h3>
          <p style="color:#888;">Ingresá y analizá tu primer lote en la pestaña anterior.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        lotes_df = pd.DataFrame(st.session_state.lotes)

        # ── BANNER MEJOR LOTE ──
        idx_mejor = lotes_df["margen_total"].idxmax()
        mejor     = lotes_df.loc[idx_mejor]
        st.markdown(f"""
        <div class="best-lote-banner">
          <span class="trophy">🏆</span>
          <div>
            <div style="font-size:0.75rem; letter-spacing:1px; text-transform:uppercase;">Mejor lote registrado</div>
            <div style="font-size:1.1rem;">{mejor['nombre_lote']}
              &nbsp;·&nbsp; Margen: ${mejor['margen_total']:,.0f}
              &nbsp;·&nbsp; CA: {mejor['ca']}
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── KPIs GLOBALES ──
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 Resumen Global</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="metric-grid">
          <div class="metric-box green">
            <div class="metric-label">Lotes Analizados</div>
            <div class="metric-value">{len(lotes_df)}</div>
          </div>
          <div class="metric-box gold">
            <div class="metric-label">Margen Total Acum.</div>
            <div class="metric-value">${lotes_df['margen_total'].sum():,.0f}</div>
          </div>
          <div class="metric-box green">
            <div class="metric-label">CA Promedio</div>
            <div class="metric-value">{lotes_df['ca'].mean():.2f}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Mortalidad Prom.</div>
            <div class="metric-value">{lotes_df['mortalidad_pct'].mean():.1f}%</div>
          </div>
          <div class="metric-box green">
            <div class="metric-label">Costo/Kg Prom.</div>
            <div class="metric-value">${lotes_df['costo_x_kg'].mean():,.0f}</div>
          </div>
          <div class="metric-box">
            <div class="metric-label">Margen/Cerdo Prom.</div>
            <div class="metric-value">${lotes_df['margen_x_cerdo'].mean():,.0f}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── TABLA COMPARATIVA ──
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📋 Tabla Comparativa de Lotes</div>', unsafe_allow_html=True)

        tabla = lotes_df[[
            "nombre_lote", "proveedor", "fecha", "cantidad", "ca",
            "mortalidad_pct", "costo_total", "ingreso_total",
            "margen_total", "margen_pct", "costo_x_kg"
        ]].copy()
        tabla.columns = [
            "Lote", "Proveedor", "Fecha", "Animales", "C.A.",
            "Mort.%", "Costo Total", "Ingreso Total",
            "Margen $", "Margen %", "Costo/Kg"
        ]

        # Formateo de columnas numéricas
        for col in ["Costo Total", "Ingreso Total", "Margen $", "Costo/Kg"]:
            tabla[col] = tabla[col].apply(lambda x: f"${x:,.0f}")
        for col in ["Mort.%", "Margen %"]:
            tabla[col] = tabla[col].apply(lambda x: f"{x:.1f}%")

        st.dataframe(tabla, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── BOTÓN LIMPIAR HISTORIAL ──
        if st.button("🗑️  Limpiar historial"):
            st.session_state.lotes = []
            st.rerun()


# ══════════════════════════════════════════════
#  TAB 3 — GRÁFICOS
# ══════════════════════════════════════════════
with tab3:
    if not st.session_state.lotes:
        st.markdown("""
        <div class="section-card" style="text-align:center; padding:3rem;">
          <div style="font-size:3rem;">📈</div>
          <h3 style="color:var(--verde-oscuro); font-family:'Playfair Display',serif;">Sin datos para graficar</h3>
          <p style="color:#888;">Analizá al menos un lote para ver los gráficos.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        lotes_df = pd.DataFrame(st.session_state.lotes)
        nombres  = lotes_df["nombre_lote"].tolist()

        VERDE   = "#2d6a4f"
        VERDE2  = "#52b788"
        BEIGE   = "#f5efe6"
        DORADO  = "#c9a84c"
        ROJO    = "#c0392b"
        BG      = "#fafaf8"

        layout_base = dict(
            plot_bgcolor=BG,
            paper_bgcolor=BG,
            font=dict(family="Source Sans 3, sans-serif", color="#1a2420"),
            margin=dict(t=50, b=40, l=10, r=10),
            legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)"),
        )

        col_g1, col_g2 = st.columns(2, gap="large")

        # ── GRÁFICO 1: Ingresos vs Costos ──
        with col_g1:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">💰 Ingresos vs Costos por Lote</div>', unsafe_allow_html=True)
            fig1 = go.Figure()
            fig1.add_trace(go.Bar(
                name="Ingreso",
                x=nombres,
                y=lotes_df["ingreso_total"],
                marker_color=VERDE2,
                text=[f"${v:,.0f}" for v in lotes_df["ingreso_total"]],
                textposition="outside",
                textfont=dict(size=11),
            ))
            fig1.add_trace(go.Bar(
                name="Costo",
                x=nombres,
                y=lotes_df["costo_total"],
                marker_color=ROJO,
                text=[f"${v:,.0f}" for v in lotes_df["costo_total"]],
                textposition="outside",
                textfont=dict(size=11),
            ))
            fig1.update_layout(
                **layout_base,
                barmode="group",
                xaxis=dict(gridcolor="#e8dcc8"),
                yaxis=dict(gridcolor="#e8dcc8", tickprefix="$"),
                height=360,
            )
            st.plotly_chart(fig1, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── GRÁFICO 2: Margen por Lote ──
        with col_g2:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">📊 Margen Total por Lote</div>', unsafe_allow_html=True)
            colores_barras = [VERDE if v >= 0 else ROJO for v in lotes_df["margen_total"]]
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=nombres,
                y=lotes_df["margen_total"],
                marker_color=colores_barras,
                text=[f"${v:,.0f}" for v in lotes_df["margen_total"]],
                textposition="outside",
                textfont=dict(size=11),
            ))
            fig2.add_hline(y=0, line_dash="dash", line_color=ROJO, line_width=1.5)
            fig2.update_layout(
                **layout_base,
                xaxis=dict(gridcolor="#e8dcc8"),
                yaxis=dict(gridcolor="#e8dcc8", tickprefix="$"),
                height=360,
                showlegend=False,
            )
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        col_g3, col_g4 = st.columns(2, gap="large")

        # ── GRÁFICO 3: Conversión Alimenticia ──
        with col_g3:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">⚖️ Conversión Alimenticia por Lote</div>', unsafe_allow_html=True)
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(
                x=nombres,
                y=lotes_df["ca"],
                mode="lines+markers+text",
                text=[str(v) for v in lotes_df["ca"]],
                textposition="top center",
                line=dict(color=VERDE, width=3),
                marker=dict(size=10, color=DORADO, line=dict(color=VERDE, width=2)),
                fill="tozeroy",
                fillcolor="rgba(45,106,79,0.08)",
            ))
            fig3.add_hline(y=2.9, line_dash="dot", line_color=DORADO, annotation_text="Límite óptimo (2.9)")
            fig3.update_layout(
                **layout_base,
                xaxis=dict(gridcolor="#e8dcc8"),
                yaxis=dict(gridcolor="#e8dcc8", range=[0, max(lotes_df["ca"].max() + 0.5, 4)]),
                height=320,
                showlegend=False,
            )
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # ── GRÁFICO 4: Costo por Kg ──
        with col_g4:
            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">🌾 Costo por Kg Producido</div>', unsafe_allow_html=True)
            fig4 = go.Figure()
            fig4.add_trace(go.Bar(
                x=nombres,
                y=lotes_df["costo_x_kg"],
                marker=dict(
                    color=lotes_df["costo_x_kg"],
                    colorscale=[[0, VERDE2], [0.5, DORADO], [1, ROJO]],
                    showscale=False,
                ),
                text=[f"${v:,.0f}" for v in lotes_df["costo_x_kg"]],
                textposition="outside",
                textfont=dict(size=11),
            ))
            fig4.update_layout(
                **layout_base,
                xaxis=dict(gridcolor="#e8dcc8"),
                yaxis=dict(gridcolor="#e8dcc8", tickprefix="$"),
                height=320,
                showlegend=False,
            )
            st.plotly_chart(fig4, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:2rem; padding:1rem;
            color:#aaa; font-size:0.78rem; border-top:1px solid var(--beige-oscuro);">
  🐷 Sistema Inteligente de Engorde Porcino v2.0 &nbsp;·&nbsp; Consultoría Porcina Profesional
</div>
""", unsafe_allow_html=True)
