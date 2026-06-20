"""
All LangGraph node functions.

LLM nodes: classify_intent, extract_data, confirm_appointment
Deterministic nodes: everything else
"""

import json
import re
from datetime import datetime

from langchain_openai import ChatOpenAI

from config.settings import MODEL, OPENAI_API_KEY, FAQS, CALENDAR_SLOTS, COMPANY_NAME
from agent.state import ConversationState
from agent.prompts import build_classify_prompt, build_extract_prompt, build_slot_parse_prompt
from agent.scoring import score_lead

# Shared LLM instance (temperature=0 for deterministic classification)
_llm = ChatOpenAI(model=MODEL, temperature=0, api_key=OPENAI_API_KEY)

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _now() -> str:
    return datetime.now().strftime("%H:%M")


def _log(node: str, llm_output: str | None, state: ConversationState) -> dict:
    return {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "node": node,
        "llm_output": llm_output,
        "lead_snapshot": {k: v for k, v in state["lead_data"].items() if v},
        "score": state.get("lead_score"),
        "points": state.get("lead_score_points", 0),
    }


def _user_last_message(state: ConversationState) -> str:
    for m in reversed(state["messages"]):
        if m["role"] == "user":
            return m["content"]
    return ""


def _agent_msg(content: str) -> dict:
    return {"role": "assistant", "content": content, "timestamp": _now()}


def _merge_lead_data(existing: dict, extracted: dict) -> dict:
    """Merge extracted fields into existing, only overwriting None values."""
    merged = dict(existing)
    for key, value in extracted.items():
        if value and not merged.get(key):
            merged[key] = value
    return merged


# ─── Collect-info helpers ─────────────────────────────────────────────────────

_FIELD_QUESTIONS = {
    "tipo_reforma": (
        "¿Qué tipo de reforma necesitas? Trabajamos en:\n"
        "• *Albañilería* (demoliciones, tabiques, suelos, azulejos)\n"
        "• *Pintura* (interior, exterior, decorativa)\n"
        "• *Fontanería* (baños, cocinas, instalaciones)\n"
        "• *Reforma integral* (todo incluido) 🏠"
    ),
    "ubicacion": "¿En qué ciudad o zona se encuentra el inmueble? 📍",
    "presupuesto": (
        "Para orientarnos, ¿cuál es tu rango de presupuesto aproximado? 💰\n"
        "• Menos de 1.000 €\n"
        "• Entre 1.000 € y 5.000 €\n"
        "• Entre 5.000 € y 15.000 €\n"
        "• Más de 15.000 €"
    ),
    "urgencia": (
        "¿Cuándo necesitarías empezar los trabajos? ⏰\n"
        "• *Urgente* — en menos de 1 mes\n"
        "• *Medio plazo* — entre 1 y 3 meses\n"
        "• *Flexible* — cuando haya disponibilidad"
    ),
    "nombre": "Por último, ¿cómo te llamas para personalizar tu presupuesto? 😊",
}

_REQUIRED_FIELDS = ["tipo_reforma", "ubicacion", "presupuesto", "urgencia"]


def _next_missing_field(lead_data: dict) -> str | None:
    """Returns the next field to ask for, or None if all required fields are filled."""
    for field in _REQUIRED_FIELDS:
        if not lead_data.get(field):
            return field
    if not lead_data.get("nombre"):
        return "nombre"
    return None


# ─── FAQ matching ─────────────────────────────────────────────────────────────

def _find_faq(message: str) -> dict | None:
    msg_lower = message.lower()
    for faq in FAQS:
        if any(kw in msg_lower for kw in faq["keywords"]):
            return faq
    return None


# ─── Node: classify_intent (LLM + deterministic shortcuts) ───────────────────

def classify_intent_node(state: ConversationState) -> dict:
    # First ever invocation (no messages at all) → trigger greeting
    if not state["messages"]:
        entry = _log("classify_intent", "greeting (first call)", state)
        return {"last_intent": "greeting", "log_entries": [entry]}

    # Waiting for user to pick a slot → skip LLM
    if state["awaiting_appointment_selection"]:
        entry = _log("classify_intent", "appointment_selection (awaiting slot)", state)
        return {"last_intent": "appointment_selection", "log_entries": [entry]}

    user_msg = _user_last_message(state)
    prompt = build_classify_prompt(user_msg)
    response = _llm.invoke(prompt)
    raw = response.content.strip().lower()

    # Normalize to known intents
    if raw not in ("data_input", "faq", "out_of_scope"):
        raw = "data_input"

    entry = _log("classify_intent", raw, state)
    print(f"[classify_intent] '{user_msg[:60]}' → {raw}")
    return {"last_intent": raw, "log_entries": [entry]}


# ─── Node: greeting (deterministic) ──────────────────────────────────────────

