import streamlit as st
from database import get_reports


def show_sidebar(active_page="home"):
    with st.sidebar:

        # ── Brand ────────────────────────────────────────────────────────
        st.markdown("""
        <div class="sb-brand">
            <span style="font-size:1.4rem">🤖</span>
            <span class="sb-brand-name">InterviewAI</span>
        </div>
        """, unsafe_allow_html=True)

        # ── User card ────────────────────────────────────────────────────
        if st.session_state.get("logged_in"):
            uname = st.session_state.username
            initial = uname[0].upper()
            st.markdown(f"""
            <div class="sb-user-card">
                <div class="sb-avatar">{initial}</div>
                <div>
                    <div class="sb-username">{uname}</div>
                    <div class="sb-role-tag">Signed in</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)

        # ── Navigation ───────────────────────────────────────────────────
        if st.session_state.get("logged_in"):
            st.markdown("<div class='sb-section-label'>Navigation</div>",
                        unsafe_allow_html=True)

            nav_items = [
                ("home",     "🏠", "Home",              "app.py"),
                ("standard", "🎯", "Standard Interview", "pages/1_Standard_Interview.py"),
                ("resume",   "📄", "Resume Interview",   "pages/2_Resume_Interview.py"),
                ("reports",  "📊", "My Reports",         "pages/3_Reports.py"),
            ]

            for page_key, icon, label, path in nav_items:
                is_active = active_page == page_key
                if is_active:
                    st.markdown(f"""
                    <div class="sb-nav-item active">
                        <span class="sb-nav-icon">{icon}</span>
                        <span>{label}</span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.page_link(path, label=f"{icon}  {label}")

            st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)

            # ── Quick stats ──────────────────────────────────────────────
            st.markdown("<div class='sb-section-label'>Your Stats</div>",
                        unsafe_allow_html=True)
            try:
                reports = get_reports(st.session_state.username)
                if reports:
                    pcts = [int(r["total_score"] / r["max_score"] * 100)
                            for r in reports if r["max_score"]]
                    avg  = int(sum(pcts) / len(pcts)) if pcts else 0
                    best = max(pcts) if pcts else 0
                    st.markdown(f"""
                    <div style="padding:0 0.5rem">
                        <div style="display:flex;justify-content:space-between;align-items:center;
                                    padding:0.5rem;background:#1A2240;border-radius:10px;margin-bottom:0.4rem;">
                            <span style="font-family:'Inter',sans-serif;font-size:0.8rem;color:#7A8FC4;">Sessions</span>
                            <span style="font-family:'JetBrains Mono',monospace;font-size:0.9rem;color:#4F7EFF;font-weight:600;">{len(reports)}</span>
                        </div>
                        <div style="display:flex;justify-content:space-between;align-items:center;
                                    padding:0.5rem;background:#1A2240;border-radius:10px;margin-bottom:0.4rem;">
                            <span style="font-family:'Inter',sans-serif;font-size:0.8rem;color:#7A8FC4;">Avg Score</span>
                            <span style="font-family:'JetBrains Mono',monospace;font-size:0.9rem;color:#4F7EFF;font-weight:600;">{avg}%</span>
                        </div>
                        <div style="display:flex;justify-content:space-between;align-items:center;
                                    padding:0.5rem;background:#1A2240;border-radius:10px;">
                            <span style="font-family:'Inter',sans-serif;font-size:0.8rem;color:#7A8FC4;">Best Score</span>
                            <span style="font-family:'JetBrains Mono',monospace;font-size:0.9rem;color:#4F7EFF;font-weight:600;">{best}%</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style="padding:0.5rem 1rem;font-family:'Inter',sans-serif;
                                font-size:0.82rem;color:#4A5A8A;">
                        No sessions yet — start your first interview!
                    </div>
                    """, unsafe_allow_html=True)
            except Exception:
                pass

            st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)

            # ── Recent sessions ──────────────────────────────────────────
            try:
                reports = get_reports(st.session_state.username)
                if reports:
                    st.markdown("<div class='sb-section-label'>Recent Sessions</div>",
                                unsafe_allow_html=True)
                    for r in reports[:4]:
                        pct  = int(r["total_score"] / r["max_score"] * 100) if r["max_score"] else 0
                        dot  = "🟢" if pct >= 80 else "🟡" if pct >= 60 else "🔴"
                        date = r["created_at"][:10] if r["created_at"] else ""
                        st.markdown(f"""
                        <div style="padding:0.45rem 1rem;display:flex;align-items:center;
                                    justify-content:space-between;gap:0.5rem;">
                            <div style="overflow:hidden">
                                <div style="font-family:'Inter',sans-serif;font-size:0.8rem;
                                            color:#B8C5E8;white-space:nowrap;overflow:hidden;
                                            text-overflow:ellipsis;max-width:130px;">
                                    {dot} {r['role']}
                                </div>
                                <div style="font-family:'Inter',sans-serif;font-size:0.7rem;color:#4A5A8A;">
                                    {date}
                                </div>
                            </div>
                            <div style="font-family:'JetBrains Mono',monospace;font-size:0.8rem;
                                        color:#4F7EFF;flex-shrink:0;">{pct}%</div>
                        </div>
                        """, unsafe_allow_html=True)
            except Exception:
                pass

            # ── Sign out ─────────────────────────────────────────────────
            st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
            if st.button("Sign Out", key="sb_signout", use_container_width=True, type="secondary"):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.switch_page("app.py")

        else:
            st.markdown("""
            <div style="padding:1rem;font-family:'Inter',sans-serif;
                        font-size:0.88rem;color:#7A8FC4;text-align:center;">
                Sign in to access the interview coach
            </div>
            """, unsafe_allow_html=True)