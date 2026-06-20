# Demo Agente WhatsApp — Reformas Integrales

Prototipo de agente conversacional que califica leads y agenda citas,
simulado en una UI estilo WhatsApp construida con Streamlit y LangGraph.

## Requisitos

- Python 3.11+
- Una API key de OpenAI

## Instalación y arranque

```bash
# 1. Instalar dependencias
python3 -m pip install -r requirements.txt
# Si usás un virtualenv existente, actívalo primero:
# source /ruta/a/tu/venv/bin/activate && pip install -r requirements.txt

# 2. Configurar API key
export OPENAI_API_KEY=sk-...          # Linux / Mac
# o en Windows:
# set OPENAI_API_KEY=sk-...

# 3. Arrancar la app
streamlit run app.py
```

La app abre en `http://localhost:8501` por defecto.

## Estructura del proyecto

```
proyecto_albaneria/
├── app.py                  # Entry point Streamlit
├── config/
│   ├── settings.py         # Modelo, scoring, zonas de cobertura ← EDITAR AQUÍ
│   ├── faqs.json           # Preguntas frecuentes ← EDITAR AQUÍ
│   └── calendar_slots.json # Slots de citas mock ← EDITAR AQUÍ
├── agent/
│   ├── state.py            # Schema del estado (LeadData, ConversationState)
│   ├── graph.py            # Grafo LangGraph
│   ├── nodes.py            # Implementación de cada nodo
│   ├── scoring.py          # Lógica de scoring determinista
│   └── prompts.py          # Prompts para los nodos LLM
└── ui/
    ├── chat.py             # Burbujas estilo WhatsApp
    └── sidebar.py          # Panel lateral (lead state en vivo)
```

## Qué personalizar antes de la demo

| Archivo | Qué cambiar |
|---|---|
| `config/settings.py` | `COMPANY_NAME`, `MODEL`, `COVERAGE_ZONES`, umbrales de scoring |
| `config/faqs.json` | Añadir/editar preguntas frecuentes y respuestas |
| `config/calendar_slots.json` | Fechas y nombres de asesores reales |

## Flujo del grafo

```
classify_intent
  ├─ greeting        → saludo inicial
  ├─ extract_data    → extrae TODOS los campos del mensaje (LLM)
  │     ├─ complete  → score_lead → offer_appointment / handoff
  │     └─ incomplete→ collect_info (pregunta el siguiente campo)
  ├─ answer_faq      → responde FAQ, retoma calificación
  └─ out_of_scope    → mensaje de fuera de ámbito
```

## Nodos LLM vs deterministas

| Nodo | Tipo | Propósito |
|---|---|---|
| `classify_intent` | LLM (gpt-4o-mini) | Detecta intención del mensaje |
| `extract_data` | LLM (gpt-4o-mini) | Extrae campos estructurados |
| `confirm_appointment` | LLM (gpt-4o-mini) | Parsea elección de slot |
| Todo lo demás | Determinista | Scoring, preguntas, respuestas |
