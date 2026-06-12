import streamlit as st
import os

st.set_page_config(
    page_title="SIPER - Sistem Pemilu Raya BEM",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded",
)

css_path = os.path.join(os.path.dirname(__file__), "static", "style.css")
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from database.seed import ensure_database
from database.mockup_data import seed_all_mockup
from auth.session import init_session, is_logged_in, logout_user, is_super_admin, is_kpu, is_mahasiswa
from auth.login import render_login, render_change_password

ensure_database()

from database.db import get_connection
conn = get_connection()
count = conn.execute("SELECT COUNT(*) as c FROM users").fetchone()["c"]
conn.close()
if count == 0:
    seed_all_mockup()

init_session()

query_params = st.query_params
page_param = query_params.get("page", "")
token_param = query_params.get("token", "")

if token_param and page_param == "vote":
    from pages.mahasiswa.voting import render_voting
    render_voting()
    st.stop()

if page_param == "login":
    if not is_logged_in():
        render_login()
        st.stop()
elif page_param == "vote_admin":
    if is_logged_in():
        from pages.mahasiswa.voting import render_voting
        render_voting()
        st.stop()
    else:
        render_login()
        st.stop()
else:
    from pages.public.landing import render_landing
    render_landing()
    st.stop()

if not is_logged_in():
    render_login()
    st.stop()

if st.session_state.get("first_login"):
    render_change_password()
    st.stop()

user_role = st.session_state.role

with st.sidebar:
    st.markdown(
        f"""
        <div style='text-align:center; padding:10px 0 5px; border-bottom:1px solid #e0e0e0; margin-bottom:15px;'>
            <h3 style='color:#1a237e; margin:0;'>SIPER</h3>
            <p style='color:#888; font-size:0.85em; margin:3px 0 0;'>Sistem Pemilu Raya BEM</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    role_label = {"super_admin": "Super Admin", "kpu": "KPU", "mahasiswa": "Mahasiswa"}
    role_color = {"super_admin": "#d32f2f", "kpu": "#f9a825", "mahasiswa": "#2e7d32"}
    st.markdown(
        f"""
        <div style='background:{role_color.get(user_role, "#666")}; color:white; padding:8px 12px; border-radius:8px; text-align:center; margin-bottom:15px;'>
            <b>{st.session_state.name}</b><br/>
            <span style='font-size:0.85em;'>{role_label.get(user_role, user_role)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if user_role == "super_admin":
        page = st.radio(
            "Menu",
            ["Dashboard", "Manage Users", "Approve Hasil", "Lokasi Kampus", "Tanda Tangan", "Panel KPU", "Reset Data"],
            key="sa_nav",
        )
    elif user_role == "kpu":
        page = st.radio(
            "Menu",
            ["Dashboard", "Import Voters", "Kelola Fase", "Verifikasi Calon", "Generate QR", "Kelola Kampanye", "Monitoring", "Berita Acara"],
            key="kpu_nav",
        )
    else:
        page = st.radio(
            "Menu",
            ["Dashboard", "Daftar Calon", "Voting"],
            key="mhs_nav",
        )

    st.markdown("---")
    if st.button("Logout", use_container_width=True):
        logout_user()

    st.markdown(
        f"""
        <div style='text-align:center; color:#aaa; font-size:0.75em; padding-top:10px;'>
            SIPER v1.0<br/>© 2026
        </div>
        """,
        unsafe_allow_html=True,
    )

if user_role == "super_admin":
    if page == "Dashboard":
        from pages.super_admin.dashboard import render_dashboard
        render_dashboard()
    elif page == "Manage Users":
        from pages.super_admin.manage_users import render_manage_users
        render_manage_users()
    elif page == "Approve Hasil":
        from pages.super_admin.approve_results import render_approve_results
        render_approve_results()
    elif page == "Lokasi Kampus":
        from pages.super_admin.campus_settings import render_campus_settings
        render_campus_settings()
    elif page == "Tanda Tangan":
        from pages.super_admin.signature_settings import render_signature_settings
        render_signature_settings()
    elif page == "Panel KPU":
        st.markdown("## Panel KPU (via Super Admin)")
        tab_names = ["Dashboard", "Import Voters", "Kelola Fase", "Verifikasi Calon", "Generate QR", "Kelola Kampanye", "Monitoring", "Berita Acara"]
        tabs = st.tabs(tab_names)
        with tabs[0]:
            from pages.kpu.dashboard import render_dashboard as kpu_dashboard
            kpu_dashboard()
        with tabs[1]:
            from pages.kpu.import_voters import render_import_voters
            render_import_voters()
        with tabs[2]:
            from pages.kpu.manage_phases import render_manage_phases
            render_manage_phases()
        with tabs[3]:
            from pages.kpu.verify_candidates import render_verify_candidates
            render_verify_candidates()
        with tabs[4]:
            from pages.kpu.generate_qr import render_generate_qr
            render_generate_qr()
        with tabs[5]:
            from pages.kpu.manage_campaign import render_manage_campaign
            render_manage_campaign()
        with tabs[6]:
            from pages.kpu.monitoring import render_monitoring
            render_monitoring()
        with tabs[7]:
            from pages.kpu.berita_acara import render_berita_acara
            render_berita_acara()
    elif page == "Reset Data":
        from pages.super_admin.reset_data import render_reset_data
        render_reset_data()

elif user_role == "kpu":
    if page == "Dashboard":
        from pages.kpu.dashboard import render_dashboard
        render_dashboard()
    elif page == "Import Voters":
        from pages.kpu.import_voters import render_import_voters
        render_import_voters()
    elif page == "Kelola Fase":
        from pages.kpu.manage_phases import render_manage_phases
        render_manage_phases()
    elif page == "Verifikasi Calon":
        from pages.kpu.verify_candidates import render_verify_candidates
        render_verify_candidates()
    elif page == "Generate QR":
        from pages.kpu.generate_qr import render_generate_qr
        render_generate_qr()
    elif page == "Kelola Kampanye":
        from pages.kpu.manage_campaign import render_manage_campaign
        render_manage_campaign()
    elif page == "Monitoring":
        from pages.kpu.monitoring import render_monitoring
        render_monitoring()
    elif page == "Berita Acara":
        from pages.kpu.berita_acara import render_berita_acara
        render_berita_acara()

elif user_role == "mahasiswa":
    if page == "Dashboard":
        from pages.mahasiswa.dashboard import render_dashboard
        render_dashboard()
    elif page == "Daftar Calon":
        from pages.mahasiswa.register_candidate import render_register_candidate
        render_register_candidate()
    elif page == "Voting":
        from pages.mahasiswa.voting import render_voting
        render_voting()
