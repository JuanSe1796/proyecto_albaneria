import json
import os
from dotenv import load_dotenv

load_dotenv()

# ─── LLM ─────────────────────────────────────────────────────────────────────
# Cambiar aquí para usar otro modelo en toda la app
MODEL = "gpt-4o-mini"

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# ─── Nombre de la empresa (aparece en mensajes y UI) ─────────────────────────
COMPANY_NAME = "Reformas García"

# ─── Rangos de presupuesto ────────────────────────────────────────────────────
# Estos valores se usan en el prompt de extracción Y en el scoring.
# Si cambias las claves aquí, actualiza también SCORING_RULES["presupuesto"].
BUDGET_RANGES = {
    "<1k":   "Menos de 1.000 €",
    "1k-5k": "Entre 1.000 € y 5.000 €",
    "5k-15k":"Entre 5.000 € y 15.000 €",
    ">15k":  "Más de 15.000 €",
}

# ─── Zonas de cobertura ───────────────────────────────────────────────────────
# Añade o quita ciudades/barrios. La comparación es case-insensitive y
# busca si alguna de estas cadenas está contenida en la ubicación del lead.
COVERAGE_ZONES = [
    "madrid",
    "barcelona",
    "valencia",
    # "sevilla",
    # "getafe",
    # "alcorcón",
]

# ─── Reglas de scoring (puntos por criterio) ──────────────────────────────────
# Ajusta los puntos y los umbrales para calibrar qué es caliente/tibio/frío.
SCORING_RULES = {
    # Puntos según el rango de presupuesto declarado
    "presupuesto": {
        "<1k":   0,
        "1k-5k": 1,
        "5k-15k":3,
        ">15k":  4,
    },
    # Puntos según la urgencia declarada
    "urgencia": {
        "urgente":    2,   # < 1 mes
        "medio_plazo":1,   # 1-3 meses
        "flexible":   0,   # > 3 meses
    },
    # Bono por tener tipo de reforma definido
    "tipo_reforma_definido": 1,
    # Bono por estar en zona de cobertura
    "zona_cobertura": 1,
    # Umbrales de clasificación
    "thresholds": {
        "caliente": 5,  # >= 5 puntos → lead caliente (ofrecer cita)
        "tibio":    3,  # >= 3 puntos → lead tibio (handoff suave)
        # < 3 puntos → frío
    },
}

# ─── Carga de JSON de configuración ──────────────────────────────────────────
_dir = os.path.dirname(__file__)

with open(os.path.join(_dir, "faqs.json"), encoding="utf-8") as _f:
    FAQS = json.load(_f)

with open(os.path.join(_dir, "calendar_slots.json"), encoding="utf-8") as _f:
    CALENDAR_SLOTS = json.load(_f)["available_slots"]
