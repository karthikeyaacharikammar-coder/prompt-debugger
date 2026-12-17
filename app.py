"""
app.py
Prompt Debugger | AI Prompt Optimization System
Main Streamlit entrypoint: session state, auth flow, routing, and all pages.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from auth import auth
from core.gemini_client import GeminiClient, STYLE_INSTRUCTIONS
from core.prompt_analyzer import analyze_prompt
from core.templates_data import TEMPLATES, get_categories, get_templates_by_category
from database import db
from utils import export_utils, styling

st.set_page_config(
    page_title="Prompt Debugger | AI Prompt Optimization",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

db.init_db()


# ----------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------

def init_session_state() -> None:
    defaults = {
        "logged_in": False,
        "user": None,
        "page": "Dashboard",
        "auth_mode": "login",  # "login" or "register"
        "chat_history": [],
        "last_analysis": None,
        "last_original_prompt": "",
        "last_improved_prompt": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


def get_gemini_api_key() -> str | None:
    """
    Resolve the active Gemini API key.
    Priority: an admin-configured key stored in the database, then
    `.streamlit/secrets.toml` / environment as a fallback for first-run setups.
    """
    db_key = db.get_setting("GEMINI_API_KEY")
    if db_key:
        return db_key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def get_cached_gemini_client(api_key: str | None) -> GeminiClient:
    return GeminiClient(api_key=api_key)


def get_client() -> GeminiClient:
    return get_cached_gemini_client(get_gemini_api_key())


# ----------------------------------------------------------------------
# Auth pages
# ----------------------------------------------------------------------

def render_login_register() -> None:
    styling.render_login_background()

    st.markdown('<div class="pd-login-wrapper">', unsafe_allow_html=True)
    left, right = st.columns([1.1, 1], gap="large")

    with left:
        st.markdown(
            """
            <div class="pd-hero">
                <div class="pd-glow-icon">🧠</div>
                <h1>Transform your prompts.<br/>Get better AI results.</h1>
                <p>Prompt Debugger analyzes, scores, and rewrites your prompts so every
                request you send to an AI model lands with clarity, context, and purpose.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown('<div class="pd-auth-card">', unsafe_allow_html=True)

        if st.session_state.auth_mode == "login":
            _render_login_form()
        else:
            _render_register_form()

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


