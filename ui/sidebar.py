import streamlit as st
from config.settings import BUDGET_RANGES

_SCORE_COLORS = {
    "caliente": ("#27AE60", "🔥", "CALIENTE"),
    "tibio":    ("#F39C12", "🌡️", "TIBIO"),
    "frío":     ("#2980B9", "❄️", "FRÍO"),
}

_FIELD_LABELS = {
    "nombre":       "Nombre",
    "tipo_reforma": "Tipo de reforma",
    "ubicacion":    "Ubicación",
    "tamanio_m2":   "Tamaño (m²)",
    "presupuesto":  "Presupuesto",
    "urgencia":     "Urgencia",
    "cita_slot":    "Cita agendada",
}

_NODE_ORDER = [
    "start", "greeting", "classify_intent", "extract_data",
    "answer_faq", "out_of_scope", "collect_info",
    "score_lead", "offer_appointment", "confirm_appointment", "handoff",
]


def render_sidebar(state: dict):
    st.sidebar.markdown("## 🧠 Panel de Control")

    # ── Lead score ────────────────────────────────────────────────────────────
    score = state.get("lead_score")
    st.sidebar.markdown("### Score del Lead")
    if score:
        color, icon, label = _SCORE_COLORS.get(score, ("#999", "❓", score.upper()))
        pts = state.get("lead_score_points", 0)
        st.sidebar.markdown(
            f'<div style="background:{color};color:white;padding:10px 14px;'
            f'border-radius:8px;font-size:20px;font-weight:700;text-align:center;">'
            f'{icon} {label} &nbsp;·&nbsp; {pts} pts</div>',
            unsafe_allow_html=True,
        )
        reasons = state.get("lead_score_reasons", [])
        if reasons:
            with st.sidebar.expander("Ver desglose", expanded=False):
                for r in reasons:
                    st.markdown(f"• {r}")
    else:
        st.sidebar.markdown(
            '<div style="background:#eee;color:#888;padding:10px 14px;'
            'border-radius:8px;text-align:center;">Sin evaluar aún</div>',
            unsafe_allow_html=True,
        )

    # ── Lead data ─────────────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📋 Datos del Lead")
    lead = state.get("lead_data", {})
    rows = []
    for field, label in _FIELD_LABELS.items():
        val = lead.get(field)
        if field == "presupuesto" and val and val in BUDGET_RANGES:
            val = BUDGET_RANGES[val]
        display = val if val else "—"
        icon = "✅" if val else "⬜"
        rows.append(f"| {icon} | **{label}** | {display} |")

    table = "| | Campo | Valor |\n|---|---|---|\n" + "\n".join(rows)
    st.sidebar.markdown(table)

    # ── Current node ──────────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🗺️ Nodo actual del grafo")
    current = state.get("current_node", "start")
    for node in _NODE_ORDER:
        if node == current:
            st.sidebar.markdown(
                f'<div style="background:#075E54;color:white;padding:4px 10px;'
                f'border-radius:5px;margin:2px 0;font-weight:600;">▶ {node}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.sidebar.markdown(
                f'<div style="color:#888;padding:4px 10px;margin:2px 0;">◦ {node}</div>',
                unsafe_allow_html=True,
            )

    # ── Log entries ───────────────────────────────────────────────────────────
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📜 Log de turnos")
    log_entries = state.get("log_entries", [])
    if log_entries:
        with st.sidebar.expander(f"Ver {len(log_entries)} entradas", expanded=False):
            for entry in reversed(log_entries[-15:]):  # last 15, newest first
                ts = entry.get("timestamp", "")
                node = entry.get("node", "")
                llm = entry.get("llm_output", "")
                llm_text = f" → `{llm}`" if llm else ""
                st.markdown(f"**{ts}** `{node}`{llm_text}")
                captured = entry.get("lead_snapshot", {})
                if captured:
                    st.caption(f"Lead: {captured}")
                st.divider()
    else:
        st.sidebar.caption("Sin entradas aún")
