import streamlit as st
import bcrypt
import hashlib
from database.db import get_connection
from auth.session import login_user


def get_device_fp():
    user_agent = st.context.user_agent if hasattr(st.context, "user_agent") else "unknown"
    raw = f"{user_agent}"
    return hashlib.sha256(raw.encode()).hexdigest()


def verify_device_login(user_id, new_fingerprint):
    conn = get_connection()
    try:
        user = conn.execute("SELECT device_token FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            return False, "User tidak ditemukan."
        stored = user["device_token"]
        if stored is None:
            conn.execute("UPDATE users SET device_token = ? WHERE id = ?", (new_fingerprint, user_id))
            conn.commit()
            return True, "Device terdaftar."
        if stored == new_fingerprint:
            return True, "Device cocok."
        return False, "Akun ini sudah terdaftar di perangkat lain. Hubungi admin KPU untuk reset device."
    finally:
        conn.close()


def force_logout_device(user_id):
    conn = get_connection()
    conn.execute("UPDATE users SET device_token = NULL WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()


def render_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("Beranda", key="back_landing"):
            st.query_params.clear()
            st.rerun()

    st.markdown(
        """
        <div style='text-align:center; padding: 20px 0;'>
            <h1 style='color:#1a237e; margin-bottom:5px;'>SIPER</h1>
            <h3 style='color:#555; font-weight:normal;'>Sistem Pemilu Raya BEM</h3>
            <p style='color:#888;'>Masuk dengan NIM dan Password</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        nim = st.text_input("NIM", placeholder="Masukkan NIM Anda", max_chars=20)
        password = st.text_input("Password", type="password", placeholder="Masukkan Password")
        submitted = st.form_submit_button("Masuk", use_container_width=True, type="primary")

        if submitted:
            if not nim or not password:
                st.error("NIM dan Password harus diisi.")
                return

            conn = get_connection()
            try:
                user = conn.execute(
                    "SELECT * FROM users WHERE nim = ? AND is_active = 1", (nim,)
                ).fetchone()

                if not user:
                    st.error("NIM atau Password salah.")
                    return

                if not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
                    st.error("NIM atau Password salah.")
                    return

                device_fp = get_device_fp()
                is_valid, msg = verify_device_login(user["id"], device_fp)
                if not is_valid:
                    st.error(msg)
                    return

                if user["first_login"]:
                    login_user(user["id"], user["nim"], user["name"], user["role"], first_login=True)
                else:
                    login_user(user["id"], user["nim"], user["name"], user["role"], first_login=False)
                st.rerun()
            finally:
                conn.close()


def render_change_password():
    st.warning("Anda login untuk pertama kali. Silakan ganti password Anda.")
    user = get_current_user()
    if not user:
        return

    with st.form("change_password_form"):
        new_pass = st.text_input("Password Baru", type="password", max_chars=50)
        confirm_pass = st.text_input("Konfirmasi Password Baru", type="password")
        submitted = st.form_submit_button("Ganti Password", use_container_width=True, type="primary")

        if submitted:
            if not new_pass or not confirm_pass:
                st.error("Semua field harus diisi.")
                return
            if new_pass != confirm_pass:
                st.error("Password tidak cocok.")
                return
            if len(new_pass) < 6:
                st.error("Password minimal 6 karakter.")
                return

            conn = get_connection()
            try:
                hashed = bcrypt.hashpw(new_pass.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                conn.execute(
                    "UPDATE users SET password_hash = ?, first_login = 0 WHERE id = ?",
                    (hashed, user["id"]),
                )
                conn.commit()
                st.session_state.first_login = False
                st.success("Password berhasil diganti!")
                st.rerun()
            finally:
                conn.close()


def get_current_user():
    from auth.session import get_current_user as _get
    return _get()
