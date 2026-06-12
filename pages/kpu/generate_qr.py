import streamlit as st
from database.db import get_connection
from utils.qr_generator import generate_qr_token, generate_qr_base64, get_active_tokens


def render_generate_qr():
    st.markdown("## Generate QR Code Voting")

    st.info("QR Code ini adalah tiket akses voting. Mahasiswa scan QR ini untuk masuk halaman voting.")

    conn = get_connection()
    active_phase = conn.execute(
        "SELECT * FROM election_phases WHERE phase_name='voting' AND is_active=1"
    ).fetchone()
    phases = conn.execute("SELECT * FROM election_phases WHERE phase_name='voting' ORDER BY round").fetchall()
    conn.close()

    tab1, tab2 = st.tabs(["Generate QR Baru", "QR yang Sudah Ada"])

    with tab1:
        if not phases:
            st.warning("Belum ada fase voting yang ditetapkan.")
        else:
            with st.form("gen_qr_form"):
                phase_id = st.selectbox(
                    "Pilih Fase Voting:",
                    [p["id"] for p in phases],
                    format_func=lambda x: next(
                        (f"Putaran {p['round']} ({p['start_date']} s/d {p['end_date']})" for p in phases if p["id"] == x), ""
                    ),
                )
                selected_phase = next((p for p in phases if p["id"] == phase_id), None)
                submitted = st.form_submit_button("Generate QR Code", type="primary")

                if submitted:
                    token = generate_qr_token(selected_phase["round"], phase_id)
                    st.success("QR Code berhasil dibuat!")
                    st.markdown(f"**Token:** `{token}`")
                    qr_b64 = generate_qr_base64(token)
                    st.markdown(
                        f"""
                        <div style='text-align:center; padding:20px; background:white; border-radius:12px; display:inline-block; border:2px solid #1a237e;'>
                            <img src='data:image/png;base64,{qr_b64}' width='300' />
                            <p style='margin-top:10px; color:#333; font-weight:bold;'>Scan untuk Memilih - Putaran {selected_phase['round']}</p>
                            <p style='color:#666; font-size:0.8em;'>Berlaku: {selected_phase['start_date']} s/d {selected_phase['end_date']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    import io, base64
                    from utils.qr_generator import generate_qr_image
                    qr_buf = generate_qr_image(token)
                    st.download_button(
                        label="Download QR Code",
                        data=qr_buf,
                        file_name=f"qr_voting_putaran_{selected_phase['round']}_{token}.png",
                        mime="image/png",
                    )

    with tab2:
        tokens = get_active_tokens()
        if not tokens:
            st.info("Belum ada QR code yang dibuat.")
        else:
            for t in tokens:
                with st.expander(f"QR Token: `{t['token']}` | Putaran {t['round']} | {'AKTIF' if t['is_active'] else 'Nonaktif'}"):
                    st.markdown(f"**Token:** `{t['token']}`")
                    st.markdown(f"**Putaran:** {t['round']}")
                    st.markdown(f"**Dibuat:** {t['created_at']}")
                    if t.get("expires_at"):
                        st.markdown(f"**Kadaluarsa:** {t['expires_at']}")

                    qr_b64 = generate_qr_base64(t["token"])
                    st.markdown(
                        f"<div style='text-align:center;'><img src='data:image/png;base64,{qr_b64}' width='250' /></div>",
                        unsafe_allow_html=True,
                    )

                    if st.button("Nonaktifkan", key=f"deactivate_{t['id']}", type="secondary"):
                        conn = get_connection()
                        conn.execute("UPDATE qr_tokens SET is_active = 0 WHERE id = ?", (t["id"],))
                        conn.commit()
                        conn.close()
                        st.success("QR Token dinonaktifkan.")
                        st.rerun()
