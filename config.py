"""
config.py — SMTP and app-level configuration.

Set these environment variables before running:
    SMTP_EMAIL      your Gmail address  (e.g. yourname@gmail.com)
    SMTP_PASSWORD   your Gmail App Password (16-char, no spaces)

Generate an App Password at:
    https://myaccount.google.com/apppasswords
"""

import os

# ── SMTP ──────────────────────────────────────────
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT     = 587          # STARTTLS
SMTP_EMAIL    = os.environ.get("SMTP_EMAIL", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")