import streamlit as st
from database.mockup_data import reset_all_data, seed_all_mockup, reset_and_seed


def render_reset_data():
    st.markdown("## Reset Data Mockup")
    st.warning("Halaman ini hanya untuk keperluan testing. Gunakan dengan hati-hati!")

    tab1, tab2, tab3 = st.tabs(["Reset & Seed Ulang", "Reset Votes Saja", "Reset Kandidat Saja"])

    with tab1:
        st.markdown("### Reset Semua Data & Seed Ulang")
        st.info("Semua data akan dihapus dan diganti dengan data mockup awal.")
        st.code(
            """Apa yang akan di-reset:
- Semua users (15 akun mockup)
- Semua pendaftaran & kandidat
- Semua votes
- Semua QR tokens
- Semua info kampanye
- Semua fase pemilu
- Konfigurasi kampus""",
            language=None,
        )

        confirm1 = st.text_input("Ketik RESET untuk konfirmasi:", key="confirm_reset_all")
        if st.button("Reset & Seed Ulang", type="primary", key="btn_reset_all"):
            if confirm1.strip().upper() == "RESET":
                try:
                    reset_and_seed()
                    st.success("Semua data berhasil di-reset dan di-seed ulang!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal reset: {e}")
            else:
                st.error("Ketik RESET untuk melanjutkan.")

    with tab2:
        st.markdown("### Reset Votes Saja")
        st.info("Hapus semua data voting, data lain tetap aman.")
        confirm2 = st.text_input("Ketik RESET untuk konfirmasi:", key="confirm_reset_votes")
        if st.button("Reset Votes", type="secondary", key="btn_reset_votes"):
            if confirm2.strip().upper() == "RESET":
                try:
                    from database.db import get_connection
                    conn = get_connection()
                    conn.execute("DELETE FROM votes")
                    conn.execute("UPDATE candidates SET total_votes = 0")
                    conn.commit()
                    conn.close()
                    st.success("Semua votes berhasil di-reset!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal reset votes: {e}")
            else:
                st.error("Ketik RESET untuk melanjutkan.")

    with tab3:
        st.markdown("### Reset Kandidat Saja")
        st.info("Hapus semua data kandidat, pendaftaran, dan profil kandidat.")
        confirm3 = st.text_input("Ketik RESET untuk konfirmasi:", key="confirm_reset_cands")
        if st.button("Reset Kandidat", type="secondary", key="btn_reset_cands"):
            if confirm3.strip().upper() == "RESET":
                try:
                    from database.db import get_connection
                    conn = get_connection()
                    conn.execute("DELETE FROM candidate_profiles")
                    conn.execute("DELETE FROM candidates")
                    conn.execute("DELETE FROM registrations")
                    conn.commit()
                    conn.close()
                    st.success("Semua data kandidat berhasil di-reset!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal reset kandidat: {e}")
            else:
                st.error("Ketik RESET untuk melanjutkan.")

    st.markdown("---")
    st.markdown("### Status Data Saat Ini")
    from database.db import get_connection
    conn = get_connection()
    stats = {
        "Users": conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"],
        "Registrations": conn.execute("SELECT COUNT(*) as c FROM registrations").fetchone()["c"],
        "Candidates": conn.execute("SELECT COUNT(*) as c FROM candidates").fetchone()["c"],
        "Votes": conn.execute("SELECT COUNT(*) as c FROM votes").fetchone()["c"],
        "QR Tokens": conn.execute("SELECT COUNT(*) as c FROM qr_tokens").fetchone()["c"],
        "Election Phases": conn.execute("SELECT COUNT(*) as c FROM election_phases").fetchone()["c"],
        "Campaign Info": conn.execute("SELECT COUNT(*) as c FROM campaign_info").fetchone()["c"],
    }
    conn.close()

    import pandas as pd
    df = pd.DataFrame(list(stats.items()), columns=["Tabel", "Jumlah Record"])
    st.dataframe(df, use_container_width=True, hide_index=True)