def greeting_node(state: ConversationState) -> dict:
    text = (
        f"¡Hola! 👋 Soy el asistente virtual de *{COMPANY_NAME}*.\n\n"
        "Estoy aquí para ayudarte a planificar tu reforma del hogar y conectarte "
        "con nuestro equipo de expertos.\n\n"
        "¿En qué puedo ayudarte hoy?"
    )
    entry = _log("greeting", None, state)
    return {
        "messages": [_agent_msg(text)],
        "current_node": "greeting",
        "log_entries": [entry],
    }


# ─── Node: extract_data (LLM) ────────────────────────────────────────────────

def extract_data_node(state: ConversationState) -> dict:
    user_msg = _user_last_message(state)
    prompt = build_extract_prompt(user_msg, state["lead_data"])
    response = _llm.invoke(prompt)

    extracted: dict = {}
    try:
        raw = response.content.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```[a-z]*\n?", "", raw).rstrip("`").strip()
        extracted = json.loads(raw)
    except Exception:
        pass  # If parsing fails, we just don't update lead_data

    new_lead = _merge_lead_data(state["lead_data"], extracted)
    entry = _log("extract_data", str(extracted), {**state, "lead_data": new_lead})
    print(f"[extract_data] extracted={extracted}")
    return {
        "lead_data": new_lead,
        "current_node": "extract_data",
        "log_entries": [entry],
    }


# ─── Node: answer_faq (deterministic keyword match) ──────────────────────────

def answer_faq_node(state: ConversationState) -> dict:
    user_msg = _user_last_message(state)
    faq = _find_faq(user_msg)

    if faq:
        text = f"*{faq['question']}*\n\n{faq['answer']}"
    else:
        text = (
            "Esa es una buena pregunta. Para darte una respuesta precisa, "
            "te recomiendo consultarla directamente con nuestro equipo. "
            "Puedo conectarte con un asesor al finalizar esta conversación."
        )

    entry = _log("answer_faq", faq["id"] if faq else "no_match", state)
    print(f"[answer_faq] matched={faq['id'] if faq else 'none'}")
    return {
        "messages": [_agent_msg(text)],
        "current_node": "answer_faq",
        "log_entries": [entry],
    }


# ─── Node: out_of_scope (deterministic) ──────────────────────────────────────

def out_of_scope_node(state: ConversationState) -> dict:
    text = (
        "Entiendo tu mensaje, pero nuestro asistente está especializado en "
        f"reformas del hogar. En *{COMPANY_NAME}* trabajamos albañilería, "
        "pintura y fontanería.\n\n"
        "Si tienes alguna consulta sobre reformas, estaré encantado de ayudarte. 😊"
    )
    entry = _log("out_of_scope", None, state)
    return {
        "messages": [_agent_msg(text)],
        "current_node": "out_of_scope",
        "log_entries": [entry],
    }


# ─── Node: collect_info (deterministic) ──────────────────────────────────────

def collect_info_node(state: ConversationState) -> dict:
    field = _next_missing_field(state["lead_data"])
    if field is None:
        # All fields collected — this shouldn't normally be reached,
        # but handle gracefully
        text = "Perfecto, ya tengo toda la información. Déjame un momento... ⏳"
    else:
        question = _FIELD_QUESTIONS[field]
        # Add context prefix when returning from a FAQ digression
        if state["current_node"] == "answer_faq":
            question = "Volviendo a tu consulta 😊\n\n" + question
        text = question

    entry = _log("collect_info", f"asking_for={field}", state)
    return {
        "messages": [_agent_msg(text)],
        "current_node": "collect_info",
        "log_entries": [entry],
    }


# ─── Node: score_lead (deterministic) ────────────────────────────────────────

def score_lead_node(state: ConversationState) -> dict:
    label, points, reasons = score_lead(state["lead_data"])
    entry = _log("score_lead", f"{label} ({points} pts)", state)
    print(f"[score_lead] {label} | {points} pts | {reasons}")
    return {
        "lead_score": label,
        "lead_score_points": points,
        "lead_score_reasons": reasons,
        "current_node": "score_lead",
        "log_entries": [entry],
    }


# ─── Node: offer_appointment (deterministic) ─────────────────────────────────

def offer_appointment_node(state: ConversationState) -> dict:
    nombre = state["lead_data"].get("nombre") or "!"
    slots = CALENDAR_SLOTS
    slots_text = "\n".join(f"*{s['id']}.* {s['display']}" for s in slots)
    nombre_part = f", {nombre}" if nombre and nombre != "!" else ""

    text = (
        f"¡Genial{nombre_part}! Tu consulta encaja perfectamente con nuestros servicios. 🌟\n\n"
        "Me gustaría agendar una visita gratuita para que nuestro asesor "
        "vea el inmueble y te prepare un presupuesto personalizado.\n\n"
        f"*Slots disponibles esta semana:*\n{slots_text}\n\n"
        "¿Cuál te viene mejor? Escribe el número o el día que prefieras."
    )
    entry = _log("offer_appointment", None, state)
    return {
        "messages": [_agent_msg(text)],
        "current_node": "offer_appointment",
        "available_slots": slots,
        "awaiting_appointment_selection": True,
        "log_entries": [entry],
    }


