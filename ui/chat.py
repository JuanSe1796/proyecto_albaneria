import streamlit as st
from config.settings import COMPANY_NAME

_WHATSAPP_CSS = """
<style>
/* ── Chat container ── */
.wa-container {
    background: #ECE5DD url("data:image/svg+xml,%3Csvg width='40' height='40' viewBox='0 0 40 40' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='%23d4cfc8' fill-opacity='0.4'%3E%3Ccircle cx='20' cy='20' r='1'/%3E%3C/g%3E%3C/svg%3E");
    padding: 16px;
    border-radius: 0 0 10px 10px;
    min-height: 420px;
    max-height: 520px;
    overflow-y: auto;
}

/* ── Header bar ── */
.wa-header {
    background: linear-gradient(135deg, #075E54 0%, #128C7E 100%);
    padding: 12px 18px;
    border-radius: 10px 10px 0 0;
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 0;
}
.wa-header-avatar {
    width: 42px; height: 42px;
    background: #25D366;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
}
.wa-header-name { color: white; font-weight: 700; font-size: 16px; margin: 0; }
.wa-header-status { color: #b2dfdb; font-size: 12px; margin: 0; }

/* ── Bubbles ── */
.wa-msg { display: flex; margin: 6px 0; }
.wa-msg-right { justify-content: flex-end; }
.wa-msg-left  { justify-content: flex-start; }

.wa-bubble {
    max-width: 72%;
    padding: 8px 12px 6px 12px;
    border-radius: 8px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.13);
    position: relative;
    word-break: break-word;
    line-height: 1.45;
}
.wa-bubble-user {
    background: #DCF8C6;
    border-radius: 8px 0px 8px 8px;
    color: #111;
}
.wa-bubble-agent {
    background: #FFFFFF;
    border-radius: 0px 8px 8px 8px;
    color: #111;
}
.wa-bubble-sender {
    font-size: 12px;
    font-weight: 700;
    color: #075E54;
    margin-bottom: 2px;
}
.wa-bubble-text { font-size: 14px; white-space: pre-wrap; }
.wa-bubble-time {
    font-size: 11px;
    color: #999;
    text-align: right;
    margin-top: 3px;
}

/* ── Input bar ── */
.wa-input-area {
    background: #F0F0F0;
    padding: 8px 12px;
    border-radius: 0 0 10px 10px;
    border-top: 1px solid #ddd;
}
</style>
"""


def _escape(text: str) -> str:
    """Minimal HTML escape while preserving WhatsApp *bold* as <strong>."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    # Convert *text* to bold
    import re
    text = re.sub(r"\*(.+?)\*", r"<strong>\1</strong>", text)
    return text


def render_header():
    st.markdown(_WHATSAPP_CSS, unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="wa-header">
            <div class="wa-header-avatar">🏠</div>
            <div>
                <p class="wa-header-name">{COMPANY_NAME}</p>
                <p class="wa-header-status">● En línea</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_messages(messages: list[dict]):
    bubbles_html = ""
    for msg in messages:
        role = msg.get("role", "assistant")
        content = _escape(msg.get("content", ""))
        ts = msg.get("timestamp", "")

        if role == "user":
            bubbles_html += f"""
            <div class="wa-msg wa-msg-right">
                <div class="wa-bubble wa-bubble-user">
                    <div class="wa-bubble-text">{content}</div>
                    <div class="wa-bubble-time">{ts} ✓✓</div>
                </div>
            </div>"""
        else:
            bubbles_html += f"""
            <div class="wa-msg wa-msg-left">
                <div class="wa-bubble wa-bubble-agent">
                    <div class="wa-bubble-sender">{COMPANY_NAME}</div>
                    <div class="wa-bubble-text">{content}</div>
                    <div class="wa-bubble-time">{ts}</div>
                </div>
            </div>"""

    st.markdown(
        f'<div class="wa-container">{bubbles_html}</div>',
        unsafe_allow_html=True,
    )
