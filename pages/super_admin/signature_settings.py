import streamlit as st
from utils.export import get_signatures, save_signatures


def render_signature_settings():
    st.markdown("## Pengaturan Tanda Tangan Berita Acara")

    sigs = get_signatures()

    with st.form("signature_form"):
        st.markdown("### Pihak KPU")
        col1, col2 = st.columns(2)
        with col1:
            kpu_name = st.text_input("Nama Ketua KPU", value=sigs["kpu_name"])
        with col2:
            kpu_title = st.text_input("Jabatan", value=sigs["kpu_title"])

        st.markdown("### Pihak Kampus / Pembina")
        col3, col4 = st.columns(2)
        with col3:
            admin_name = st.text_input("Nama Pembina / Super Admin", value=sigs["admin_name"])
        with col4:
            admin_title = st.text_input("Jabatan", value=sigs["admin_title"])

        submitted = st.form_submit_button("Simpan Pengaturan", type="primary")
        if submitted:
            save_signatures({
                "kpu_name": kpu_name,
                "kpu_title": kpu_title,
                "admin_name": admin_name,
                "admin_title": admin_title,
            })
            st.success("Pengaturan tanda tangan berhasil disimpan!")
            st.rerun()

    st.markdown("---")
    st.markdown("### Preview")
    st.markdown(f"""
    | Pihak | Nama | Jabatan |
    |-------|------|---------|
    | KPU | **{sigs['kpu_name']}** | {sigs['kpu_title']} |
    | Kampus | **{sigs['admin_name']}** | {sigs['admin_title']} |
    """)
