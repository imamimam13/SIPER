import streamlit as st
from database.db import get_connection


def render_dashboard():
    st.markdown("## Dashboard KPU")

    conn = get_connection()
    total_voters = conn.execute("SELECT COUNT(*) as c FROM users WHERE role='mahasiswa'").fetchone()["c"]
    total_voted = conn.execute("SELECT COUNT(DISTINCT voter_id) as c FROM votes WHERE round=1").fetchone()["c"]
    total_candidates = conn.execute("SELECT COUNT(*) as c FROM candidates WHERE round=1").fetchone()["c"]
    pending_reg = conn.execute("SELECT COUNT(*) as c FROM registrations WHERE status='pending'").fetchone()["c"]

    active_phase = conn.execute(
        "SELECT phase_name, round, start_date, end_date FROM election_phases WHERE is_active=1 ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Pemilih", total_voters)
    col2.metric("Sudah Vote", total_voted)
    col3.metric("Kandidat", total_candidates)
    col4.metric("Pendaftar Pending", pending_reg)

    st.markdown("---")
    if active_phase:
        st.info(f"**Fase Aktif:** {active_phase['phase_name'].title()} | Putaran {active_phase['round']}")
        st.caption(f"Periode: {active_phase['start_date']} s/d {active_phase['end_date']}")
    else:
        st.warning("Tidak ada fase aktif.")

    progress = (total_voted / total_voters * 100) if total_voters > 0 else 0
    st.markdown("### Progres Voting Putaran 1")
    st.progress(progress / 100)
    st.caption(f"{total_voted} dari {total_voters} pemilih ({progress:.1f}%)")