# ─── Node: confirm_appointment (LLM for slot parsing) ────────────────────────

def confirm_appointment_node(state: ConversationState) -> dict:
    user_msg = _user_last_message(state)
    slots = state["available_slots"] or CALENDAR_SLOTS

    prompt = build_slot_parse_prompt(user_msg, slots)
    response = _llm.invoke(prompt)

    slot_id = 0
    try:
        slot_id = int(response.content.strip())
    except ValueError:
        pass

    matched_slot = next((s for s in slots if s["id"] == slot_id), None)

    if matched_slot:
        text = (
            f"✅ ¡Perfecto! He reservado tu cita:\n\n"
            f"📅 *{matched_slot['display']}*\n"
            f"👤 Asesor: {matched_slot['asesor']}\n\n"
            "Te enviaremos un recordatorio el día anterior."
        )
        slot_display = matched_slot["display"]
    else:
        slots_text = "\n".join(f"*{s['id']}.* {s['display']}" for s in slots)
        text = (
            f"No he podido identificar tu elección 🤔\n\n"
            f"Por favor escribe el número del slot:\n{slots_text}"
        )
        entry = _log("confirm_appointment", f"parse_failed raw={response.content}", state)
        return {
            "messages": [_agent_msg(text)],
            "current_node": "confirm_appointment",
            "log_entries": [entry],
        }

    new_lead = {**state["lead_data"], "cita_slot": slot_display}
    entry = _log("confirm_appointment", f"slot_id={slot_id}", state)
    return {
        "messages": [_agent_msg(text)],
        "lead_data": new_lead,
        "current_node": "confirm_appointment",
        "awaiting_appointment_selection": False,
        "appointment_confirmed": True,
        "log_entries": [entry],
    }


# ─── Node: handoff (deterministic) ───────────────────────────────────────────

def handoff_node(state: ConversationState) -> dict:
    score = state.get("lead_score", "frío")
    nombre = state["lead_data"].get("nombre") or ""
    nombre_part = f" {nombre}" if nombre else ""

    if state.get("appointment_confirmed"):
        slot = state["lead_data"].get("cita_slot", "la fecha acordada")
        text = (
            f"¡Todo listo{nombre_part}! 🎉\n\n"
            f"Tu cita está confirmada para *{slot}*.\n\n"
            "Un asesor de nuestro equipo se pondrá en contacto contigo para "
            "confirmar los detalles. Si necesitas cambiar la cita, responde "
            "a este chat y te ayudamos enseguida.\n\n"
            f"¡Gracias por confiar en *{COMPANY_NAME}*! 🏠"
        )
    elif score == "tibio":
        text = (
            f"Gracias{nombre_part} por tu consulta. 😊\n\n"
            "Con la información que nos has dado, uno de nuestros asesores "
            "se pondrá en contacto contigo en las próximas 48 horas para "
            "explicarte opciones y preparar un presupuesto.\n\n"
            f"¡Hasta pronto! *{COMPANY_NAME}* 🏠"
        )
    else:  # frío
        text = (
            f"Gracias{nombre_part} por contactarnos. 😊\n\n"
            "Hemos registrado tu consulta. Cuando estés listo para avanzar "
            "con la reforma, estaremos encantados de ayudarte.\n\n"
            f"¡Que tengas un buen día! *{COMPANY_NAME}* 🏠"
        )

    entry = _log("handoff", score, state)
    print(f"[handoff] score={score} | nombre={nombre} | slot={state['lead_data'].get('cita_slot')}")
    return {
        "messages": [_agent_msg(text)],
        "current_node": "handoff",
        "log_entries": [entry],
    }


# ─── Routing functions (used as conditional edge targets) ─────────────────────

def route_from_classify(state: ConversationState) -> str:
    intent = state.get("last_intent", "data_input")
    routes = {
        "greeting": "greeting",
        "faq": "answer_faq",
        "out_of_scope": "out_of_scope",
        "appointment_selection": "confirm_appointment",
        "data_input": "extract_data",
    }
    return routes.get(intent, "extract_data")


def route_after_extract(state: ConversationState) -> str:
    """After extracting data: go to score if all required fields filled, else ask."""
    lead = state["lead_data"]
    required = ["tipo_reforma", "ubicacion", "presupuesto", "urgencia"]
    if all(lead.get(f) for f in required):
        return "score_lead"
    return "collect_info"


def route_after_score(state: ConversationState) -> str:
    if state.get("lead_score") == "caliente":
        return "offer_appointment"
    return "handoff"


def route_after_confirm(state: ConversationState) -> str:
    """If appointment was confirmed go to handoff, else stay (ask again)."""
    if state.get("appointment_confirmed"):
        return "handoff"
    return "__end__"
