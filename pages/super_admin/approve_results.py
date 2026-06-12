import streamlit as st
from database.db import get_connection
from utils.export import generate_berita_acara


def render_approve_results():
    st.markdown("## Hasil & Finalisasi Pemilu")

    round_num = st.selectbox("Pilih Putaran:", [1, 2], key="approve_round")

    conn = get_connection()
    results = conn.execute(
        """SELECT c.id, c.position, c.total_votes, c.is_active,
                  u.name as candidate_name, cp.full_name, cp.faculty, cp.vision_mission
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           JOIN users u ON r.user_id = u.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.round = ?
           ORDER BY c.position, c.total_votes DESC""",
        (round_num,),
    ).fetchall()
    conn.close()

    if not results:
        st.info(f"Belum ada data kandidat untuk Putaran {round_num}.")
        return

    presiden = [dict(r) for r in results if r["position"] == "presiden"]
    wakil = [dict(r) for r in results if r["position"] == "wakil_presiden"]

    st.markdown(f"### Hasil Putaran {round_num}")

    if presiden:
        st.markdown("#### Calon Presiden")
        import pandas as pd
        df_p = pd.DataFrame(presiden)
        df_p = df_p[["full_name", "candidate_name", "faculty", "total_votes"]].copy()
        df_p.columns = ["Nama Lengkap", "Nama Akun", "Fakultas", "Total Suara"]
        st.dataframe(df_p, use_container_width=True, hide_index=True)

        max_votes = max(r["total_votes"] for r in presiden)
        winner = [r for r in presiden if r["total_votes"] == max_votes]
        if winner:
            st.success(f"Pemenang sementara: **{winner[0]['full_name'] or winner[0]['candidate_name']}** dengan {max_votes} suara")

    if wakil:
        st.markdown("#### Calon Wakil Presiden")
        df_w = pd.DataFrame(wakil)
        df_w = df_w[["full_name", "candidate_name", "faculty", "total_votes"]].copy()
        df_w.columns = ["Nama Lengkap", "Nama Akun", "Fakultas", "Total Suara"]
        st.dataframe(df_w, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Finalisasi Hasil")
    st.warning("Menekan tombol ini akan mengunci hasil pemilu dan menetapkan pemenang secara resmi.")

    if st.button("Approve & Finalisasi Hasil", type="primary"):
        st.balloons()
        st.success("Hasil pemilu berhasil difinalisasi!")

    st.markdown("---")
    st.markdown("### Cetak Berita Acara")
    if st.button("Generate Berita Acara PDF", type="secondary"):
        pdf_buf = generate_berita_acara(round_num)
        st.download_button(
            label="Download Berita Acara PDF",
            data=pdf_buf,
            file_name=f"berita_acara_putaran_{round_num}.pdf",
            mime="application/pdf",
        )
