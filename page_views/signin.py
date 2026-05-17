"""
page_views/signin.py

Sign-in flow:
  1. User enters email or username → clicks "Send OTP"
  2. OTP is emailed via SMTP; OTP input appears on the SAME page
  3. User enters OTP → authenticated → redirected to dashboard

No password field. No separate OTP page.
"""

import streamlit as st
from auth import (
    send_login_otp,
    verify_login_otp,
    validate_email,
)
from database import get_user_by_email, get_user_by_username, update_last_login

# ── tiny helper not in original auth.py ──────────────────────────────────────

def _resolve_user(identifier: str):
    """Return user dict whether identifier is an email or username."""
    ok, _ = validate_email(identifier)
    if ok:
        return get_user_by_email(identifier), identifier
    user = get_user_by_username(identifier)
    return user, user["email"] if user else None


# ── page ──────────────────────────────────────────────────────────────────────

def show_signin(navigate):
    # ── session keys used on this page ───────────────────────────────────────
    for k, v in {
        "signin_otp_sent":  False,
        "signin_email":     "",
        "signin_identifier": "",
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.markdown('<div class="auth-card">', unsafe_allow_html=True)

    # Brand logo
    st.markdown("""
    <div class="brand-logo">
        <h1>🔐 AuthFlow</h1>
        <p>Sign in with a one-time code — no password needed</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Step 1: identifier input ──────────────────────────────────────────────
    identifier = st.text_input(
        "Email or Username",
        value=st.session_state.signin_identifier,
        placeholder="you@example.com  or  your_username",
        key="signin_identifier_input",
    )

    if not st.session_state.signin_otp_sent:
        # ── Send OTP button ───────────────────────────────────────────────────
        if st.button("Send OTP", key="signin_send_otp"):
            identifier = identifier.strip()
            if not identifier:
                st.error("Please enter your email or username.")
            else:
                user, email = _resolve_user(identifier)
                if not user:
                    st.error("No account found. Please check your email or username.")
                else:
                    _, ok, err = send_login_otp(email)
                    if not ok:
                        st.error(f"Could not send OTP: {err}")
                    else:
                        st.session_state.signin_otp_sent    = True
                        st.session_state.signin_email       = email
                        st.session_state.signin_identifier  = identifier
                        st.rerun()
    else:
        # ── Step 2: OTP input appears on the SAME page ────────────────────────
        email = st.session_state.signin_email

        st.markdown(
            f'<div class="otp-hint">📧 A 6-digit code was sent to <strong>{email}</strong>. '
            f'Check your inbox (and spam folder).</div>',
            unsafe_allow_html=True,
        )

        otp_code = st.text_input(
            "Enter OTP",
            placeholder="• • • • • •",
            max_chars=6,
            key="signin_otp_input",
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Verify & Sign In", key="signin_verify"):
                if not otp_code.strip():
                    st.error("Please enter the OTP.")
                elif verify_login_otp(email, otp_code.strip()):
                    user, _ = _resolve_user(email)
                    if user:
                        update_last_login(user["id"])
                        st.session_state.authenticated = True
                        st.session_state.user_id       = user["id"]
                        st.session_state.username      = user["username"]
                        st.session_state.email         = user["email"]
                        st.session_state.full_name     = user["full_name"]
                        # reset signin state
                        st.session_state.signin_otp_sent    = False
                        st.session_state.signin_email       = ""
                        st.session_state.signin_identifier  = ""
                        navigate("dashboard")
                    else:
                        st.error("Account lookup failed. Please try again.")
                else:
                    st.error("Invalid or expired OTP. Please try again.")

        with col2:
            if st.button("Resend OTP", key="signin_resend"):
                _, ok, err = send_login_otp(email)
                if ok:
                    st.success("A new OTP has been sent.")
                else:
                    st.error(f"Could not resend OTP: {err}")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Use a different email / username", key="signin_back"):
            st.session_state.signin_otp_sent   = False
            st.session_state.signin_email      = ""
            st.session_state.signin_identifier = ""
            st.rerun()

    # ── Footer links ──────────────────────────────────────────────────────────
    st.markdown("<hr>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Create account", key="to_signup"):
            navigate("signup")
    with col_b:
        if st.button("Forgot password", key="to_forgot"):
            navigate("forgot_password")

    st.markdown('</div>', unsafe_allow_html=True)