"""
=====================================================
  Streamlit Authentication System - app.py
=====================================================
"""

import streamlit as st

# ── Page config (must be first Streamlit call) ──
st.set_page_config(
    page_title="AuthFlow",
    page_icon="🔐",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Internal imports ─────────────────────────────
from database import init_db
from styles import inject_css
from page_views.signin import show_signin
from page_views.signup import show_signup
from page_views.dashboard import show_dashboard
from page_views.forgot_password import show_forgot_password

# ── Bootstrap DB ──────────────────────────────────
init_db()

# ── Session-state defaults ────────────────────────
for key, default in {
    "page":           "signin",
    "authenticated":  False,
    "user_id":        None,
    "username":       None,
    "email":          None,
    "full_name":      None,
    "remember_me":    False,
    "dark_mode":      True,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Theme toggle (top-right corner) ──────────────
col_spacer, col_toggle = st.columns([6, 1])
with col_toggle:
    icon = "☀️" if st.session_state.dark_mode else "🌙"
    if st.button(icon, key="theme_toggle", help="Toggle light/dark mode"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# ── Inject CSS with current theme ─────────────────
inject_css(dark_mode=st.session_state.dark_mode)


# ── Router ────────────────────────────────────────
def navigate(page: str):
    st.session_state.page = page
    st.rerun()


page = st.session_state.page

if page == "signin":
    show_signin(navigate)
elif page == "signup":
    show_signup(navigate)
elif page == "dashboard":
    if not st.session_state.authenticated:
        st.warning("⚠️  Please sign in to access the dashboard.")
        navigate("signin")
    else:
        show_dashboard(navigate)
elif page == "forgot_password":
    show_forgot_password(navigate)
else:
    navigate("signin")