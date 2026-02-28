# config.py
# Constantes configurables del sistema.
# Todos los parámetros de negocio viven acá.
# TODO: migrar a Settings con carga desde .env cuando el sistema escale.

# ------------------------------------------------------------------
# SCORE — PONDERACIÓN
# ------------------------------------------------------------------

SCORE_MARGEN_PESO = 40
SCORE_MARGEN_OPTIMO = 25.0      # % donde el score de margen se satura

SCORE_CA_PESO = 30
SCORE_CA_OPTIMO = 2.2           # CA ideal: score máximo
SCORE_CA_LIMITE = 3.4           # CA límite: score = 0

SCORE_MORT_PESO = 20
SCORE_MORT_UMBRAL_IDEAL = 3.0   # % mortalidad sin penalización
SCORE_MORT_UMBRAL_CRITICO = 5.0 # % mortalidad con caída agresiva

SCORE_DIAS_PESO = 10
SCORE_DIAS_MINIMO = 90          # ciclo mínimo técnico (score máximo)
SCORE_DIAS_MAXIMO = 210         # ciclo máximo (score = 0)

# ------------------------------------------------------------------
# SCORE — CATEGORÍAS
# ------------------------------------------------------------------

SCORE_ELITE = 80
SCORE_BUENO = 60
SCORE_ACEPTABLE = 40
SCORE_DEFICIENTE = 20

# ------------------------------------------------------------------
# SIMULADOR — RANGOS DE SLIDERS
# ------------------------------------------------------------------

SIM_PRECIO_MIN = 500
SIM_PRECIO_MAX = 3000
SIM_PRECIO_STEP = 50

SIM_MORT_ADICIONAL_MIN = 0.0    # % adicional sobre tasa real
SIM_MORT_ADICIONAL_MAX = 15.0
SIM_MORT_ADICIONAL_STEP = 0.5

SIM_COSTO_ALIM_MIN = -30.0      # % variación sobre costo real
SIM_COSTO_ALIM_MAX = 50.0
SIM_COSTO_ALIM_STEP = 5.0

# ------------------------------------------------------------------
# SEMÁFOROS — UMBRALES
# ------------------------------------------------------------------

SEMAFORO_MARGEN_VERDE = 20.0
SEMAFORO_MARGEN_AMARILLO = 10.0

SEMAFORO_CA_VERDE = 2.4
SEMAFORO_CA_AMARILLO = 2.8

SEMAFORO_RIESGO_VERDE = 1.20    # precio actual >= 120% del precio equilibrio
SEMAFORO_RIESGO_AMARILLO = 1.05 # precio actual >= 105% del precio equilibrio

# ------------------------------------------------------------------
# PUNTO DE EQUILIBRIO
# ------------------------------------------------------------------

EQUILIBRIO_PRECIO_MIN = 100.0
EQUILIBRIO_PRECIO_MAX = 5000.0
