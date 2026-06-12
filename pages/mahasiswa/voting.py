import streamlit as st
import hashlib
import json
from database.db import get_connection
from utils.geo import is_within_campus
from utils.qr_generator import validate_qr_token
from streamlit_js_eval import streamlit_js_eval


def get_device_fp():
    user_agent = st.context.user_agent if hasattr(st.context, "user_agent") else "unknown"
    raw = f"{user_agent}"
    return hashlib.sha256(raw.encode()).hexdigest()


def render_voting():
    st.markdown("## Halaman Voting Pemilu BEM")

    if "voted_round_1" not in st.session_state:
        st.session_state.voted_round_1 = False

    qr_token = st.query_params.get("token", "")

    if not qr_token:
        st.warning("Akses voting harus melalui QR Code. Silakan scan QR Code di lokasi pemungutan suara.")
        st.markdown(
            """
            <div style='text-align:center; padding:40px; background:#f5f5f5; border-radius:12px; margin-top:20px;'>
                <p style='font-size:1.2em; color:#666;'>Hubungi KPU untuk mendapatkan akses voting.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    valid, token_data = validate_qr_token(qr_token)
    if not valid:
        st.error(token_data)
        return

    st.success(f"QR Code Valid! | Putaran {token_data['round']}")

    conn = get_connection()
    active_phase = conn.execute(
        "SELECT * FROM election_phases WHERE phase_name='voting' AND is_active=1"
    ).fetchone()
    user_id = st.session_state.user_id

    already_voted = conn.execute(
        "SELECT id FROM votes WHERE voter_id=? AND round=?", (user_id, token_data["round"])
    ).fetchone()
    conn.close()

    if already_voted:
        st.success("Anda sudah melakukan voting di putaran ini. Terima kasih!")
        return

    if not active_phase:
        st.warning("Fase voting belum aktif.")
        return

    st.markdown("---")
    st.markdown("### Lokasi Anda")
    st.info("Pastikan Anda berada di dalam area kampus untuk bisa melakukan voting.")

    loc_js = """
    new Promise((resolve) => {
        if (!navigator.geolocation) {
            resolve(JSON.stringify({error: 'Geolocation tidak didukung browser ini.'}));
            return;
        }
        navigator.geolocation.getCurrentPosition(
            (pos) => resolve(JSON.stringify({lat: pos.coords.latitude, lng: pos.coords.longitude, accuracy: pos.coords.accuracy})),
            (err) => {
                var msg = 'Gagal mendapatkan lokasi.';
                if (err.code === 1) msg = 'Izin lokasi ditolak. Aktifkan lokasi di browser.';
                else if (err.code === 2) msg = 'Informasi lokasi tidak tersedia.';
                else if (err.code === 3) msg = 'Permintaan lokasi timeout.';
                resolve(JSON.stringify({error: msg}));
            },
            {enableHighAccuracy: true, timeout: 15000, maximumAge: 0}
        );
    })
    """

    loc_result = streamlit_js_eval(loc_js, key="get_location", want_output=True)

    latitude = None
    longitude = None
    location_error = None

    if loc_result:
        try:
            loc_data = json.loads(loc_result) if isinstance(loc_result, str) else loc_result
            if isinstance(loc_data, dict):
                if "error" in loc_data:
                    location_error = loc_data["error"]
                else:
                    latitude = loc_data.get("lat")
                    longitude = loc_data.get("lng")
            else:
                location_error = "Format data lokasi tidak valid."
        except Exception:
            location_error = "Gagal memproses data lokasi."

    if location_error:
        st.error(f"Lokasi: {location_error}")
        st.warning("Anda harus mengizinkan akses lokasi untuk melakukan voting.")
        st.stop()
    elif latitude and longitude:
        within, distance, radius = is_within_campus(latitude, longitude)
        if not within:
            st.error(
                f"ANDA BERADA DI LUAR AREA KAMPUS! "
                f"Jarak Anda: {distance:.0f}m dari kampus. "
                f"Radius yang diizinkan: {radius}m. "
                f"Voting DITOLAK."
            )
            st.stop()
        else:
            st.success(f"Lokasi terdeteksi: {latitude:.6f}, {longitude:.6f} | Jarak dari kampus: {distance:.0f}m (dalam radius {radius}m)")
    else:
        st.info("Mendeteksi lokasi Anda...")

    st.markdown("---")
    st.markdown("### Pilih Kandidat")

    conn = get_connection()
    candidates = conn.execute(
        """SELECT c.id, c.position, c.total_votes,
                  cp.full_name, cp.nim, cp.faculty, cp.photo_path, cp.vision_mission,
                  cp.social_instagram
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.round = ? AND c.is_active = 1
           ORDER BY c.position, c.total_votes DESC""",
        (token_data["round"],),
    ).fetchall()
    conn.close()

    if not candidates:
        st.info("Belum ada kandidat untuk putaran ini.")
        return

    presiden = [dict(c) for c in candidates if c["position"] == "presiden"]
    wakil = [dict(c) for c in candidates if c["position"] == "wakil_presiden"]

    selected_presiden = None
    selected_wakil = None

    if presiden:
        st.markdown("#### Pilih Calon Presiden")
        cols = st.columns(min(len(presiden), 3))
        for i, c in enumerate(presiden):
            with cols[i % 3]:
                photo_html = f"<div style='background:#e8eaf6; width:100%; height:150px; border-radius:10px; display:flex; align-items:center; justify-content:center;'><span style='font-size:3em;'>👤</span></div>"
                st.markdown(
                    f"""
                    <div style='background:white; padding:15px; border-radius:10px; box-shadow:0 2px 6px rgba(0,0,0,0.08); text-align:center; border-top:3px solid #1a237e; margin-bottom:10px;'>
                        {photo_html}
                        <p style='font-weight:bold; color:#1a237e; margin:8px 0 2px;'>{c['full_name'] or 'Belum ada nama'}</p>
                        <p style='color:#666; font-size:0.8em; margin:0;'>{c['faculty'] or ''}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        selected_presiden = st.radio(
            "Pilih Calon Presiden:",
            [c["id"] for c in presiden],
            format_func=lambda x: next((c["full_name"] or f"Kandidat {c['id']}" for c in presiden if c["id"] == x), ""),
            key="vote_presiden",
        )

    if wakil:
        st.markdown("#### Pilih Calon Wakil Presiden")
        cols = st.columns(min(len(wakil), 3))
        for i, c in enumerate(wakil):
            with cols[i % 3]:
                photo_html = f"<div style='background:#e8eaf6; width:100%; height:150px; border-radius:10px; display:flex; align-items:center; justify-content:center;'><span style='font-size:3em;'>👤</span></div>"
                st.markdown(
                    f"""
                    <div style='background:white; padding:15px; border-radius:10px; box-shadow:0 2px 6px rgba(0,0,0,0.08); text-align:center; border-top:3px solid #283593; margin-bottom:10px;'>
                        {photo_html}
                        <p style='font-weight:bold; color:#283593; margin:8px 0 2px;'>{c['full_name'] or 'Belum ada nama'}</p>
                        <p style='color:#666; font-size:0.8em; margin:0;'>{c['faculty'] or ''}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        selected_wakil = st.radio(
            "Pilih Calon Wakil Presiden:",
            [c["id"] for c in wakil],
            format_func=lambda x: next((c["full_name"] or f"Kandidat {c['id']}" for c in wakil if c["id"] == x), ""),
            key="vote_wakil",
        )

    st.markdown("---")

    if selected_presiden and selected_wakil:
        st.markdown(
            """
            <div style='background:#fff3e0; padding:15px; border-radius:10px; border-left:4px solid #ff9800; margin-bottom:15px;'>
                <p style='font-weight:bold; margin-bottom:5px;'>Konfirmasi Pilihan Anda</p>
                <p style='margin:0; color:#666;'>Pastikan pilihan Anda sudah benar. Setelah disubmit, Anda tidak dapat mengubah pilihan.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    device_fp = get_device_fp()

    if st.button("SUBMIT VOTE", type="primary", use_container_width=True):
        if not selected_presiden or not selected_wakil:
            st.error("Anda harus memilih Calon Presiden DAN Calon Wakil Presiden.")
            return

        conn = get_connection()
        try:
            already = conn.execute(
                "SELECT id FROM votes WHERE voter_id=? AND round=?", (user_id, token_data["round"])
            ).fetchone()
            if already:
                st.error("Anda sudah voting di putaran ini!")
                return

            conn.execute(
                "INSERT INTO votes (voter_id, candidate_id, round, latitude, longitude, device_fingerprint) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, selected_presiden, token_data["round"], latitude, longitude, device_fp),
            )
            conn.execute(
                "INSERT INTO votes (voter_id, candidate_id, round, latitude, longitude, device_fingerprint) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, selected_wakil, token_data["round"], latitude, longitude, device_fp),
            )
            conn.execute(
                "UPDATE candidates SET total_votes = total_votes + 1 WHERE id = ? OR id = ?",
                (selected_presiden, selected_wakil),
            )
            conn.commit()
            st.session_state.voted_round_1 = True
            st.balloons()
            st.success("VOTE BERHASIL DICATAT! Terima kasih telah menggunakan hak pilih Anda.")
        except Exception as e:
            st.error(f"Gagal mencatat vote: {e}")
        finally:
            conn.close()
