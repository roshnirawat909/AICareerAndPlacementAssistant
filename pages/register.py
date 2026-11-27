import streamlit as st

from auth.authentication import register_user
from components.navbar import render_navbar
from database.database import SessionLocal


def render_register_page():
    render_navbar()
    st.title("Create Account")

    with st.form("register_form"):
        full_name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        college = st.text_input("College")
        degree = st.text_input("Degree")
        branch = st.text_input("Branch")
        graduation_year = st.number_input("Graduation Year", min_value=2000, max_value=2100, step=1)

        submitted = st.form_submit_button("Register")

    if submitted:
        payload = {
            "full_name": full_name,
            "email": email,
            "password": password,
            "confirm_password": confirm_password,
            "college": college,
            "degree": degree,
            "branch": branch,
            "graduation_year": graduation_year,
        }

        db = SessionLocal()
        try:
            success, result = register_user(db, payload)
            if success:
                st.success("Registration successful! Please login to continue.")
                st.session_state.current_page = "login"
                st.rerun()
            elif "already registered" in str(result).lower():
                st.toast("This user already exists. Please login instead.", icon="⚠️")
            else:
                st.error(str(result))
        finally:
            db.close()

    if st.button("Already have an account? Login"):
        st.session_state.current_page = "login"
        st.rerun()


if __name__ == "__main__":
    render_register_page()
