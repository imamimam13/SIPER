import streamlit as st
from database.db import get_connection


def render_register_candidate():
    st.markdown("## Pendaftaran Calon Presiden / Wakil Presiden BEM")

    conn = get_connection()
    phase = conn.execute(
        "SELECT * FROM election_phases WHERE phase_name='pendaftaran' AND is_active=1"
    ).fetchone()
    my_reg = conn.execute(
        "SELECT * FROM registrations WHERE user_id = ?", (st.session_state.user_id,)
    ).fetchone()
    conn.close()

    if my_reg:
        reg = dict(my_reg)
        status_color = {"pending": "#ff9800", "approved": "#4caf50", "rejected": "#f44336"}
        st.markdown(
            f"""
            <div style='background:white; padding:20px; border-radius:10px; border-left:5px solid {status_color.get(reg["status"], "#999")}; box-shadow:0 2px 6px rgba(0,0,0,0.1);'>
                <h4 style='margin-top:0;'>Anda Sudah Mendaftar</h4>
                <p><b>Posisi:</b> {reg['position'].replace('_',' ').title()}</p>
                <p><b>Status:</b> {reg['status'].upper()}</p>
                <p><b>Tanggal Daftar:</b> {reg['created_at']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if reg["status"] == "rejected":
            st.warning("Pendaftaran Anda ditolak. Silakan daftar kembali.")
            if st.button("Daftar Ulang", type="secondary"):
                conn = get_connection()
                conn.execute("DELETE FROM registrations WHERE id = ?", (reg["id"],))
                conn.commit()
                conn.close()
                st.rerun()
        return

    if not phase:
        st.warning("Fase pendaftaran belum dibuka atau sudah ditutup.")
        return

    st.success(f"Fase pendaftaran aktif (Putaran {phase['round']})")

    with st.form("register_candidate_form"):
        st.subheader("Form Pendaftaran")
        position = st.selectbox("Posisi yang Dituju:", ["presiden", "wakil_presiden"], format_func=lambda x: "Presiden BEM" if x == "presiden" else "Wakil Presiden BEM")
        vision_mission = st.text_area("Visi & Misi *", height=200, placeholder="Tuliskan visi dan misi Anda sebagai calon...\n\nContoh:\nVisi: Mewujudkan BEM yang aspiratif...\nMisi:\n1. Memperkuat forum aspirasi...\n2. Meningkatkan program kerja...")

        st.markdown("### Upload Berkas Pendukung")
        ktm = st.file_uploader("KTM (Kartu Tanda Mahasiswa)", type=["pdf", "jpg", "png"], key="ktm")
        cv = st.file_uploader("CV / Daftar Riwayat Hidup", type=["pdf"], key="cv")
        proposal = st.file_uploader("Proposal Kerja (opsional)", type=["pdf"], key="proposal")

        submitted = st.form_submit_button("Daftar Sekarang", type="primary")

        if submitted:
            if not vision_mission.strip():
                st.error("Visi & Misi wajib diisi.")
            else:
                import os
                from config import DATA_DIR
                os.makedirs(os.path.join(DATA_DIR, "uploads"), exist_ok=True)

                docs = {}
                if ktm:
                    docs["ktm"] = ktm.name
                    with open(os.path.join(DATA_DIR, "uploads", ktm.name), "wb") as f:
                        f.write(ktm.read())
                if cv:
                    docs["cv"] = cv.name
                    with open(os.path.join(DATA_DIR, "uploads", cv.name), "wb") as f:
                        f.write(cv.read())
                if proposal:
                    docs["proposal"] = proposal.name
                    with open(os.path.join(DATA_DIR, "uploads", proposal.name), "wb") as f:
                        f.write(proposal.read())

                import json
                conn = get_connection()
                try:
                    conn.execute(
                        "INSERT INTO registrations (user_id, position, vision_mission, documents_path, status) VALUES (?, ?, ?, ?, 'pending')",
                        (st.session_state.user_id, position, vision_mission, json.dumps(docs) if docs else None),
                    )
                    conn.commit()
                    st.success("Pendaftaran berhasil! Berkas Anda akan diverifikasi oleh KPU.")
                    st.balloons()
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal mendaftar: {e}")
                finally:
                    conn.close()
