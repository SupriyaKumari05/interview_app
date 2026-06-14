import streamlit as st
from database import init_db, register_user, login_user
from sidebar import show_sidebar

init_db()

st.set_page_config(
    page_title="InterviewAI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None


# ── HERO / LOGIN PAGE ──────────────────────────────────────────────────────────
def show_login():
    st.markdown("""
    <style>
    @keyframes pulse-ring {
        0%   { transform: scale(1);    opacity: 0.7; }
        50%  { transform: scale(1.12); opacity: 0.3; }
        100% { transform: scale(1);    opacity: 0.7; }
    }
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50%       { transform: translateY(-8px); }
    }
    .hero-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        padding: 2.5rem 0 2rem;
        gap: 0;
    }
    .pulse-container {
        position: relative;
        width: 110px;
        height: 110px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 1.5rem;
    }
    .pulse-ring {
        position: absolute;
        inset: -14px;
        border-radius: 50%;
        border: 2px solid #4F7EFF;
        animation: pulse-ring 2.6s ease-in-out infinite;
    }
    .pulse-ring-2 {
        position: absolute;
        inset: -26px;
        border-radius: 50%;
        border: 1px solid #7C5CFC;
        animation: pulse-ring 2.6s ease-in-out infinite 0.5s;
    }
    .bot-avatar {
        width: 100px;
        height: 100px;
        background: linear-gradient(135deg, #1A2240 0%, #2D3A6B 100%);
        border-radius: 50%;
        border: 2px solid #4F7EFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 3rem;
        animation: float 3.5s ease-in-out infinite;
        box-shadow: 0 0 40px rgba(79,126,255,0.3);
        z-index: 1;
    }
    .hero-title {
        font-family: 'Syne', sans-serif !important;
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg, #F0F4FF 0%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        margin: 0 0 0.4rem !important;
        letter-spacing: -0.03em;
    }
    .hero-sub {
        font-family: 'Inter', sans-serif;
        color: #7A8FC4;
        font-size: 1.05rem;
        text-align: center;
        margin: 0 0 2.5rem !important;
        font-weight: 400;
    }
    .badge-row {
        display: flex;
        gap: 0.6rem;
        justify-content: center;
        flex-wrap: wrap;
        margin-bottom: 2.5rem;
    }
    .badge {
        background: #1A2240;
        border: 1px solid #2D3A6B;
        border-radius: 99px;
        padding: 0.35rem 0.9rem;
        font-family: 'Inter', sans-serif;
        font-size: 0.8rem;
        color: #B8C5E8;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    </style>
    <div class="hero-wrap">
        <div class="pulse-container">
            <div class="pulse-ring-2"></div>
            <div class="pulse-ring"></div>
            <div class="bot-avatar">🤖</div>
        </div>
        <div class="hero-title">InterviewAI</div>
        <div class="hero-sub">Your AI-powered interview coach. Practice. Improve. Get hired.</div>
        <div class="badge-row">
            <span class="badge">⚡ Real-time feedback</span>
            <span class="badge">🎯 Role-based questions</span>
            <span class="badge">📄 Resume analysis</span>
            <span class="badge">📊 Progress tracking</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_login, tab_register = st.tabs(["🔐  Sign In", "✨  Create Account"])

    with tab_login:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Sign In →", use_container_width=True)
        if submitted:
            if not username or not password:
                st.error("⚠️ Please fill in all fields.")
            else:
                user = login_user(username.strip(), password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password.")

    with tab_register:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        with st.form("register_form"):
            new_user = st.text_input("Choose a username", placeholder="e.g. john_doe")
            new_pass = st.text_input("Choose a password", type="password", placeholder="Min. 6 characters")
            confirm  = st.text_input("Confirm password", type="password", placeholder="Repeat your password")
            submitted = st.form_submit_button("Create Account →", use_container_width=True)
        if submitted:
            if not new_user or not new_pass:
                st.error("⚠️ Please fill in all fields.")
            elif len(new_pass) < 6:
                st.error("⚠️ Password must be at least 6 characters.")
            elif new_pass != confirm:
                st.error("❌ Passwords do not match.")
            else:
                if register_user(new_user.strip(), new_pass):
                    st.success("✅ Account created! Sign in above.")
                else:
                    st.error("❌ Username already taken.")


# ── DASHBOARD ──────────────────────────────────────────────────────────────────
def show_home():
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg,#1A2240 0%,#141B35 100%);
        border: 1px solid #2D3A6B;
        border-radius: 16px;
        padding: 1.5rem 1.8rem;
        margin-bottom: 1.8rem;
        display: flex;
        align-items: center;
        gap: 1rem;
    ">
        <div style="font-size:2.4rem">👋</div>
        <div>
            <div style="font-family:'Syne',sans-serif;font-size:1.5rem;font-weight:700;
                        color:#F0F4FF;letter-spacing:-0.02em;">
                Welcome back, {st.session_state.username}!
            </div>
            <div style="font-family:'Inter',sans-serif;font-size:0.88rem;color:#7A8FC4;margin-top:2px;">
                Ready for your next practice session?
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
    .card-grid { display: flex; flex-direction: column; gap: 1rem; margin-bottom: 1.5rem; }
    .menu-card {
        background: #1A2240;
        border: 1px solid #2D3A6B;
        border-radius: 16px;
        padding: 1.4rem 1.6rem;
        display: flex;
        align-items: center;
        gap: 1.2rem;
        transition: border-color 0.2s, transform 0.15s;
        cursor: pointer;
    }
    .menu-card:hover { border-color: #4F7EFF; transform: translateX(4px); }
    .card-icon {
        width: 54px; height: 54px;
        border-radius: 14px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.6rem;
        flex-shrink: 0;
    }
    .card-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.05rem;
        font-weight: 700;
        color: #F0F4FF;
        margin-bottom: 3px;
    }
    .card-desc {
        font-family: 'Inter', sans-serif;
        font-size: 0.83rem;
        color: #7A8FC4;
    }
    .card-arrow { margin-left: auto; color: #4F7EFF; font-size: 1.3rem; }
    </style>
    """, unsafe_allow_html=True)

    # Card 1 – Standard Interview
    st.markdown("""
    <div class="menu-card">
        <div class="card-icon" style="background:rgba(79,126,255,0.12);">🎯</div>
        <div>
            <div class="card-title">Standard Interview</div>
            <div class="card-desc">Choose role, difficulty & type — AI generates tailored questions</div>
        </div>
        <div class="card-arrow">›</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Start Standard Interview", key="std", use_container_width=True):
        st.switch_page("pages/1_Standard_Interview.py")

    # Card 2 – Resume Interview
    st.markdown("""
    <div class="menu-card" style="margin-top:-0.6rem">
        <div class="card-icon" style="background:rgba(167,139,250,0.12);">📄</div>
        <div>
            <div class="card-title">Resume Interview</div>
            <div class="card-desc">Upload your PDF resume — get questions based on your experience</div>
        </div>
        <div class="card-arrow">›</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Start Resume Interview", key="res", use_container_width=True):
        st.switch_page("pages/2_Resume_Interview.py")

    # Card 3 – Reports
    st.markdown("""
    <div class="menu-card" style="margin-top:-0.6rem">
        <div class="card-icon" style="background:rgba(52,211,153,0.12);">📊</div>
        <div>
            <div class="card-title">My Reports</div>
            <div class="card-desc">Review your scores, feedback and track improvement over time</div>
        </div>
        <div class="card-arrow">›</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("View My Reports", key="rep", use_container_width=True):
        st.switch_page("pages/3_Reports.py")

    st.divider()
    if st.button("Sign Out", type="secondary"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


if st.session_state.logged_in:
    show_sidebar("home")
    show_home()
else:
    show_sidebar()
    show_login()
