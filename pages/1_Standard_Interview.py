import streamlit as st
from gemini_helper import generate_questions, evaluate_answer
from database import save_report
from utils import extract_score, validate_answer
from sidebar import show_sidebar

st.set_page_config(page_title="InterviewAI · Practice", page_icon="🎯",
                   layout="wide", initial_sidebar_state="expanded")

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if not st.session_state.get("logged_in"):
    st.warning("Please sign in first.")
    if st.button("← Back to Login"):
        st.switch_page("app.py")
    st.stop()

for k, v in [("interview_started", False), ("questions", []), ("current_q", 0),
              ("answers", []), ("feedbacks", []), ("interview_done", False),
              ("interview_role", ""), ("interview_type_saved", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

def reset_interview():
    for k in ["interview_started","questions","current_q","answers",
              "feedbacks","interview_done","interview_role","interview_type_saved"]:
        st.session_state[k] = [] if k in ("questions","answers","feedbacks") else \
                               False if k in ("interview_started","interview_done") else \
                               0 if k == "current_q" else ""


# ── SETUP SCREEN ───────────────────────────────────────────────────────────────
if not st.session_state.interview_started and not st.session_state.interview_done:
    show_sidebar("standard")
    if st.button("← Home"):
        st.switch_page("app.py")

    st.markdown("""
    <div style="text-align:center;padding:1.5rem 0 0.5rem">
        <div style="font-size:3rem;margin-bottom:0.5rem">🎯</div>
        <div style="font-family:'Syne',sans-serif;font-size:2rem;font-weight:800;
                    color:#F0F4FF;letter-spacing:-0.02em;">Standard Interview</div>
        <div style="font-family:'Inter',sans-serif;color:#7A8FC4;font-size:0.95rem;margin-top:0.3rem">
            Configure your session and let AI generate realistic questions
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    with st.form("setup_form"):
        st.markdown("**🏷️ Job Role**")
        role = st.text_input("", placeholder="e.g. Python Developer, Data Scientist, Product Manager",
                             label_visibility="collapsed")

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**⚡ Difficulty**")
            difficulty = st.selectbox("", ["Easy", "Medium", "Hard"], label_visibility="collapsed")
        with col2:
            st.markdown("**🗂️ Interview Type**")
            interview_type = st.selectbox("", ["Technical", "HR / Behavioral", "System Design", "Mixed"],
                                          label_visibility="collapsed")

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        start = st.form_submit_button("⚡ Generate Questions", use_container_width=True)

    if start:
        if not role.strip():
            st.error("⚠️ Please enter a job role.")
        else:
            with st.spinner("Generating your personalized questions..."):
                try:
                    questions = generate_questions(role.strip(), difficulty, interview_type)
                    if not questions:
                        st.error("Could not generate questions. Check your API key.")
                    else:
                        st.session_state.questions = questions
                        st.session_state.interview_started = True
                        st.session_state.interview_role = role.strip()
                        st.session_state.interview_type_saved = interview_type
                        st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ── INTERVIEW SCREEN ───────────────────────────────────────────────────────────
elif st.session_state.interview_started and not st.session_state.interview_done:
    show_sidebar("standard")
    questions = st.session_state.questions
    idx = st.session_state.current_q
    total = len(questions)

    # Header bar
    st.markdown(f"""
    <div style="display:flex;align-items:center;justify-content:space-between;
                margin-bottom:1.5rem;padding-bottom:1rem;border-bottom:1px solid #2D3A6B;">
        <div>
            <div style="font-family:'Syne',sans-serif;font-size:1.3rem;font-weight:700;color:#F0F4FF;">
                🎯 {st.session_state.interview_role}
            </div>
            <div style="font-family:'Inter',sans-serif;font-size:0.82rem;color:#7A8FC4;margin-top:2px;">
                {st.session_state.interview_type_saved} Interview
            </div>
        </div>
        <div style="font-family:'JetBrains Mono',monospace;font-size:1rem;
                    color:#4F7EFF;background:#1A2240;padding:0.4rem 0.9rem;
                    border-radius:99px;border:1px solid #2D3A6B;">
            {idx + 1} / {total}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(idx / total)

    # Question card
    st.markdown(f"""
    <div style="background:#1A2240;border:1px solid #2D3A6B;border-left:4px solid #4F7EFF;
                border-radius:14px;padding:1.4rem 1.6rem;margin:1.2rem 0;">
        <div style="font-family:'Inter',sans-serif;font-size:0.75rem;font-weight:600;
                    text-transform:uppercase;letter-spacing:0.1em;color:#4F7EFF;margin-bottom:0.6rem;">
            Question {idx + 1}
        </div>
        <div style="font-family:'Inter',sans-serif;font-size:1.05rem;
                    color:#F0F4FF;line-height:1.6;font-weight:500;">
            {questions[idx]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form(f"answer_form_{idx}"):
        st.markdown("**✍️ Your Answer**")
        user_answer = st.text_area("", height=200,
                                   placeholder="Write your answer here... Be specific and detailed.",
                                   label_visibility="collapsed")
        submit_answer = st.form_submit_button("Submit Answer →", use_container_width=True)

    if submit_answer:
        if not validate_answer(user_answer):
            st.warning("⚠️ Please write a more complete answer (at least 20 characters).")
        else:
            with st.spinner("🤖 Evaluating your answer..."):
                try:
                    feedback = evaluate_answer(questions[idx], user_answer)
                    st.session_state.answers.append(user_answer)
                    st.session_state.feedbacks.append(feedback)
                    if idx + 1 >= total:
                        st.session_state.interview_done = True
                        st.session_state.interview_started = False
                    else:
                        st.session_state.current_q += 1
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")


# ── RESULTS SCREEN ──────────────────────────────────────────────────────────────
elif st.session_state.interview_done:
    show_sidebar("standard")
    feedbacks = st.session_state.feedbacks
    questions = st.session_state.questions
    answers   = st.session_state.answers
    scores    = [extract_score(f) for f in feedbacks]
    total_score = sum(scores)
    max_score   = len(scores) * 10
    pct         = int((total_score / max_score) * 100) if max_score else 0

    if pct >= 80:
        grade, grade_color, grade_icon = "Excellent", "#34D399", "🏆"
    elif pct >= 60:
        grade, grade_color, grade_icon = "Good", "#4F7EFF", "👍"
    else:
        grade, grade_color, grade_icon = "Needs Work", "#F87171", "📚"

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
        <div style="font-family:'Inter',sans-serif;font-size:1rem;
                    color:{grade_color};font-weight:500;">{grade}</div>
        <div style="font-family:'Inter',sans-serif;font-size:0.88rem;
                    color:#7A8FC4;margin-top:0.3rem;">
            {st.session_state.interview_role} · {st.session_state.interview_type_saved}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Score", f"{total_score}/{max_score}")
    c2.metric("Percentage",  f"{pct}%")
    c3.metric("Questions",   len(questions))

    st.divider()
    st.markdown("### 📋 Question-by-Question Breakdown")

    for i, (q, a, f) in enumerate(zip(questions, answers, feedbacks)):
        sc = scores[i]
        bar_color = "#34D399" if sc >= 8 else "#4F7EFF" if sc >= 6 else "#F87171"
        with st.expander(f"Q{i+1}  ·  Score: {sc}/10  —  {q[:70]}..."):
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:0.8rem;margin-bottom:1rem">
                <div style="font-family:'JetBrains Mono',monospace;font-size:1.5rem;
                            font-weight:600;color:{bar_color}">{sc}/10</div>
                <div style="flex:1;background:#0A0F1E;border-radius:99px;height:6px;overflow:hidden">
                    <div style="width:{sc*10}%;background:{bar_color};height:100%;
                                border-radius:99px;transition:width 0.4s"></div>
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
    if not st.session_state.get("report_saved"):
        save_report(st.session_state.username, st.session_state.interview_role,
                    st.session_state.interview_type_saved, total_score, max_score, combined)
        st.session_state.report_saved = True

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Try Again", use_container_width=True):
            reset_interview()
            st.rerun()
    with col2:
        if st.button("🏠 Back to Home", use_container_width=True, type="secondary"):
            reset_interview()
            st.switch_page("app.py")
