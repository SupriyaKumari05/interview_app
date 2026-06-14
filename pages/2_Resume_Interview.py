import streamlit as st
from gemini_helper import generate_resume_questions, evaluate_answer
from resume_parser import extract_resume_text
from database import save_report
from utils import extract_score, validate_answer
from sidebar import show_sidebar

st.set_page_config(page_title="InterviewAI · Resume", page_icon="📄",
                   layout="wide", initial_sidebar_state="expanded")

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if not st.session_state.get("logged_in"):
    st.warning("Please sign in first.")
    if st.button("← Back to Login"): st.switch_page("app.py")
    st.stop()

for k, v in [("r_started",False),("r_questions",[]),("r_current",0),
              ("r_answers",[]),("r_feedbacks",[]),("r_done",False),
              ("r_role",""),("r_resume_text","")]:
    if k not in st.session_state: st.session_state[k] = v

def reset():
    for k in ["r_started","r_questions","r_current","r_answers",
              "r_feedbacks","r_done","r_role","r_resume_text"]:
        del st.session_state[k]
    st.rerun()


# ── SETUP ──────────────────────────────────────────────────────────────────────
if not st.session_state.r_started and not st.session_state.r_done:
    show_sidebar("resume")
    if st.button("← Home"): st.switch_page("app.py")

    st.markdown("""
    <div style="text-align:center;padding:1.5rem 0 0.5rem">
        <div style="font-size:3rem;margin-bottom:0.5rem">📄</div>
        <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;
                    color:#F0F4FF;letter-spacing:-0.02em;">Resume Interview</div>
        <div style="font-family:'Inter',sans-serif;color:#7A8FC4;font-size:0.95rem;margin-top:0.3rem">
            AI reads your resume and asks questions based on your actual experience
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    with st.form("resume_setup"):
        st.markdown("**🏷️ Target Job Role**")
        role = st.text_input("", placeholder="e.g. Software Engineer, ML Engineer, Data Analyst",
                             label_visibility="collapsed")
        st.markdown("**📎 Upload Resume (PDF)**")
        uploaded_file = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
        start = st.form_submit_button("⚡ Analyse Resume & Generate Questions", use_container_width=True)

    if start:
        if not role.strip():
            st.error("⚠️ Please enter a job role.")
        elif uploaded_file is None:
            st.error("⚠️ Please upload a PDF resume.")
        else:
            with st.spinner("📖 Reading your resume and crafting personalized questions..."):
                try:
                    resume_text = extract_resume_text(uploaded_file)
                    if not resume_text.strip():
                        st.error("❌ Could not extract text. Make sure it's not a scanned image.")
                    else:
                        questions = generate_resume_questions(resume_text, role.strip())
                        if not questions:
                            st.error("Could not generate questions. Check your API key.")
                        else:
                            st.session_state.r_questions = questions
                            st.session_state.r_started = True
                            st.session_state.r_role = role.strip()
                            st.session_state.r_resume_text = resume_text
                            st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ── INTERVIEW ─────────────────────────────────────────────────────────────────
elif st.session_state.r_started and not st.session_state.r_done:
    show_sidebar("resume")
    questions = st.session_state.r_questions
    idx = st.session_state.r_current
    total = len(questions)

    st.markdown(f"""
    <div style="display:flex;align-items:center;justify-content:space-between;
                margin-bottom:1.5rem;padding-bottom:1rem;border-bottom:1px solid #2D3A6B;">
        <div>
            <div style="font-family:'Syne',sans-serif;font-size:1.3rem;font-weight:700;color:#F0F4FF;">
                📄 {st.session_state.r_role}
            </div>
            <div style="font-family:'Inter',sans-serif;font-size:0.82rem;color:#7A8FC4;margin-top:2px;">
                Resume-Based Interview
            </div>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:1rem;
                    color:#A78BFA;background:#1A2240;padding:0.4rem 0.9rem;
                    border-radius:99px;border:1px solid #2D3A6B;">
            {idx + 1} / {total}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(idx / total)

    st.markdown(f"""
    <div style="background:#1A2240;border:1px solid #2D3A6B;border-left:4px solid #A78BFA;
                border-radius:14px;padding:1.4rem 1.6rem;margin:1.2rem 0;">
        <div style="font-family:'Inter',sans-serif;font-size:0.75rem;font-weight:600;
                    text-transform:uppercase;letter-spacing:0.1em;color:#A78BFA;margin-bottom:0.6rem;">
            Question {idx + 1}
        </div>
        <div style="font-family:'Inter',sans-serif;font-size:1.05rem;
                    color:#F0F4FF;line-height:1.6;font-weight:500;">
            {questions[idx]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form(f"resume_answer_{idx}"):
        st.markdown("**✍️ Your Answer**")
        user_answer = st.text_area("", height=200,
                                   placeholder="Describe your experience and thought process...",
                                   label_visibility="collapsed")
        submit = st.form_submit_button("Submit Answer →", use_container_width=True)

    if submit:
        if not validate_answer(user_answer):
            st.warning("⚠️ Please write a more complete answer.")
        else:
            with st.spinner("🤖 Evaluating..."):
                try:
                    feedback = evaluate_answer(questions[idx], user_answer)
                    st.session_state.r_answers.append(user_answer)
                    st.session_state.r_feedbacks.append(feedback)
                    if idx + 1 >= total:
                        st.session_state.r_done = True
                        st.session_state.r_started = False
                    else:
                        st.session_state.r_current += 1
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ── RESULTS ────────────────────────────────────────────────────────────────────
elif st.session_state.r_done:
    show_sidebar("resume")
    feedbacks = st.session_state.r_feedbacks
    questions = st.session_state.r_questions
    answers   = st.session_state.r_answers
    scores    = [extract_score(f) for f in feedbacks]
    total_score = sum(scores)
    max_score   = len(scores) * 10
    pct         = int((total_score / max_score) * 100) if max_score else 0

    grade_color = "#34D399" if pct >= 80 else "#4F7EFF" if pct >= 60 else "#F87171"
    grade_icon  = "🏆" if pct >= 80 else "👍" if pct >= 60 else "📚"

    st.markdown(f"""
    <div style="text-align:center;padding:1.5rem 0 1rem">
        <div style="font-size:3rem;margin-bottom:0.6rem">{grade_icon}</div>
        <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;color:#F0F4FF;">
            Interview Complete
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:3rem;
                    font-weight:600;color:{grade_color};margin:0.5rem 0 0.2rem;">
            {pct}%
        </div>
        <div style="font-family:'Inter',sans-serif;font-size:0.88rem;color:#7A8FC4;margin-top:0.3rem;">
            {st.session_state.r_role} · Resume Interview
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Score", f"{total_score}/{max_score}")
    c2.metric("Percentage",  f"{pct}%")
    c3.metric("Questions",   len(questions))

    st.divider()
    st.markdown("### 📋 Detailed Feedback")
    for i, (q, a, f) in enumerate(zip(questions, answers, feedbacks)):
        sc = scores[i]
        bar_color = "#34D399" if sc >= 8 else "#4F7EFF" if sc >= 6 else "#F87171"
        with st.expander(f"Q{i+1}  ·  {sc}/10  —  {q[:70]}..."):
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:0.8rem;margin-bottom:1rem">
                <div style="font-family:'JetBrains Mono',monospace;font-size:1.5rem;
                            font-weight:600;color:{bar_color}">{sc}/10</div>
                <div style="flex:1;background:#0A0F1E;border-radius:99px;height:6px;overflow:hidden">
                    <div style="width:{sc*10}%;background:{bar_color};height:100%;border-radius:99px"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("**Your answer:**")
            st.markdown(f"> {a}")
            st.markdown("**AI Feedback:**")
            st.write(f)

    combined = "\n\n---\n\n".join(
        [f"Q{i+1}: {q}\n\nAnswer: {a}\n\nFeedback: {fb}"
         for i,(q,a,fb) in enumerate(zip(questions,answers,feedbacks))]
    )
    if not st.session_state.get("r_report_saved"):
        save_report(st.session_state.username, st.session_state.r_role,
                    "Resume-Based", total_score, max_score, combined)
        st.session_state.r_report_saved = True

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 New Interview", use_container_width=True): reset()
    with col2:
        if st.button("🏠 Home", use_container_width=True, type="secondary"):
            reset()
            st.switch_page("app.py")
