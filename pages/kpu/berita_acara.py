import streamlit as st
from utils.export import generate_berita_acara


def render_berita_acara():
    st.markdown("## Cetak Berita Acara Pemilu")

    st.info("Generate dokumen berita acara resmi hasil perhitungan suara pemilu BEM.")

    round_num = st.selectbox("Pilih Putaran:", [1, 2], key="ba_round")

    if st.button("Generate Berita Acara", type="primary"):
        try:
            pdf_buf = generate_berita_acara(round_num)
            st.success("Berita Acara berhasil dibuat!")
            st.download_button(
                label="Download Berita Acara PDF",
                data=pdf_buf,
                file_name=f"berita_acara_pemilu_bem_putaran_{round_num}.pdf",
                mime="application/pdf",
                type="primary",
            )
        except Exception as e:
            st.error(f"Gagal generate berita acara: {e}")

    st.markdown("---")
    st.markdown("### Preview Format")
    st.markdown(
        """
        Berita acara akan berisi:
        - Header: Logo & Nama Kampus
        - Judul: BERITA ACARA PEMILU RAYA BEM
        - Tabel hasil perhitungan suara per kandidat
        - Total jumlah pemilih yang sudah voting
        - Keterangan keabsahan
        - Tanda tangan Ketua KPU dan Super Admin
        """
    )
