from typing import TypedDict, Optional, List, Annotated
import operator


class LeadData(TypedDict, total=False):
    nombre: Optional[str]
    tipo_reforma: Optional[str]   # albañilería | pintura | fontanería | integral
    ubicacion: Optional[str]
    tamanio_m2: Optional[str]
    presupuesto: Optional[str]    # <1k | 1k-5k | 5k-15k | >15k
    urgencia: Optional[str]       # urgente | medio_plazo | flexible
    cita_slot: Optional[str]


class ConversationState(TypedDict):
    # Lists use operator.add so nodes append by returning [new_item]
    messages: Annotated[List[dict], operator.add]
    log_entries: Annotated[List[dict], operator.add]

    lead_data: LeadData
    current_node: str
    last_intent: str              # routing signal set by classify_intent

    lead_score: Optional[str]     # caliente | tibio | frío
    lead_score_points: int
    lead_score_reasons: List[str]

    awaiting_appointment_selection: bool
    appointment_confirmed: bool
    available_slots: List[dict]
    turn_count: int


def get_initial_state() -> ConversationState:
    return {
        "messages": [],
        "log_entries": [],
        "lead_data": {
            "nombre": None,
            "tipo_reforma": None,
            "ubicacion": None,
            "tamanio_m2": None,
            "presupuesto": None,
            "urgencia": None,
            "cita_slot": None,
        },
        "current_node": "start",
        "last_intent": "",
        "lead_score": None,
        "lead_score_points": 0,
        "lead_score_reasons": [],
        "awaiting_appointment_selection": False,
        "appointment_confirmed": False,
        "available_slots": [],
        "turn_count": 0,
    }