def _render_login_form() -> None:
    st.markdown("<h2>🧠 Prompt Debugger</h2>", unsafe_allow_html=True)
    st.markdown('<p class="pd-subtitle">Welcome back — log in to continue.</p>', unsafe_allow_html=True)

    with st.form("login_form", clear_on_submit=False):
        identifier = st.text_input("Username or Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        result = auth.login_user(identifier, password)
        if result.success:
            st.session_state.logged_in = True
            st.session_state.user = result.user
            st.session_state.page = "Dashboard"
            st.success("✅ Login successful. Redirecting…")
            st.rerun()
        else:
            st.error(f"❌ {result.message}")

    st.markdown(
        '<div class="pd-auth-toggle-row">Don\'t have an account?</div>',
        unsafe_allow_html=True,
    )
    if st.button("Create Account", key="go_register", use_container_width=True):
        st.session_state.auth_mode = "register"
        st.rerun()


def _render_register_form() -> None:
    st.markdown("<h2>✨ Create Account</h2>", unsafe_allow_html=True)
    st.markdown('<p class="pd-subtitle">Join Prompt Debugger — it takes a minute.</p>', unsafe_allow_html=True)

    with st.form("register_form", clear_on_submit=False):
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submitted = st.form_submit_button("Create Account", use_container_width=True)

    if submitted:
        result = auth.register_user(username, email, password, confirm_password)
        if result.success:
            st.success("✅ Account created! You can now log in.")
            st.session_state.auth_mode = "login"
            st.rerun()
        else:
            st.error(f"⚠️ {result.message}")

    st.markdown(
        '<div class="pd-auth-toggle-row">Already have an account?</div>',
        unsafe_allow_html=True,
    )
    if st.button("Back to Login", key="go_login", use_container_width=True):
        st.session_state.auth_mode = "login"
        st.rerun()


# ----------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------

def render_sidebar() -> str:
    user = st.session_state.user

    with st.sidebar:
        st.markdown(
            """
            <div class="pd-sidebar-brand">
                <div class="pd-logo">🧠</div>
                <div class="pd-brand-text">Prompt Debugger</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="pd-user-chip">👤 <b>{user["username"]}</b>'
            f'&nbsp;·&nbsp;<span style="opacity:0.7;">{user["role"]}</span></div>',
            unsafe_allow_html=True,
        )

        menu_items = {
            "Dashboard": "🏠 Dashboard",
            "Prompt Debugger": "🐞 Prompt Debugger",
            "AI Improver": "✨ AI Improver",
            "AI Assistant": "🤖 AI Assistant",
            "Templates": "📚 Templates",
            "History": "🕒 History",
            "Analytics": "📊 Analytics",
            "Profile": "👤 Profile",
        }
        if user["role"] == "admin":
            menu_items["Admin Panel"] = "🛡 Admin Panel"

        labels = list(menu_items.values())
        keys = list(menu_items.keys())
        current_key = st.session_state.page if st.session_state.page in keys else "Dashboard"
        current_index = keys.index(current_key)

        selected_label = st.radio(
            "Navigate",
            labels,
            index=current_index,
            label_visibility="collapsed",
            key="nav_radio",
        )
        selected_page = keys[labels.index(selected_label)]
        st.session_state.page = selected_page

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            db.log_activity(user["id"], "logout", "User logged out")
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.page = "Dashboard"
            st.session_state.chat_history = []
            st.rerun()

    return selected_page


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------

def render_dashboard() -> None:
    user = st.session_state.user
    st.markdown(f"### Welcome back, {user['username']} 👋")
    st.caption("Here's what's happening with your prompts.")

    stats = db.user_stats(user["id"])
    cols = st.columns(4)
    tile_data = [
        ("Total Prompts Analyzed", stats["total_prompts"]),
        ("Average Quality Score", f"{stats['avg_score']}/100"),
        ("Categories Used", stats["categories_used"]),
        ("Improvement Styles", stats["styles_used"]),
    ]
    for col, (label, value) in zip(cols, tile_data):
        with col:
            st.markdown(
                f"""
                <div class="pd-stat-tile pd-slide-up">
                    <div class="pd-stat-label">{label}</div>
                    <div class="pd-stat-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.write("")
    st.markdown("#### Quick Actions")
    qa1, qa2, qa3 = st.columns(3)
    with qa1:
        if st.button("🔍 Analyze a New Prompt", use_container_width=True):
            st.session_state.page = "Prompt Debugger"
            st.rerun()
    with qa2:
        if st.button("✨ Improve a Prompt", use_container_width=True):
            st.session_state.page = "AI Improver"
            st.rerun()
    with qa3:
        if st.button("📚 Browse Templates", use_container_width=True):
            st.session_state.page = "Templates"
            st.rerun()

    st.write("")
    col_left, col_right = st.columns([1.3, 1])

    with col_left:
        st.markdown("#### Latest Prompts")
        prompts = db.get_user_prompts(user["id"], limit=5)
        if not prompts:
            st.info("No prompts analyzed yet — try the Prompt Debugger tab.")
        for p in prompts:
            with st.container():
                st.markdown(
                    f"""
                    <div class="pd-card pd-fade-in" style="margin-bottom:0.7rem;">
                        <span class="pd-badge">{p['category'] or 'General'}</span>
                        &nbsp;<b>Score: {p['overall_score'] or 'N/A'}</b>
                        <p style="margin-top:0.5rem; color:#475569;">{(p['original_prompt'] or '')[:140]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with col_right:
        st.markdown("#### Recent Activity")
        activities = db.recent_activity(user["id"], limit=8)
        if not activities:
            st.info("No activity yet.")
        for a in activities:
            st.markdown(
                f'<div class="pd-activity-item">{a["action"].replace("_", " ").title()} '
                f'&mdash; <span style="opacity:0.7;">{a["created_at"][:16].replace("T", " ")}</span></div>',
                unsafe_allow_html=True,
            )


def render_debugger() -> None:
    st.markdown("### 🐞 Prompt Debugger")
    st.caption("Paste a prompt to get an instant quality analysis.")

    prompt_text = st.text_area("Your prompt", height=160, placeholder="e.g. Write a blog post about...")

    if st.button("Analyze Prompt", type="primary"):
        if not prompt_text or not prompt_text.strip():
            st.warning("⚠️ Prompt cannot be empty.")
        else:
            result = analyze_prompt(prompt_text)
            st.session_state.last_analysis = result.to_dict()
            st.session_state.last_original_prompt = prompt_text

            user = st.session_state.user
            db.save_prompt(
                user_id=user["id"],
                original_prompt=prompt_text,
                improved_prompt=None,
                style=None,
                category=result.category,
                overall_score=result.overall_score,
                issues="; ".join(result.issues),
                suggestions="; ".join(result.suggestions),
            )
            db.log_activity(user["id"], "prompt_analyzed", f"Score: {result.overall_score}")

    analysis = st.session_state.last_analysis
    if analysis:
        st.write("")
        st.markdown(
            f"""
            <div class="pd-card pd-slide-up">
                <span class="pd-badge">{analysis['category']}</span>
                <h2 style="margin:0.4rem 0;">Overall Score: {analysis['overall_score']}/100</h2>
                <p style="color:#64748b;">Tone: {analysis['tone']} · {analysis['length_words']} words</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        metric_cols = st.columns(6)
        metrics = ["clarity", "specificity", "context", "structure", "ambiguity", "completeness"]
        for col, m in zip(metric_cols, metrics):
            with col:
                st.metric(m.capitalize(), f"{analysis[m]}")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### ⚠️ Issues Detected")
            if analysis["issues"]:
                for issue in analysis["issues"]:
                    st.markdown(f"- {issue}")
            else:
                st.success("No major issues detected.")
        with c2:
            st.markdown("#### 💡 Suggestions")
            for s in analysis["suggestions"]:
                st.markdown(f"- {s}")

        if st.button("Send to AI Improver ✨"):
            st.session_state.page = "AI Improver"
            st.rerun()


def render_improver() -> None:
    st.markdown("### ✨ AI Improver")
    st.caption("Rewrite your prompt in a chosen style using Gemini.")

    client = get_client()
    if not client.is_ready:
        st.warning(f"⚠️ {client.init_error}")

    default_prompt = st.session_state.last_original_prompt
    prompt_text = st.text_area("Prompt to improve", value=default_prompt, height=140)
    style = st.selectbox("Improvement style", list(STYLE_INSTRUCTIONS.keys()))

    if st.button("Improve Prompt", type="primary"):
        if not prompt_text or not prompt_text.strip():
            st.warning("⚠️ Prompt cannot be empty.")
        elif not client.is_ready:
            st.error(f"❌ {client.init_error}")
        else:
            with st.spinner("Improving your prompt…"):
                response = client.improve_prompt(prompt_text, style=style)
            if response.ok:
                st.session_state.last_improved_prompt = response.text
                analysis = analyze_prompt(prompt_text)
                user = st.session_state.user
                db.save_prompt(
                    user_id=user["id"],
                    original_prompt=prompt_text,
                    improved_prompt=response.text,
                    style=style,
                    category=analysis.category,
                    overall_score=analysis.overall_score,
                    issues="; ".join(analysis.issues),
                    suggestions="; ".join(analysis.suggestions),
                )
                db.log_activity(user["id"], "prompt_improved", f"Style: {style}")
            else:
                st.error(f"❌ {response.error}")

    if st.session_state.last_improved_prompt:
        st.write("")
        st.markdown("#### Improved Prompt")
        st.markdown(
            f'<div class="pd-card pd-fade-in">{st.session_state.last_improved_prompt}</div>',
            unsafe_allow_html=True,
        )
        st.code(st.session_state.last_improved_prompt, language=None)


def render_assistant() -> None:
    st.markdown("### 🤖 AI Prompt Assistant")
    st.caption("Chat with the assistant to rewrite, improve, or understand your prompts.")

    client = get_client()
    if not client.is_ready:
        st.warning(f"⚠️ {client.init_error}")

    for turn in st.session_state.chat_history:
        with st.chat_message("user" if turn["role"] == "user" else "assistant"):
            st.write(turn["content"])

    quick_cols = st.columns(4)
    quick_actions = ["Rewrite", "Improve", "Explain", "Make Professional"]
    quick_clicked = None
    for col, label in zip(quick_cols, quick_actions):
        with col:
            if st.button(label, use_container_width=True, key=f"quick_{label}"):
                quick_clicked = label

    user_message = st.chat_input("Ask the AI to rewrite, improve, or explain your prompt…")

    message_to_send = None
    if quick_clicked and st.session_state.last_original_prompt:
        message_to_send = f"{quick_clicked} this prompt: {st.session_state.last_original_prompt}"
    elif user_message:
        message_to_send = user_message

    if message_to_send:
        st.session_state.chat_history.append({"role": "user", "content": message_to_send})
        if not client.is_ready:
            reply = f"⚠️ {client.init_error}"
        else:
            with st.spinner("Thinking…"):
                response = client.chat(message_to_send, history=st.session_state.chat_history[:-1])
            reply = response.text if response.ok else f"❌ {response.error}"
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()


def render_templates() -> None:
    st.markdown("### 📚 Templates")
    st.caption("Start from a proven prompt structure.")

    categories = ["All"] + get_categories()
    selected_cat = st.selectbox("Category", categories)
    templates = get_templates_by_category(selected_cat)

    cols = st.columns(2)
    for idx, t in enumerate(templates):
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="pd-card pd-fade-in" style="margin-bottom:1rem;">
                    <span class="pd-badge">{t['category']}</span>
                    <h4>{t['icon']} {t['title']}</h4>
                    <p style="color:#475569; font-size:0.9rem;">{t['prompt'][:160]}…</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Use Template", key=f"use_{idx}"):
                st.session_state.last_original_prompt = t["prompt"]
                st.session_state.page = "Prompt Debugger"
                st.rerun()


def render_history() -> None:
    st.markdown("### 🕒 History")
    user = st.session_state.user
    prompts = db.get_user_prompts(user["id"], limit=200)

    if not prompts:
        st.info("No prompt history yet.")
        return

    df = export_utils.prompts_to_dataframe(prompts)
    st.dataframe(df, use_container_width=True, hide_index=True)

    col1, col2 = st.columns(2)
    with col1:
        csv_bytes = export_utils.export_csv(prompts)
        st.download_button("⬇️ Export CSV", data=csv_bytes, file_name="prompt_history.csv", mime="text/csv")
    with col2:
        pdf_bytes = export_utils.export_pdf(prompts)
        st.download_button(
            "⬇️ Export PDF", data=pdf_bytes, file_name="prompt_history.pdf", mime="application/pdf"
        )


def render_analytics() -> None:
    st.markdown("### 📊 Analytics")
    user = st.session_state.user
    prompts = db.get_user_prompts(user["id"], limit=500)

    if not prompts:
        st.info("Analyze some prompts first to see analytics here.")
        return

    df = export_utils.prompts_to_dataframe(prompts)
    df["Created At"] = pd.to_datetime(df["Created At"])

    c1, c2 = st.columns(2)
    with c1:
        fig = px.line(
            df.sort_values("Created At"), x="Created At", y="Score",
            title="Quality Score Over Time", markers=True,
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        cat_counts = df["Category"].replace("", "General").value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig2 = px.pie(cat_counts, names="Category", values="Count", title="Prompts by Category", hole=0.45)
        st.plotly_chart(fig2, use_container_width=True)

    style_counts = df["Style"].replace("", "None").value_counts().reset_index()
    style_counts.columns = ["Style", "Count"]
    fig3 = px.bar(style_counts, x="Style", y="Count", title="Improvement Styles Used")
    fig3.update_layout(template="plotly_white")
    st.plotly_chart(fig3, use_container_width=True)


def render_profile() -> None:
    user = st.session_state.user
    st.markdown("### 👤 Profile")

    st.markdown(
        f"""
        <div class="pd-card">
            <h3>{user['username']}</h3>
            <p style="color:#64748b;">{user['email']}</p>
            <span class="pd-badge">{user['role'].upper()}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    stats = db.user_stats(user["id"])
    cols = st.columns(4)
    for col, (label, value) in zip(
        cols,
        [
            ("Total Prompts", stats["total_prompts"]),
            ("Avg Score", stats["avg_score"]),
            ("Categories", stats["categories_used"]),
            ("Styles", stats["styles_used"]),
        ],
    ):
        with col:
            st.metric(label, value)


def _mask_key(key: str) -> str:
    if not key:
        return ""
    if len(key) <= 8:
        return "•" * len(key)
    return f"{key[:4]}{'•' * (len(key) - 8)}{key[-4:]}"


def render_admin() -> None:
    st.markdown("### 🛡 Admin Panel")

    tab_users, tab_api = st.tabs(["👥 Users", "🔑 Gemini API Key"])

    with tab_users:
        users = db.list_users()
        st.markdown(f"**Total registered users:** {len(users)}")

        rows = [{"ID": u["id"], "Username": u["username"], "Email": u["email"],
                 "Role": u["role"], "Joined": u["created_at"][:10]} for u in users]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab_api:
        st.caption(
            "Configure the Gemini API key used for AI Improver and the AI Assistant chatbot. "
            "This is stored in the app database and takes priority over `.streamlit/secrets.toml`."
        )

        meta = db.get_setting_meta("GEMINI_API_KEY")
        env_key = None
        try:
            env_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            pass

        if meta and meta["value"]:
            st.success(f"✅ Active key (from database): `{_mask_key(meta['value'])}`")
            st.caption(f"Last updated {meta['updated_at'][:16].replace('T', ' ')} UTC")
        elif env_key:
            st.info(f"ℹ️ Using key from `.streamlit/secrets.toml`: `{_mask_key(env_key)}` (no database key set yet)")
        else:
            st.warning("⚠️ No Gemini API key is configured. AI Improver and AI Assistant will not work.")

        st.write("")
        with st.form("api_key_form", clear_on_submit=True):
            new_key = st.text_input(
                "Gemini API key",
                type="password",
                placeholder="Paste your Gemini API key (from aistudio.google.com/apikey)",
            )
            col_save, col_clear = st.columns(2)
            save_clicked = col_save.form_submit_button("💾 Save Key", use_container_width=True, type="primary")
            clear_clicked = col_clear.form_submit_button("🗑️ Clear Stored Key", use_container_width=True)

        if save_clicked:
            if not new_key or not new_key.strip():
                st.warning("⚠️ Enter a key before saving.")
            else:
                db.set_setting("GEMINI_API_KEY", new_key.strip(), updated_by=st.session_state.user["id"])
                db.log_activity(st.session_state.user["id"], "api_key_updated", "Gemini API key configured")
                get_cached_gemini_client.clear()
                st.success("✅ API key saved. Testing connection…")
                test_client = GeminiClient(api_key=new_key.strip())
                test_response = test_client.generate("Say 'OK' and nothing else.")
                if test_response.ok:
                    st.success("✅ Connection test succeeded — the key is valid.")
                else:
                    st.error(f"⚠️ Key was saved, but the test call failed: {test_response.error}")
                st.rerun()

        if clear_clicked:
            db.delete_setting("GEMINI_API_KEY")
            db.log_activity(st.session_state.user["id"], "api_key_cleared", "Gemini API key removed")
            get_cached_gemini_client.clear()
            st.info("🗑️ Stored API key cleared. Falling back to `.streamlit/secrets.toml` if present.")
            st.rerun()


PAGE_MAP = {
    "Dashboard": render_dashboard,
    "Prompt Debugger": render_debugger,
    "AI Improver": render_improver,
    "AI Assistant": render_assistant,
    "Templates": render_templates,
    "History": render_history,
    "Analytics": render_analytics,
    "Profile": render_profile,
    "Admin Panel": render_admin,
}


# ----------------------------------------------------------------------
# App shell
# ----------------------------------------------------------------------

def render_authenticated_app() -> None:
    styling.load_all_css()
    selected_page = render_sidebar()

    if selected_page == "Admin Panel" and st.session_state.user["role"] != "admin":
        st.error("❌ You do not have access to this page.")
        return

    render_fn = PAGE_MAP.get(selected_page, render_dashboard)
    render_fn()


def main() -> None:
    if st.session_state.logged_in and st.session_state.user:
        render_authenticated_app()
    else:
        styling.load_global_css()
        styling.load_login_css()
        render_login_register()


if __name__ == "__main__":
    main()
