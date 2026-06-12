import streamlit as st
import pandas as pd
import bcrypt
from database.db import get_connection


def render_import_voters():
    st.markdown("## Import Data Mahasiswa")

    tab1, tab2 = st.tabs(["Upload File", "Data Saat Ini"])

    with tab1:
        st.markdown("Upload file **XLS/XLSX** atau **CSV** dengan kolom: NIM, Nama, Email (opsional)")
        uploaded_file = st.file_uploader("Pilih file", type=["xlsx", "xls", "csv"], key="voter_upload")

        if uploaded_file:
            try:
                if uploaded_file.name.endswith(".csv"):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)

                st.markdown("**Preview Data:**")
                st.dataframe(df.head(10), use_container_width=True)

                cols = df.columns.tolist()
                col_mapping = {}
                st.markdown("### Mapping Kolom")
                col_mapping["nim"] = st.selectbox("Kolom NIM:", cols, index=0)
                col_mapping["name"] = st.selectbox("Kolom Nama:", cols, index=min(1, len(cols) - 1))
                col_mapping["email"] = st.selectbox("Kolom Email (opsional):", ["(Tidak ada)"] + cols, index=0)

                default_pass = st.text_input("Password Default:", value="pass123", key="default_pass")

                if st.button("Import Data", type="primary"):
                    conn = get_connection()
                    imported = 0
                    skipped = 0
                    for _, row in df.iterrows():
                        nim = str(row[col_mapping["nim"]]).strip()
                        name = str(row[col_mapping["name"]]).strip()
                        email = str(row[col_mapping["email"]]).strip() if col_mapping["email"] != "(Tidak ada)" and pd.notna(row.get(col_mapping["email"])) else ""
                        if not nim or not name:
                            skipped += 1
                            continue
                        existing = conn.execute("SELECT id FROM users WHERE nim = ?", (nim,)).fetchone()
                        if existing:
                            skipped += 1
                            continue
                        hashed = bcrypt.hashpw(default_pass.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                        conn.execute(
                            "INSERT INTO users (nim, name, email, password_hash, role, first_login) VALUES (?, ?, ?, ?, 'mahasiswa', 0)",
                            (nim, name, email, hashed),
                        )
                        imported += 1
                    conn.commit()
                    conn.close()
                    st.success(f"Import selesai: {imported} pengguna ditambahkan, {skipped} dilewati.")
                    st.rerun()
            except Exception as e:
                st.error(f"Gagal membaca file: {e}")

    with tab2:
        conn = get_connection()
        voters = conn.execute(
            "SELECT nim, name, email, is_active, device_token IS NOT NULL as has_device FROM users WHERE role='mahasiswa' ORDER BY nim"
        ).fetchall()
        conn.close()

        if voters:
            df = pd.DataFrame([dict(v) for v in voters])
            df.columns = ["NIM", "Nama", "Email", "Aktif", "Device Terdaftar"]
            df["Aktif"] = df["Aktif"].map({1: "Ya", 0: "Tidak"})
            df["Device Terdaftar"] = df["Device Terdaftar"].map({True: "Ya", False: "Belum"})
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"Total: {len(df)} mahasiswa terdaftar")
        else:
            st.info("Belum ada data mahasiswa.")
