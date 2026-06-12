import streamlit as st
from database.db import get_connection
from utils.countdown import get_countdown


def render_dashboard():
    user = st.session_state
    st.markdown(f"## Halo, {user.name}! 👋")

    conn = get_connection()
    my_reg = conn.execute(
        "SELECT * FROM registrations WHERE user_id = ?", (user.user_id,)
    ).fetchone()
    my_vote = conn.execute(
        "SELECT DISTINCT round, MIN(created_at) as voted_at FROM votes WHERE voter_id = ? GROUP BY round",
        (user.user_id,),
    ).fetchall()

    active_phase = conn.execute(
        "SELECT phase_name, round, start_date, end_date FROM election_phases WHERE is_active=1"
    ).fetchone()
    conn.close()

    countdown = get_countdown()

    col1, col2, col2 = st.columns(3)
    col1.metric("Status Akun", "Aktif")
    col2.metric("Sudah Vote", "Ya" if my_vote else "Belum")

    if active_phase:
        st.info(f"**Fase Aktif:** {active_phase['phase_name'].title()} | Putaran {active_phase['round']}")

    if countdown and countdown["status"] == "countdown":
        st.markdown(
            f"""
            <div style='background:#e8eaf6; padding:15px; border-radius:10px; text-align:center; margin:15px 0;'>
                <p style='color:#1a237e; font-weight:bold; margin-bottom:5px;'>Hitung Mundur ke Hari Voting</p>
                <p style='color:#283593; font-size:1.8em; font-weight:bold; margin:0;'>{countdown['message']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    if my_reg:
        reg = dict(my_reg)
        status_color = {"pending": "🟡", "approved": "🟢", "rejected": "🔴"}
        st.markdown(
            f"""
            <div style='background:white; padding:15px; border-radius:10px; border-left:4px solid {"#ff9800" if reg["status"]=="pending" else "#4caf50" if reg["status"]=="approved" else "#f44336"}; box-shadow:0 2px 6px rgba(0,0,0,0.1);'>
                <p style='font-weight:bold;'>Status Pendaftaran Calon</p>
                <p>{status_color.get(reg["status"], "")} Posisi: <b>{reg['position'].replace('_',' ').title()}</b> | Status: <b>{reg['status'].upper()}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown("Anda belum mendaftar sebagai calon.")

    if my_vote:
        st.markdown("### Riwayat Voting")
        for v in my_vote:
            v = dict(v)
            st.markdown(
                f"""
                <div style='background:#e8f5e9; padding:10px 15px; border-radius:8px; margin-bottom:8px; border-left:4px solid #2e7d32;'>
                    ✅ Putaran {v['round']}: Sudah menggunakan hak pilih pada {v['voted_at']}
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.markdown("### Voting")
        st.info("Anda belum melakukan voting. Hubungi KPU untuk mendapatkan QR Code akses voting.")
