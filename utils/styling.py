"""
utils/styling.py
All CSS for the app lives here, organized into clearly labeled sections.
Each function returns a <style> block that app.py injects with st.markdown.
"""

import streamlit as st


def _inject(css: str) -> None:
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def load_global_css() -> None:
    """GLOBAL: fonts, base resets, scrollbar, buttons, cards, forms — used everywhere."""
    _inject(
        """
        /* ===== GLOBAL ===== */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] { background: transparent; }

        ::-webkit-scrollbar { width: 8px; height: 8px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(180deg, #7c3aed, #6366f1);
            border-radius: 10px;
        }

        /* ===== BUTTONS ===== */
        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid rgba(124, 58, 237, 0.35);
            background: linear-gradient(135deg, #7c3aed 0%, #6366f1 60%, #06b6d4 100%);
            color: white;
            padding: 0.55rem 1.2rem;
            transition: transform 0.15s ease, box-shadow 0.25s ease, filter 0.2s ease;
            box-shadow: 0 4px 14px rgba(99, 102, 241, 0.25);
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            filter: brightness(1.08);
            box-shadow: 0 8px 22px rgba(124, 58, 237, 0.4);
        }
        .stButton > button:active { transform: translateY(0px) scale(0.98); }

        /* ===== FORMS / INPUTS ===== */
        .stTextInput > div > div > input,
        .stTextArea textarea,
        .stSelectbox > div > div {
            border-radius: 10px !important;
            border: 1px solid rgba(148, 163, 184, 0.35) !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .stTextInput > div > div > input:focus,
        .stTextArea textarea:focus {
            border-color: #7c3aed !important;
            box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.15) !important;
        }

        /* ===== CARDS ===== */
        .pd-card {
            background: rgba(255, 255, 255, 0.65);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 18px;
            padding: 1.4rem 1.6rem;
            box-shadow: 0 8px 30px rgba(15, 23, 42, 0.06);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .pd-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 14px 40px rgba(15, 23, 42, 0.1);
        }
        .pd-card h3, .pd-card h4 { margin-top: 0; }

        .pd-badge {
            display: inline-block;
            padding: 0.2rem 0.7rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            background: linear-gradient(135deg, #7c3aed, #06b6d4);
            color: white;
        }
        """
    )


