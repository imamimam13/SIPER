import streamlit as st
from database.db import get_connection


def render_verify_candidates():
    st.markdown("## Verifikasi Pendaftar Calon")

    conn = get_connection()
    registrations = conn.execute(
        """SELECT r.id, r.position, r.vision_mission, r.status, r.created_at, r.reviewed_at,
                  u.nim, u.name as user_name, u.email
           FROM registrations r
           JOIN users u ON r.user_id = u.id
           ORDER BY r.status, r.created_at DESC"""
    ).fetchall()
    conn.close()

    if not registrations:
        st.info("Belum ada pendaftar calon.")
        return

    pending = [dict(r) for r in registrations if r["status"] == "pending"]
    approved = [dict(r) for r in registrations if r["status"] == "approved"]
    rejected = [dict(r) for r in registrations if r["status"] == "rejected"]

    st.markdown(f"### Pendaftar: {len(pending)} Pending | {len(approved)} Disetujui | {len(rejected)} Ditolak")

    if pending:
        st.markdown("### Perlu Verifikasi")
        for reg in pending:
            with st.expander(f"**{reg['user_name']}** - {reg['position'].replace('_', ' ').title()} (NIM: {reg['nim']})"):
                st.markdown(f"**NIM:** {reg['nim']}")
                st.markdown(f"**Email:** {reg['email']}")
                st.markdown(f"**Posisi:** {reg['position'].replace('_', ' ').title()}")
                st.markdown(f"**Tanggal Daftar:** {reg['created_at']}")
                st.markdown("---")
                st.markdown("**Visi & Misi:**")
                st.text_area("VM", value=reg["vision_mission"] or "-", disabled=True, key=f"vm_{reg['id']}", height=150)

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Approve", type="primary", key=f"approve_{reg['id']}"):
                        conn = get_connection()
                        conn.execute(
                            "UPDATE registrations SET status='approved', reviewed_at=CURRENT_TIMESTAMP WHERE id=?",
                            (reg["id"],),
                        )
                        conn.commit()
                        conn.close()
                        st.success(f"Pendaftar {reg['user_name']} disetujui!")
                        st.rerun()
                with col2:
                    if st.button("Reject", type="secondary", key=f"reject_{reg['id']}"):
                        conn = get_connection()
                        conn.execute(
                            "UPDATE registrations SET status='rejected', reviewed_at=CURRENT_TIMESTAMP WHERE id=?",
                            (reg["id"],),
                        )
                        conn.commit()
                        conn.close()
                        st.warning(f"Pendaftar {reg['user_name']} ditolak.")
                        st.rerun()
    else:
        st.success("Semua pendaftar sudah diverifikasi.")

    if approved:
        st.markdown("### Sudah Disetujui")
        for reg in approved:
            st.markdown(f"- **{reg['user_name']}** ({reg['position'].replace('_', ' ').title()}) - Disetujui: {reg['reviewed_at']}")

    if rejected:
        st.markdown("### Ditolak")
        for reg in rejected:
            st.markdown(f"- **{reg['user_name']}** ({reg['position'].replace('_', ' ').title()}) - Ditolak: {reg['reviewed_at']}")
