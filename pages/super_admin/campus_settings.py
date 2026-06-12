import streamlit as st
from database.db import get_connection


def get_campus():
    conn = get_connection()
    row = conn.execute("SELECT * FROM campus_config WHERE id = 1").fetchone()
    conn.close()
    return dict(row) if row else None


def update_campus(name, lat, lng, radius):
    conn = get_connection()
    existing = conn.execute("SELECT id FROM campus_config WHERE id = 1").fetchone()
    if existing:
        conn.execute(
            "UPDATE campus_config SET campus_name=?, latitude=?, longitude=?, radius_meters=? WHERE id=1",
            (name, lat, lng, radius),
        )
    else:
        conn.execute(
            "INSERT INTO campus_config (id, campus_name, latitude, longitude, radius_meters) VALUES (1, ?, ?, ?, ?)",
            (name, lat, lng, radius),
        )
    conn.commit()
    conn.close()


def render_campus_settings():
    st.markdown("## Pengaturan Lokasi Kampus")

    campus = get_campus()
    if not campus:
        st.warning("Belum ada konfigurasi kampus.")
        return

    st.info(
        f"Lokasi saat ini: **{campus['campus_name']}** | "
        f"Koordinat: `{campus['latitude']}, {campus['longitude']}` | "
        f"Radius: **{campus['radius_meters']}m**"
    )

    st.markdown("---")

    with st.form("campus_form"):
        name = st.text_input("Nama Kampus", value=campus["campus_name"])

        st.markdown("### Koordinat Lokasi Kampus")
        st.caption("Dapatkan koordinat dari Google Maps: klik kanan pada lokasi → 'What's here?' → copy koordinat")

        col1, col2 = st.columns(2)
        with col1:
            latitude = st.number_input(
                "Latitude (- derajat, contoh: -6.200000)",
                value=float(campus["latitude"]),
                format="%.6f",
                step=0.000001,
            )
        with col2:
            longitude = st.number_input(
                "Longitude (+ derajat, contoh: 106.816666)",
                value=float(campus["longitude"]),
                format="%.6f",
                step=0.000001,
            )

        radius = st.number_input(
            "Radius Area Voting (meter)",
            value=int(campus["radius_meters"]),
            min_value=50,
            max_value=5000,
            step=50,
            help="Jarak maksimal dari titik kampus yang diizinkan untuk voting",
        )

        st.markdown("### Preview Lokasi")
        st.map(data={"lat": [latitude], "lon": [longitude]}, zoom=15)

        submitted = st.form_submit_button("Simpan Pengaturan", type="primary")
        if submitted:
            if not name.strip():
                st.error("Nama kampus wajib diisi.")
            else:
                update_campus(name.strip(), latitude, longitude, int(radius))
                st.success("Pengaturan lokasi kampus berhasil disimpan!")
                st.rerun()

    st.markdown("---")
    st.markdown("### Cara Mendapatkan Koordinat")
    st.markdown("""
    1. Buka **Google Maps** (maps.google.com)
    2. Cari lokasi kampus Anda
    3. **Klik kanan** pada titik tengah kampus
    4. Pilih **"What's here?"**
    5. **Copy** koordinat yang muncul di kolom pencarian (format: -6.xxxxx, 106.xxxxx)
    6. Paste ke form di atas

    **Tips Radius:**
    - 200m: Sangat ketat (hanya gedung utama)
    - 500m: Normal (area kampus utama)
    - 1000m: Longgar (kampus + sekitarnya)
    """)
