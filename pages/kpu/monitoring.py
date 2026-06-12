import streamlit as st
import pandas as pd
from database.db import get_connection


def render_monitoring():
    st.markdown("## Monitoring Voting Real-Time")

    round_num = st.selectbox("Putaran:", [1, 2], key="monitor_round")

    conn = get_connection()
    total_voters = conn.execute("SELECT COUNT(*) as c FROM users WHERE role='mahasiswa' AND is_active=1").fetchone()["c"]
    total_voted = conn.execute("SELECT COUNT(DISTINCT voter_id) as c FROM votes WHERE round=?", (round_num,)).fetchone()["c"]

    results = conn.execute(
        """SELECT cp.full_name, cp.nim, c.total_votes, c.position
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.round = ?
           ORDER BY c.position, c.total_votes DESC""",
        (round_num,),
    ).fetchall()
    conn.close()

    progress = (total_voted / total_voters * 100) if total_voters > 0 else 0

    st.markdown("### Partisipasi Voting")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Pemilih", total_voters)
    col2.metric("Sudah Vote", total_voted)
    col3.metric("Partisipasi", f"{progress:.1f}%")
    st.progress(progress / 100)

    if results:
        presiden = [dict(r) for r in results if r["position"] == "presiden"]
        wakil = [dict(r) for r in results if r["position"] == "wakil_presiden"]

        if presiden:
            st.markdown("### Perolehan Suara - Calon Presiden")
            df_p = pd.DataFrame(presiden)
            df_p.columns = ["Nama", "NIM", "Total Suara", "Posisi"]
            st.dataframe(df_p[["Nama", "NIM", "Total Suara"]], use_container_width=True, hide_index=True)

            names = [r["full_name"] or f"NIM {r['nim']}" for r in presiden]
            votes = [r["total_votes"] for r in presiden]
            st.bar_chart(pd.DataFrame({"Kandidat": names, "Suara": votes}).set_index("Kandidat"))

        if wakil:
            st.markdown("### Perolehan Suara - Calon Wakil Presiden")
            df_w = pd.DataFrame(wakil)
            df_w.columns = ["Nama", "NIM", "Total Suara", "Posisi"]
            st.dataframe(df_w[["Nama", "NIM", "Total Suara"]], use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Log Voting Terakhir")
    st.caption("Hanya menampilkan siapa yang sudah memberikan suara (rahasia pemilih terjaga)")

    conn = get_connection()
    recent = conn.execute(
        """SELECT DISTINCT v.voter_id, u.nim, u.name, v.round, v.created_at
           FROM votes v
           JOIN users u ON v.voter_id = u.id
           WHERE v.round = ?
           ORDER BY v.created_at DESC LIMIT 20""",
        (round_num,),
    ).fetchall()
    conn.close()

    if recent:
        log_data = []
        for r in recent:
            r = dict(r)
            log_data.append({
                "Waktu": r["created_at"],
                "NIM": r["nim"],
                "Nama": r["name"],
                "Status": "✅ Sudah Memilih",
            })
        df = pd.DataFrame(log_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada yang melakukan voting.")
