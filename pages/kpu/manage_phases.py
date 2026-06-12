import streamlit as st
from database.db import get_connection


def render_manage_phases():
    st.markdown("## Kelola Fase Pemilu")

    conn = get_connection()
    phases = conn.execute("SELECT * FROM election_phases ORDER BY round, id").fetchall()
    conn.close()

    st.markdown("### Fase Pemilu Saat Ini")
    if phases:
        import pandas as pd
        df = pd.DataFrame([dict(p) for p in phases])
        df["is_active"] = df["is_active"].map({1: "AKTIF", 0: "Nonaktif"})
        df.columns = ["ID", "Nama Fase", "Mulai", "Selesai", "Status", "Putaran"]
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada fase yang ditetapkan.")

    st.markdown("---")
    st.markdown("### Atur Fase Pemilu")

    with st.form("phase_form"):
        col1, col2 = st.columns(2)
        with col1:
            phase_name = st.selectbox("Nama Fase:", ["pendaftaran", "verifikasi", "kampanye", "voting"])
            phase_round = st.number_input("Putaran:", min_value=1, max_value=2, value=1)
        with col2:
            start_date = st.date_input("Tanggal Mulai:")
            end_date = st.date_input("Tanggal Selesai:")

        set_active = st.checkbox("Set sebagai fase aktif")

        submitted = st.form_submit_button("Simpan Fase", type="primary")
        if submitted:
            if end_date < start_date:
                st.error("Tanggal selesai tidak boleh sebelum tanggal mulai.")
            else:
                conn = get_connection()
                try:
                    if set_active:
                        conn.execute("UPDATE election_phases SET is_active = 0")
                    conn.execute(
                        "INSERT INTO election_phases (phase_name, start_date, end_date, is_active, round) VALUES (?, ?, ?, ?, ?)",
                        (phase_name, str(start_date), str(end_date), 1 if set_active else 0, phase_round),
                    )
                    conn.commit()
                    st.success(f"Fase {phase_name} berhasil ditambahkan!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal: {e}")
                finally:
                    conn.close()

    st.markdown("---")
    st.markdown("### Toggle Fase Aktif")
    conn = get_connection()
    all_phases = conn.execute("SELECT * FROM election_phases ORDER BY round, id").fetchall()
    conn.close()

    if all_phases:
        selected_id = st.selectbox(
            "Pilih fase untuk diaktifkan:",
            [p["id"] for p in all_phases],
            format_func=lambda x: next((f"{p['phase_name']} (Putaran {p['round']})" for p in all_phases if p["id"] == x), ""),
        )
        if st.button("Aktifkan Fase Ini", type="secondary"):
            conn = get_connection()
            conn.execute("UPDATE election_phases SET is_active = 0")
            conn.execute("UPDATE election_phases SET is_active = 1 WHERE id = ?", (selected_id,))
            conn.commit()
            conn.close()
            st.success("Fase berhasil diaktifkan!")
            st.rerun()
