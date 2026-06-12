import streamlit as st
from database.db import get_connection
from utils.countdown import get_countdown


def get_landing_data():
    conn = get_connection()
    campus = conn.execute("SELECT * FROM campus_config WHERE id = 1").fetchone()
    candidates = conn.execute(
        """SELECT c.id, c.position, c.total_votes, c.round,
                  cp.full_name, cp.nim, cp.faculty, cp.photo_path,
                  cp.vision_mission, cp.social_instagram, cp.social_twitter, cp.social_tiktok
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           JOIN users u ON r.user_id = u.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.is_active = 1
           ORDER BY c.position, c.total_votes DESC"""
    ).fetchall()

    total_voters = conn.execute("SELECT COUNT(*) as c FROM users WHERE role='mahasiswa' AND is_active=1").fetchone()["c"]
    active_phase = conn.execute(
        "SELECT phase_name, round FROM election_phases WHERE is_active=1"
    ).fetchone()

    total_voted_round = 0
    current_round = 1
    if active_phase:
        current_round = active_phase["round"]
        total_voted_round = conn.execute(
            "SELECT COUNT(DISTINCT voter_id) as c FROM votes WHERE round=?", (current_round,)
        ).fetchone()["c"]

    conn.close()
    return {
        "campus": dict(campus) if campus else None,
        "candidates": [dict(c) for c in candidates],
        "total_voters": total_voters,
        "total_voted": total_voted_round,
        "current_round": current_round,
    }


