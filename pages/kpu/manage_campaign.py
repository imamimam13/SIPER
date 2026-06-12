import streamlit as st
from database.db import get_connection


def render_manage_campaign():
    st.markdown("## Kelola Info Kampanye & Profil Kandidat")

    tab1, tab2 = st.tabs(["Info Kampanye Umum", "Profil Kandidat"])

    with tab1:
        conn = get_connection()
        campaign = conn.execute("SELECT * FROM campaign_info WHERE is_active=1 LIMIT 1").fetchone()
        conn.close()

        with st.form("campaign_form"):
            st.subheader("Info Kampanye Pemilu")
            title = st.text_input("Judul Pemilu", value=dict(campaign)["title"] if campaign else "")
            description = st.text_area("Deskripsi / Teks Kampanye", value=dict(campaign)["description"] if campaign else "", height=150)
            video_url = st.text_input("URL Video Embed (YouTube/Vimeo)", value=dict(campaign)["video_url"] if campaign and dict(campaign).get("video_url") else "")

            st.markdown("### Social Media Kampus")
            col1, col2, col3 = st.columns(3)
            with col1:
                instagram = st.text_input("Instagram", value=dict(campaign)["social_instagram"] if campaign and dict(campaign).get("social_instagram") else "")
            with col2:
                twitter = st.text_input("Twitter/X", value=dict(campaign)["social_twitter"] if campaign and dict(campaign).get("social_twitter") else "")
            with col3:
                tiktok = st.text_input("TikTok", value=dict(campaign)["social_tiktok"] if campaign and dict(campaign).get("social_tiktok") else "")

            banner = st.file_uploader("Upload Banner/Poster", type=["png", "jpg", "jpeg"])

            submitted = st.form_submit_button("Simpan Info Kampanye", type="primary")
            if submitted:
                conn = get_connection()
                try:
                    banner_path = None
                    if banner:
                        import os
                        from config import DATA_DIR
                        os.makedirs(os.path.join(DATA_DIR, "uploads"), exist_ok=True)
                        banner_path = os.path.join(DATA_DIR, "uploads", banner.name)
                        with open(banner_path, "wb") as f:
                            f.write(banner.read())

                    if campaign:
                        if banner_path:
                            conn.execute(
                                "UPDATE campaign_info SET title=?, description=?, banner_image_path=?, video_url=?, social_instagram=?, social_twitter=?, social_tiktok=? WHERE id=?",
                                (title, description, banner_path, video_url, instagram, twitter, tiktok, dict(campaign)["id"]),
                            )
                        else:
                            conn.execute(
                                "UPDATE campaign_info SET title=?, description=?, video_url=?, social_instagram=?, social_twitter=?, social_tiktok=? WHERE id=?",
                                (title, description, video_url, instagram, twitter, tiktok, dict(campaign)["id"]),
                            )
                    else:
                        conn.execute(
                            "INSERT INTO campaign_info (title, description, banner_image_path, video_url, social_instagram, social_twitter, social_tiktok, created_by) VALUES (?, ?, ?, ?, ?, ?, ?, 1)",
                            (title, description, banner_path, video_url, instagram, twitter, tiktok),
                        )
                    conn.commit()
                    st.success("Info kampanye berhasil disimpan!")
                except Exception as e:
                    st.error(f"Gagal: {e}")
                finally:
                    conn.close()

    with tab2:
        st.markdown("### Profil Kandidat")

        conn = get_connection()
        candidates = conn.execute(
            """SELECT c.id, c.position, c.round, u.name as user_name, u.nim as user_nim,
                      cp.full_name, cp.nim, cp.faculty, cp.photo_path, cp.vision_mission,
                      cp.social_instagram, cp.social_twitter, cp.social_tiktok
               FROM candidates c
               JOIN registrations r ON c.registration_id = r.id
               JOIN users u ON r.user_id = u.id
               LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
               ORDER BY c.round, c.position"""
        ).fetchall()
        conn.close()

        if not candidates:
            st.info("Belum ada kandidat terdaftar.")
        else:
            for cand in candidates:
                cand = dict(cand)
                pos_label = "Presiden" if cand["position"] == "presiden" else "Wakil Presiden"
                with st.expander(f"**{cand['full_name'] or cand['user_name']}** - {pos_label} (Putaran {cand['round']})"):
                    with st.form(f"profile_form_{cand['id']}"):
                        col1, col2 = st.columns(2)
                        with col1:
                            full_name = st.text_input("Nama Lengkap", value=cand["full_name"] or cand["user_name"])
                            nim = st.text_input("NIM", value=cand["nim"] or cand["user_nim"])
                            faculty = st.text_input("Fakultas", value=cand["faculty"] or "")
                        with col2:
                            instagram = st.text_input("Instagram", value=cand["social_instagram"] or "")
                            twitter = st.text_input("Twitter/X", value=cand["social_twitter"] or "")
                            tiktok = st.text_input("TikTok", value=cand["social_tiktok"] or "")

                        vision_mission = st.text_area("Visi & Misi", value=cand["vision_mission"] or "", height=150)
                        photo = st.file_uploader("Foto Kandidat", type=["png", "jpg", "jpeg"], key=f"photo_{cand['id']}")

                        if st.form_submit_button("Simpan Profil", type="primary", key=f"save_{cand['id']}"):
                            conn = get_connection()
                            try:
                                photo_path = cand["photo_path"]
                                if photo:
                                    import os
                                    from config import DATA_DIR
                                    os.makedirs(os.path.join(DATA_DIR, "uploads"), exist_ok=True)
                                    photo_path = os.path.join(DATA_DIR, "uploads", photo.name)
                                    with open(photo_path, "wb") as f:
                                        f.write(photo.read())

                                if cand.get("full_name"):
                                    conn.execute(
                                        """UPDATE candidate_profiles SET full_name=?, nim=?, faculty=?, photo_path=?,
                                           vision_mission=?, social_instagram=?, social_twitter=?, social_tiktok=?
                                           WHERE candidate_id=?""",
                                        (full_name, nim, faculty, photo_path, vision_mission, instagram, twitter, tiktok, cand["id"]),
                                    )
                                else:
                                    conn.execute(
                                        """INSERT INTO candidate_profiles
                                           (candidate_id, full_name, nim, faculty, photo_path, vision_mission, social_instagram, social_twitter, social_tiktok)
                                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                                        (cand["id"], full_name, nim, faculty, photo_path, vision_mission, instagram, twitter, tiktok),
                                    )
                                conn.commit()
                                st.success("Profil kandidat berhasil disimpan!")
                            except Exception as e:
                                st.error(f"Gagal: {e}")
                            finally:
                                conn.close()
