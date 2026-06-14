import streamlit as st
from database import get_reports
from sidebar import show_sidebar

st.set_page_config(page_title="InterviewAI · Reports", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if not st.session_state.get("logged_in"):
    st.warning("Please sign in first.")
    if st.button("← Back to Login"): st.switch_page("app.py")
    st.stop()

show_sidebar("reports")

if st.button("← Home"): st.switch_page("app.py")

st.markdown("""
<div style="text-align:center;padding:1.5rem 0 0.5rem">
    <div style="font-size:3rem;margin-bottom:0.5rem">📊</div>
    <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;
                color:#F0F4FF;letter-spacing:-0.02em;">My Reports</div>
    <div style="font-family:'Inter',sans-serif;color:#7A8FC4;font-size:0.95rem;margin-top:0.3rem">
        Track your progress and improvement over time
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

reports = get_reports(st.session_state.username)

if not reports:
    st.markdown("""
    <div style="background:#1A2240;border:1px solid #2D3A6B;border-radius:16px;
                padding:3rem;text-align:center;">
        <div style="font-size:3rem;margin-bottom:1rem">🎯</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.2rem;font-weight:700;color:#F0F4FF;">
            No interviews yet
        </div>
        <div style="font-family:'Inter',sans-serif;color:#7A8FC4;margin-top:0.4rem;font-size:0.9rem;">
            Complete your first interview to see your results here
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    if st.button("Start an Interview →", use_container_width=True):
        st.switch_page("app.py")
else:
    scores = [r["total_score"] for r in reports]
    max_scores = [r["max_score"] for r in reports]
    pcts = [int(s/m*100) for s,m in zip(scores,max_scores)]
    avg_pct  = int(sum(pcts)/len(pcts))
    best_pct = max(pcts)

    c1, c2, c3 = st.columns(3)
    c1.metric("Sessions Done", len(reports))
    c2.metric("Average Score",  f"{avg_pct}%")
    c3.metric("Best Score",     f"{best_pct}%")

    st.divider()

    for r, pct in zip(reports, pcts):
        bar_color = "#34D399" if pct >= 80 else "#4F7EFF" if pct >= 60 else "#F87171"
        icon      = "🟢" if pct >= 80 else "🟡" if pct >= 60 else "🔴"
        date      = r["created_at"][:10] if r["created_at"] else "—"

        with st.expander(f"{icon}  {r['role']}  ·  {r['interview_type'] or 'Interview'}  ·  {pct}%  ·  {date}"):
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1rem">
                <div style="font-family:'JetBrains Mono',monospace;font-size:1.8rem;
                            font-weight:600;color:{bar_color}">{pct}%</div>
                <div style="flex:1">
                    <div style="background:#0A0F1E;border-radius:99px;height:8px;overflow:hidden">
                        <div style="width:{pct}%;background:{bar_color};height:100%;border-radius:99px"></div>
                    </div>
                    <div style="font-family:'Inter',sans-serif;font-size:0.8rem;color:#7A8FC4;margin-top:4px;">
                        {r['total_score']}/{r['max_score']} points
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("**Full Session Feedback:**")
            with st.container():
                st.text(r["feedback"])
