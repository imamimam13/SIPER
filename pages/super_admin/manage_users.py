import streamlit as st
import bcrypt
from database.db import get_connection


def render_manage_users():
    st.markdown("## Manajemen Pengguna")

    tab1, tab2 = st.tabs(["Daftar Pengguna", "Tambah Pengguna"])

    with tab1:
        conn = get_connection()
        users = conn.execute(
            "SELECT id, nim, name, email, role, is_active, created_at FROM users ORDER BY role, name"
        ).fetchall()
        conn.close()

        import pandas as pd
        if users:
            df = pd.DataFrame([dict(u) for u in users])
            df.columns = ["ID", "NIM", "Nama", "Email", "Role", "Aktif", "Dibuat"]
            df["Role"] = df["Role"].map({"super_admin": "Super Admin", "kpu": "KPU", "mahasiswa": "Mahasiswa"})
            df["Aktif"] = df["Aktif"].map({1: "Ya", 0: "Tidak"})
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("### Reset Device Pengguna")
            reset_nim = st.selectbox("Pilih NIM untuk reset device:", df["NIM"].tolist(), key="reset_dev")
            if st.button("Reset Device", type="secondary"):
                conn = get_connection()
                conn.execute("UPDATE users SET device_token = NULL WHERE nim = ?", (reset_nim,))
                conn.commit()
                conn.close()
                st.success(f"Device untuk NIM {reset_nim} berhasil di-reset.")
                st.rerun()
        else:
            st.info("Belum ada data pengguna.")

    with tab2:
        with st.form("add_user_form"):
            st.subheader("Tambah Pengguna Baru")
            col1, col2 = st.columns(2)
            with col1:
                new_nim = st.text_input("NIM *", max_chars=20)
                new_name = st.text_input("Nama Lengkap *")
                new_email = st.text_input("Email")
            with col2:
                new_role = st.selectbox("Role *", ["mahasiswa", "kpu", "super_admin"])
                new_pass = st.text_input("Password Default *", type="password")
                confirm_pass = st.text_input("Konfirmasi Password *", type="password")

            submitted = st.form_submit_button("Tambah Pengguna", type="primary")
            if submitted:
                if not new_nim or not new_name or not new_pass:
                    st.error("NIM, Nama, dan Password wajib diisi.")
                elif new_pass != confirm_pass:
                    st.error("Password tidak cocok.")
                else:
                    conn = get_connection()
                    try:
                        hashed = bcrypt.hashpw(new_pass.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                        conn.execute(
                            "INSERT INTO users (nim, name, email, password_hash, role, first_login) VALUES (?, ?, ?, ?, ?, 0)",
                            (new_nim, new_name, new_email, hashed, new_role),
                        )
                        conn.commit()
                        st.success(f"Pengguna {new_name} berhasil ditambahkan!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menambahkan pengguna: {e}")
                    finally:
                        conn.close()
