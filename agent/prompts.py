from config.settings import BUDGET_RANGES, COMPANY_NAME

# ─── Clasificación de intención ───────────────────────────────────────────────
CLASSIFY_PROMPT = """\
Eres el clasificador de intención de {company}, empresa de reformas del hogar.

Clasifica el mensaje del usuario en UNA de estas tres categorías:
- "data_input"   → el usuario proporciona datos sobre su reforma (tipo, lugar, \
presupuesto, urgencia, nombre, tamaño, cualquier información relevante)
- "faq"          → el usuario hace una pregunta sobre los servicios (precios, \
garantías, zonas, pagos, materiales, licencias, referencias, etc.)
- "out_of_scope" → el mensaje no tiene ninguna relación con reformas del hogar

Responde EXCLUSIVAMENTE con una de estas tres palabras, sin explicación adicional.

Mensaje del usuario: {message}
"""

# ─── Extracción de datos del lead ─────────────────────────────────────────────
EXTRACT_PROMPT = """\
Eres el extractor de datos de {company}, empresa de reformas del hogar.

Extrae TODOS los campos que el usuario mencione en su mensaje. Devuelve un objeto \
JSON con solo los campos encontrados. Si un campo no se menciona, no lo incluyas.

Campos a extraer:
- "nombre": nombre o apodo del usuario
- "tipo_reforma": tipo de trabajo → uno de: albañilería, pintura, fontanería, integral
- "ubicacion": ciudad, barrio o zona donde se hará la reforma
- "tamanio_m2": tamaño aproximado en m² (solo el número o descripción)
- "presupuesto": rango de presupuesto → mapea a uno de: {budget_keys}
  ({budget_display})
- "urgencia": plazo → mapea a uno de: urgente (< 1 mes), medio_plazo (1-3 meses), \
flexible (> 3 meses)

Responde SOLO con JSON válido, sin texto adicional. Ejemplo:
{{"tipo_reforma": "fontanería", "ubicacion": "Madrid", "presupuesto": "5k-15k"}}

Datos ya capturados (no hace falta extraerlos de nuevo si ya están):
{existing_data}

Mensaje del usuario: {message}
"""

# ─── Parseo de slot de cita ───────────────────────────────────────────────────
SLOT_PARSE_PROMPT = """\
El usuario está eligiendo una cita de entre las siguientes opciones disponibles:
{slots_text}

Identifica cuál eligió basándote en su mensaje y devuelve SOLO el número ID del slot \
(un entero). Si no puedes determinarlo con certeza, devuelve 0.

Mensaje del usuario: {message}
"""


def build_classify_prompt(message: str) -> str:
    return CLASSIFY_PROMPT.format(company=COMPANY_NAME, message=message)


def build_extract_prompt(message: str, existing_data: dict) -> str:
    budget_keys = ", ".join(f'"{k}"' for k in BUDGET_RANGES)
    budget_display = "; ".join(f"{k} = {v}" for k, v in BUDGET_RANGES.items())
    filled = {k: v for k, v in existing_data.items() if v}
    return EXTRACT_PROMPT.format(
        company=COMPANY_NAME,
        budget_keys=budget_keys,
        budget_display=budget_display,
        existing_data=filled if filled else "ninguno todavía",
        message=message,
    )


def build_slot_parse_prompt(message: str, slots: list) -> str:
    slots_text = "\n".join(f"{s['id']}. {s['display']}" for s in slots)
    return SLOT_PARSE_PROMPT.format(slots_text=slots_text, message=message)
