import streamlit as st


def init_session():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "nim": None,
        "name": None,
        "role": None,
        "first_login": False,
        "device_verified": False,
        "current_page": "login",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def login_user(user_id, nim, name, role, first_login=False):
    st.session_state.logged_in = True
    st.session_state.user_id = user_id
    st.session_state.nim = nim
    st.session_state.name = name
    st.session_state.role = role
    st.session_state.first_login = first_login
    st.session_state.device_verified = True


def logout_user():
    for key in [
        "logged_in", "user_id", "nim", "name", "role",
        "first_login", "device_verified", "current_page",
    ]:
        st.session_state[key] = None
    st.session_state.logged_in = False
    st.session_state.current_page = "login"
    st.query_params.clear()
    st.rerun()


def is_logged_in():
    return st.session_state.get("logged_in", False)


def get_current_user():
    if not is_logged_in():
        return None
    return {
        "id": st.session_state.user_id,
        "nim": st.session_state.nim,
        "name": st.session_state.name,
        "role": st.session_state.role,
        "first_login": st.session_state.first_login,
    }


def is_super_admin():
    return is_logged_in() and st.session_state.role == "super_admin"


def is_kpu():
    return is_logged_in() and st.session_state.role == "kpu"


def is_mahasiswa():
    return is_logged_in() and st.session_state.role == "mahasiswa"