def render_landing():
    data = get_landing_data()
    campus = data["campus"]
    candidates = data["candidates"]
    total_voters = data["total_voters"]
    total_voted = data["total_voted"]
    current_round = data["current_round"]
    countdown = get_countdown()
    campus_name = campus["campus_name"] if campus else "Universitas Teknologi Indonesia"

    st.markdown(
        f"""
        <div style='background: linear-gradient(135deg, #1a237e 0%, #283593 100%); color: white; padding: 50px 30px; border-radius: 12px; text-align: center; margin-bottom: 20px;'>
            <h1 style='font-size: 2.5em; margin-bottom: 5px;'>PEMILU RAYA BEM</h1>
            <h2 style='font-weight: 300; font-size: 1.4em; margin-top: 0;'>{campus_name}</h2>
            <div style='margin-top: 25px;'>
                <p style='font-size: 1em; opacity: 0.85;'>Pemilihan Umum Badan Eksekutif Mahasiswa 2026</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col3:
        if st.button("Login", use_container_width=True, type="primary", key="landing_login"):
            st.query_params["page"] = "login"
            st.rerun()

    if countdown:
        if countdown["status"] == "countdown":
            st.markdown(
                f"""
                <div style='background:#e8eaf6; padding:15px; border-radius:10px; text-align:center; margin-bottom:20px; border-left: 5px solid #1a237e;'>
                    <p style='color:#1a237e; font-weight:bold; margin-bottom:5px; font-size:0.95em;'>HARI PEMUNGUTAN SUARA</p>
                    <p style='color:#283593; font-size:1.8em; font-weight:bold; margin:0;'>{countdown['message']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div style='background:#c8e6c9; padding:15px; border-radius:10px; text-align:center; margin-bottom:20px; border-left: 5px solid #2e7d32;'>
                    <p style='color:#2e7d32; font-weight:bold; font-size:1.1em; margin:0;'>Voting sedang berlangsung! Gunakan hak pilih Anda.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    tab_kandidat, tab_live = st.tabs(["Daftar Kandidat", "Live Result"])

    with tab_kandidat:
        presiden = [c for c in candidates if c["position"] == "presiden"]
        wakil = [c for c in candidates if c["position"] == "wakil_presiden"]

        if presiden:
            st.markdown("### Calon Presiden BEM")
            cols = st.columns(min(len(presiden), 3))
            for i, c in enumerate(presiden):
                with cols[i % 3]:
                    photo_html = f"<div style='background:#e8eaf6; width:100%; height:180px; border-radius:10px; display:flex; align-items:center; justify-content:center; margin-bottom:10px;'><span style='font-size:3em;'>👤</span></div>"
                    if c.get("photo_path"):
                        photo_html = f"<img src='{c['photo_path']}' style='width:100%; border-radius:10px; margin-bottom:10px;' />"
                    st.markdown(
                        f"""
                        <div style='background:white; padding:20px; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.1); margin-bottom:15px; text-align:center; border-top: 4px solid #1a237e;'>
                            {photo_html}
                            <h4 style='color:#1a237e; margin-bottom:5px;'>{c['full_name'] or 'Belum ada nama'}</h4>
                            <p style='color:#666; font-size:0.85em; margin-top:0;'>{c['faculty'] or ''}</p>
                            <p style='color:#888; font-size:0.8em;'>NIM: {c['nim']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.expander("Visi & Misi"):
                        st.write(c.get("vision_mission", "Belum ada visi & misi"))
                        socials = []
                        if c.get("social_instagram"):
                            socials.append(f"IG: {c['social_instagram']}")
                        if c.get("social_twitter"):
                            socials.append(f"TW: {c['social_twitter']}")
                        if c.get("social_tiktok"):
                            socials.append(f"TT: {c['social_tiktok']}")
                        if socials:
                            st.markdown("**Social Media:** " + " | ".join(socials))

        if wakil:
            st.markdown("### Calon Wakil Presiden BEM")
            cols = st.columns(min(len(wakil), 3))
            for i, c in enumerate(wakil):
                with cols[i % 3]:
                    photo_html = f"<div style='background:#e8eaf6; width:100%; height:180px; border-radius:10px; display:flex; align-items:center; justify-content:center; margin-bottom:10px;'><span style='font-size:3em;'>👤</span></div>"
                    if c.get("photo_path"):
                        photo_html = f"<img src='{c['photo_path']}' style='width:100%; border-radius:10px; margin-bottom:10px;' />"
                    st.markdown(
                        f"""
                        <div style='background:white; padding:20px; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,0.1); margin-bottom:15px; text-align:center; border-top: 3px solid #283593;'>
                            {photo_html}
                            <h4 style='color:#283593; margin-bottom:5px;'>{c['full_name'] or 'Belum ada nama'}</h4>
                            <p style='color:#666; font-size:0.85em; margin-top:0;'>{c['faculty'] or ''}</p>
                            <p style='color:#888; font-size:0.8em;'>NIM: {c['nim']}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    with st.expander("Visi & Misi"):
                        st.write(c.get("vision_mission", "Belum ada visi & misi"))
                        socials = []
                        if c.get("social_instagram"):
                            socials.append(f"IG: {c['social_instagram']}")
                        if c.get("social_twitter"):
                            socials.append(f"TW: {c['social_twitter']}")
                        if c.get("social_tiktok"):
                            socials.append(f"TT: {c['social_tiktok']}")
                        if socials:
                            st.markdown("**Social Media:** " + " | ".join(socials))

    with tab_live:
        st.markdown(f"### Live Result - Putaran {current_round}")

        progress = (total_voted / total_voters * 100) if total_voters > 0 else 0
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Pemilih", total_voters)
        col2.metric("Sudah Vote", total_voted)
        col3.metric("Partisipasi", f"{progress:.1f}%")
        st.progress(progress / 100)
        st.caption("Data diperbarui secara real-time. Refresh halaman untuk hasil terkini.")
        st.markdown("---")

        presiden_live = [c for c in candidates if c["position"] == "presiden" and c["round"] == current_round]
        wakil_live = [c for c in candidates if c["position"] == "wakil_presiden" and c["round"] == current_round]

        if presiden_live:
            st.markdown("#### Perolehan Suara - Calon Presiden")
            total_suara_p = sum(c["total_votes"] for c in presiden_live)
            for c in presiden_live:
                votes = c["total_votes"]
                pct = (votes / total_suara_p * 100) if total_suara_p > 0 else 0
                name = c["full_name"] or "Belum ada nama"
                st.markdown(f"**{name}** ({c.get('faculty', '')})")
                st.progress(pct / 100)
                st.markdown(f"<span style='font-size:1.8em; font-weight:bold; color:#1a237e;'>{votes}</span> <span style='color:#888;'>suara ({pct:.1f}%)</span>", unsafe_allow_html=True)
                st.markdown("")

        if wakil_live:
            st.markdown("#### Perolehan Suara - Calon Wakil Presiden")
            total_suara_w = sum(c["total_votes"] for c in wakil_live)
            for c in wakil_live:
                votes = c["total_votes"]
                pct = (votes / total_suara_w * 100) if total_suara_w > 0 else 0
                name = c["full_name"] or "Belum ada nama"
                st.markdown(f"**{name}** ({c.get('faculty', '')})")
                st.progress(pct / 100)
                st.markdown(f"<span style='font-size:1.8em; font-weight:bold; color:#283593;'>{votes}</span> <span style='color:#888;'>suara ({pct:.1f}%)</span>", unsafe_allow_html=True)
                st.markdown("")

        if not presiden_live and not wakil_live:
            st.info("Belum ada data perolehan suara untuk putaran ini.")

    st.markdown("---")
    st.markdown(
        f"""
        <div style='text-align:center; color:#888; padding:15px;'>
            <p style='font-size:0.85em;'>© 2026 BEM {campus_name}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
