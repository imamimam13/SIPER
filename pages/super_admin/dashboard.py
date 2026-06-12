import streamlit as st
from database.db import get_connection


def render_dashboard():
    st.markdown("## Dashboard Super Admin")

    conn = get_connection()
    total_users = conn.execute("SELECT COUNT(*) as c FROM users WHERE role='mahasiswa'").fetchone()["c"]
    total_candidates = conn.execute("SELECT COUNT(*) as c FROM candidates WHERE position='presiden' AND round=1").fetchone()["c"]
    total_votes = conn.execute("SELECT COUNT(DISTINCT voter_id) as c FROM votes WHERE round=1").fetchone()["c"]
    total_voters_eligible = conn.execute("SELECT COUNT(*) as c FROM users WHERE role='mahasiswa' AND is_active=1").fetchone()["c"]
    total_voters_voted = conn.execute("SELECT COUNT(*) as c FROM votes WHERE round=1").fetchone()["c"]

    pending_reg = conn.execute("SELECT COUNT(*) as c FROM registrations WHERE status='pending'").fetchone()["c"]
    approved_reg = conn.execute("SELECT COUNT(*) as c FROM registrations WHERE status='approved'").fetchone()["c"]

    active_phase = conn.execute(
        "SELECT phase_name, round, start_date, end_date FROM election_phases WHERE is_active=1 ORDER BY id DESC LIMIT 1"
    ).fetchone()
    conn.close()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Mahasiswa", total_users)
    col2.metric("Kandidat Presiden", total_candidates)
    col3.metric("Sudah Vote", total_voters_voted)
    col4.metric("Partisipasi", f"{(total_voters_voted / total_users * 100) if total_users > 0 else 0:.1f}%")

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Pendaftar Disetujui", approved_reg)
        st.metric("Pendaftar Pending", pending_reg)
    with c2:
        if active_phase:
            st.info(f"**Fase Aktif:** {active_phase['phase_name'].title()} (Putaran {active_phase['round']})")
            st.caption(f"Periode: {active_phase['start_date']} s/d {active_phase['end_date']}")
        else:
            st.warning("Tidak ada fase aktif.")

    st.markdown("---")
    st.markdown("### Hasil Suara Per Kandidat (Putaran 1)")
    conn = get_connection()
    results = conn.execute(
        """SELECT cp.full_name, cp.faculty, c.total_votes, c.position
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.round = 1 AND c.position = 'presiden'
           ORDER BY c.total_votes DESC"""
    ).fetchall()
    conn.close()

    if results:
        import pandas as pd
        df = pd.DataFrame([dict(r) for r in results])
        df.columns = ["Nama", "Fakultas", "Total Suara", "Posisi"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data hasil.")