def load_login_css() -> None:
    """LOGIN: futuristic glassmorphism theme, gradients, floating particles, animated card."""
    _inject(
        """
        /* ===== LOGIN ===== */
        [data-testid="stAppViewContainer"] .pd-login-bg {
            position: fixed;
            inset: 0;
            z-index: -2;
            background: linear-gradient(-45deg, #0f0c29, #302b63, #24243e, #1e1b4b, #4c1d95);
            background-size: 400% 400%;
            animation: pd-gradient-move 18s ease infinite;
        }
        @keyframes pd-gradient-move {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }

        .pd-particle {
            position: fixed;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(168,139,250,0.55), rgba(168,139,250,0));
            filter: blur(1px);
            z-index: -1;
            animation: pd-float 12s ease-in-out infinite;
        }
        @keyframes pd-float {
            0%, 100% { transform: translateY(0px) translateX(0px); }
            50% { transform: translateY(-40px) translateX(20px); }
        }

        .pd-login-wrapper { animation: pd-fade-in-up 0.7s ease; }
        @keyframes pd-fade-in-up {
            from { opacity: 0; transform: translateY(24px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .pd-hero {
            color: #f1f5f9;
            padding: 2rem 1rem;
        }
        .pd-hero h1 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.6rem;
            font-weight: 700;
            background: linear-gradient(90deg, #a78bfa, #67e8f9, #f472b6);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            line-height: 1.2;
            margin-bottom: 0.6rem;
        }
        .pd-hero p { color: #cbd5e1; font-size: 1.05rem; max-width: 420px; }
        .pd-hero .pd-glow-icon {
            font-size: 3rem;
            filter: drop-shadow(0 0 18px rgba(167, 139, 250, 0.7));
            animation: pd-pulse 3s ease-in-out infinite;
        }
        @keyframes pd-pulse {
            0%, 100% { filter: drop-shadow(0 0 12px rgba(167,139,250,0.5)); transform: scale(1); }
            50% { filter: drop-shadow(0 0 26px rgba(103,232,249,0.75)); transform: scale(1.05); }
        }

        .pd-auth-card {
            background: rgba(15, 15, 35, 0.55);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(167, 139, 250, 0.35);
            border-radius: 22px;
            padding: 2.2rem 2rem;
            box-shadow: 0 0 0 1px rgba(255,255,255,0.03), 0 20px 60px rgba(76, 29, 149, 0.35);
            animation: pd-card-glow 5s ease-in-out infinite;
        }
        @keyframes pd-card-glow {
            0%, 100% { box-shadow: 0 0 0 1px rgba(255,255,255,0.03), 0 20px 60px rgba(76, 29, 149, 0.3); }
            50% { box-shadow: 0 0 0 1px rgba(255,255,255,0.05), 0 20px 70px rgba(6, 182, 212, 0.25); }
        }
        .pd-auth-card h2 {
            font-family: 'Space Grotesk', sans-serif;
            color: #f8fafc;
            margin-bottom: 0.2rem;
        }
        .pd-auth-card .pd-subtitle { color: #94a3b8; margin-bottom: 1.4rem; font-size: 0.92rem; }

        .pd-auth-card .stTextInput > div > div > input {
            background: rgba(255,255,255,0.06) !important;
            color: #f1f5f9 !important;
            border: 1px solid rgba(167, 139, 250, 0.25) !important;
        }
        .pd-auth-card .stTextInput label { color: #cbd5e1 !important; }
        .pd-auth-card .stCheckbox label { color: #cbd5e1 !important; }

        .pd-auth-toggle-row { text-align: center; margin-top: 1rem; color: #94a3b8; font-size: 0.9rem; }

        @media (max-width: 768px) {
            .pd-hero { text-align: center; padding: 1rem 0.5rem; }
            .pd-hero h1 { font-size: 2rem; }
            .pd-auth-card { padding: 1.6rem 1.3rem; }
        }
        """
    )


def load_sidebar_css() -> None:
    """SIDEBAR: dark AI theme, glowing selected item, styled native collapse control."""
    _inject(
        """
        /* ===== SIDEBAR ===== */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f0c29 0%, #1e1b4b 55%, #2e1065 100%);
            border-right: 1px solid rgba(167, 139, 250, 0.15);
        }
        section[data-testid="stSidebar"] * { color: #e2e8f0; }

        section[data-testid="stSidebar"] .pd-sidebar-brand {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            padding: 0.6rem 0.2rem 1.2rem 0.2rem;
            border-bottom: 1px solid rgba(167, 139, 250, 0.15);
            margin-bottom: 0.8rem;
        }
        section[data-testid="stSidebar"] .pd-sidebar-brand .pd-logo {
            font-size: 1.6rem;
            filter: drop-shadow(0 0 10px rgba(167, 139, 250, 0.7));
        }
        section[data-testid="stSidebar"] .pd-sidebar-brand .pd-brand-text {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 700;
            font-size: 1.05rem;
            background: linear-gradient(90deg, #a78bfa, #67e8f9);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        section[data-testid="stSidebar"] .pd-user-chip {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(255,255,255,0.06);
            border: 1px solid rgba(167,139,250,0.2);
            border-radius: 12px;
            padding: 0.5rem 0.7rem;
            margin-bottom: 1rem;
            font-size: 0.85rem;
        }

        /* Radio-based nav styled as glowing pill menu items */
        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 0.25rem;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            background: rgba(255,255,255,0.03);
            border: 1px solid transparent;
            border-radius: 12px;
            padding: 0.55rem 0.8rem !important;
            transition: background 0.2s ease, border-color 0.2s ease, transform 0.15s ease;
            cursor: pointer;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(167, 139, 250, 0.12);
            transform: translateX(3px);
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(90deg, rgba(124,58,237,0.35), rgba(6,182,212,0.2));
            border-color: rgba(167, 139, 250, 0.5);
            box-shadow: 0 0 14px rgba(124, 58, 237, 0.35);
        }

        /* Style Streamlit's native sidebar collapse arrow so it feels intentional */
        button[data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {
            background: linear-gradient(135deg, #7c3aed, #06b6d4) !important;
            border-radius: 50% !important;
            box-shadow: 0 4px 14px rgba(124, 58, 237, 0.45) !important;
            transition: transform 0.2s ease !important;
        }
        button[data-testid="stSidebarCollapseButton"]:hover,
        [data-testid="collapsedControl"]:hover {
            transform: scale(1.1);
        }

        section[data-testid="stSidebar"] hr {
            border-color: rgba(167, 139, 250, 0.15);
        }
        """
    )


