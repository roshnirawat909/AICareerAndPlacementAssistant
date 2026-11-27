import streamlit as st

from auth.authentication import login_user
from components.navbar import render_navbar
from database.database import SessionLocal


def render_login_page():
    render_navbar()
    st.title("Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        db = SessionLocal()
        try:
            success, result = login_user(db, email, password)
            if success:
                st.session_state["flash_toast"] = (
                    f"This user already exists. Welcome back, {result.full_name}!"
                )
                st.session_state.current_page = "dashboard"
                st.rerun()
            else:
                st.error(str(result))
        finally:
            db.close()

    st.markdown("---")
    if st.button("Create a free account"):
        st.session_state.current_page = "register"
        st.rerun()


if __name__ == "__main__":
    render_login_page()
