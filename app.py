"""
Punto de entrada: streamlit run app.py
"""

import streamlit as st
from datetime import datetime

# Must be first Streamlit call
st.set_page_config(
    page_title="Demo Agente WhatsApp — Reformas",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

from agent.graph import compiled_graph
from agent.state import get_initial_state
from ui.chat import render_header, render_messages
from ui.sidebar import render_sidebar


# ─── Graph is compiled once and cached ───────────────────────────────────────

@st.cache_resource
def get_graph():
    return compiled_graph


# ─── Session state bootstrap ──────────────────────────────────────────────────

def init_session():
    """Initialize conversation state and produce the greeting on first load."""
    graph = get_graph()
    initial = get_initial_state()
    state = graph.invoke(initial)
    st.session_state.conv_state = state
    st.session_state.initialized = True


if not st.session_state.get("initialized"):
    init_session()


# ─── Layout: two columns (chat | sidebar is handled by st.sidebar) ────────────

col_chat, col_spacer = st.columns([2, 1])

with col_chat:
    render_header()

    state: dict = st.session_state.conv_state
    render_messages(state.get("messages", []))

    # ── Input bar ────────────────────────────────────────────────────────────
    st.markdown('<div class="wa-input-area">', unsafe_allow_html=True)
    user_input = st.chat_input("Escribe un mensaje…", key="chat_input")
    st.markdown("</div>", unsafe_allow_html=True)

    if user_input and user_input.strip():
        current_state = st.session_state.conv_state

        # Append user message to state before invoking graph
        user_msg = {
            "role": "user",
            "content": user_input.strip(),
            "timestamp": datetime.now().strftime("%H:%M"),
        }
        updated_state = {
            **current_state,
            "messages": current_state["messages"] + [user_msg],
        }

        with st.spinner(""):
            graph = get_graph()
            new_state = graph.invoke(updated_state)

        st.session_state.conv_state = new_state
        st.rerun()

    # ── Reset button ──────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Reiniciar conversación", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

    # ── Demo hint ─────────────────────────────────────────────────────────────
    with st.expander("💡 Mensajes de prueba para la demo", expanded=False):
        st.markdown("""
**Flujo calificación rápida** (pegar en el chat uno a uno):
1. `Hola, quiero reformar mi baño en Madrid`
2. `El presupuesto es de unos 8.000€ más o menos`
3. `Lo necesito para antes de septiembre`
4. `Me llamo Juan`

**FAQ a mitad de conversación:**
1. `Quiero hacer una reforma integral en Barcelona`
2. `¿Ofrecéis garantía en los trabajos?`  ← FAQ mid-flow
3. *(el bot responde y retoma la calificación)*

**Fuera de scope:**
- `¿Cuál es la capital de Francia?`
        """)


# ─── Sidebar ──────────────────────────────────────────────────────────────────

render_sidebar(st.session_state.conv_state)
