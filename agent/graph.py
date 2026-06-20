from langgraph.graph import StateGraph, END

from agent.state import ConversationState
from agent.nodes import (
    classify_intent_node,
    greeting_node,
    extract_data_node,
    answer_faq_node,
    out_of_scope_node,
    collect_info_node,
    score_lead_node,
    offer_appointment_node,
    confirm_appointment_node,
    handoff_node,
    route_from_classify,
    route_after_extract,
    route_after_score,
    route_after_confirm,
)


def build_graph():
    g = StateGraph(ConversationState)

    # ── Register nodes ────────────────────────────────────────────────────────
    g.add_node("classify_intent",      classify_intent_node)
    g.add_node("greeting",             greeting_node)
    g.add_node("extract_data",         extract_data_node)
    g.add_node("answer_faq",           answer_faq_node)
    g.add_node("out_of_scope",         out_of_scope_node)
    g.add_node("collect_info",         collect_info_node)
    g.add_node("score_lead",           score_lead_node)
    g.add_node("offer_appointment",    offer_appointment_node)
    g.add_node("confirm_appointment",  confirm_appointment_node)
    g.add_node("handoff",              handoff_node)

    # ── Entry point ───────────────────────────────────────────────────────────
    g.set_entry_point("classify_intent")

    # ── Edges from classify_intent ────────────────────────────────────────────
    g.add_conditional_edges(
        "classify_intent",
        route_from_classify,
        {
            "greeting":             "greeting",
            "answer_faq":           "answer_faq",
            "out_of_scope":         "out_of_scope",
            "confirm_appointment":  "confirm_appointment",
            "extract_data":         "extract_data",
        },
    )

    # ── Terminal nodes (end after producing a message) ────────────────────────
    g.add_edge("greeting",          END)
    g.add_edge("out_of_scope",      END)
    g.add_edge("offer_appointment", END)
    g.add_edge("handoff",           END)

    # ── FAQ → always go to collect_info to keep qualification on track ────────
    g.add_edge("answer_faq", "collect_info")
    g.add_edge("collect_info", END)

    # ── After extraction: check completeness ──────────────────────────────────
    g.add_conditional_edges(
        "extract_data",
        route_after_extract,
        {
            "collect_info": "collect_info",
            "score_lead":   "score_lead",
        },
    )

    # ── After scoring: route by score label ───────────────────────────────────
    g.add_conditional_edges(
        "score_lead",
        route_after_score,
        {
            "offer_appointment": "offer_appointment",
            "handoff":           "handoff",
        },
    )

    # ── After appointment confirmation ────────────────────────────────────────
    g.add_conditional_edges(
        "confirm_appointment",
        route_after_confirm,
        {
            "handoff":  "handoff",
            "__end__":  END,          # parse failed, wait for user to retry
        },
    )

    return g.compile()


compiled_graph = build_graph()