def load_dashboard_css() -> None:
    """DASHBOARD: stat tiles, quick action cards, activity feed."""
    _inject(
        """
        /* ===== DASHBOARD ===== */
        .pd-stat-tile {
            background: linear-gradient(135deg, rgba(124,58,237,0.08), rgba(6,182,212,0.08));
            border: 1px solid rgba(124, 58, 237, 0.18);
            border-radius: 16px;
            padding: 1.1rem 1.2rem;
            text-align: left;
        }
        .pd-stat-tile .pd-stat-label {
            font-size: 0.8rem;
            color: #64748b;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .pd-stat-tile .pd-stat-value {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(90deg, #7c3aed, #06b6d4);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .pd-activity-item {
            border-left: 3px solid #7c3aed;
            padding: 0.4rem 0.8rem;
            margin-bottom: 0.5rem;
            background: rgba(124, 58, 237, 0.04);
            border-radius: 0 10px 10px 0;
            font-size: 0.88rem;
        }
        """
    )


def load_animation_css() -> None:
    """ANIMATIONS: shared entrance/hover animation classes usable anywhere."""
    _inject(
        """
        /* ===== ANIMATIONS ===== */
        .pd-fade-in { animation: pd-fade 0.5s ease; }
        @keyframes pd-fade { from { opacity: 0; } to { opacity: 1; } }

        .pd-slide-up { animation: pd-slide 0.45s ease; }
        @keyframes pd-slide {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
        }
        """
    )


def load_responsive_css() -> None:
    """RESPONSIVE: breakpoints for dashboard cards, forms, sidebar behavior on small screens."""
    _inject(
        """
        /* ===== RESPONSIVE ===== */
        @media (max-width: 900px) {
            .pd-card { padding: 1.1rem 1.2rem; }
            .pd-stat-tile { padding: 0.9rem 1rem; }
        }
        @media (max-width: 600px) {
            .pd-hero h1 { font-size: 1.7rem; }
        }
        """
    )


def load_all_css() -> None:
    """Convenience: load every CSS section in the correct order."""
    load_global_css()
    load_animation_css()
    load_responsive_css()
    load_dashboard_css()
    load_sidebar_css()


def render_login_background() -> None:
    """Inject the fixed gradient background + a handful of floating particles for the login page."""
    st.markdown('<div class="pd-login-bg"></div>', unsafe_allow_html=True)
    particles_html = ""
    positions = [
        (8, 15, 70, 0), (85, 10, 90, 2), (15, 75, 60, 4),
        (75, 80, 100, 1), (45, 25, 50, 3),
    ]
    for left, top, size, delay in positions:
        particles_html += (
            f'<div class="pd-particle" style="left:{left}%; top:{top}%; '
            f'width:{size}px; height:{size}px; animation-delay:{delay}s;"></div>'
        )
    st.markdown(particles_html, unsafe_allow_html=True)
