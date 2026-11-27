from pathlib import Path

import streamlit as st

from auth.authentication import logout_user
from components.navbar import render_navbar
from database.database import SessionLocal
from database.models import Profile, User
from utils.file_handler import delete_profile_image, save_profile_image, validate_image_upload


def render_profile_page():
    render_navbar()
    if not st.session_state.get("logged_in", False):
        st.warning("Please register or login to view your profile.")
        return

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == st.session_state.user_id).first()
        if user is None:
            st.warning("User not found. Please login again.")
            db.close()
            return

        profile = db.query(Profile).filter(Profile.user_id == st.session_state.user_id).first()
        if profile is None:
            profile = Profile(user_id=st.session_state.user_id)
            db.add(profile)
            db.commit()
            db.refresh(profile)

        st.title("Profile")

        st.subheader("Profile Photo")
        if profile.profile_photo and Path(profile.profile_photo).exists():
            st.image(profile.profile_photo, width=200)
        else:
            st.info("No profile photo uploaded yet.")

        uploaded_file = st.file_uploader("Upload profile photo", type=["jpg", "jpeg", "png"])
        if uploaded_file is not None:
            if not validate_image_upload(uploaded_file):
                st.error("Only JPG, JPEG, and PNG files are allowed.")
            else:
                try:
                    saved_path = save_profile_image(uploaded_file, st.session_state.user_id)
                    profile.profile_photo = saved_path
                    db.commit()
                    st.success("Profile photo updated successfully.")
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

        if profile.profile_photo and st.button("Delete Photo"):
            delete_profile_image(profile.profile_photo)
            profile.profile_photo = None
            db.commit()
            st.success("Profile photo removed.")
            st.rerun()

        st.markdown("---")
        st.subheader("Edit Profile")

        full_name = st.text_input("Full Name", value=user.full_name)
        email = st.text_input("Email", value=user.email)
        college = st.text_input("College", value=user.college or "")
        degree = st.text_input("Degree", value=user.degree or "")
        branch = st.text_input("Branch", value=user.branch or "")
        graduation_year = st.number_input("Graduation Year", min_value=2000, max_value=2100, value=int(user.graduation_year or 2025))
        phone_number = st.text_input("Phone Number", value=profile.phone_number or "")
        location = st.text_input("Location", value=profile.location or "")
        career_goal = st.text_area("Career Goal", value=profile.career_goal or "")
        skills = st.text_area("Skills", value=profile.skills or "")
        experience = st.text_area("Experience", value=profile.experience or "")
        projects = st.text_area("Projects", value=profile.projects or "")
        preferred_job_role = st.text_input("Preferred Job Role", value=profile.preferred_job_role or "")
        preferred_location = st.text_input("Preferred Location", value=profile.preferred_location or "")
        github_url = st.text_input("GitHub URL", value=profile.github_url or "")
        linkedin_url = st.text_input("LinkedIn URL", value=profile.linkedin_url or "")
        portfolio_url = st.text_input("Portfolio URL", value=profile.portfolio_url or "")
        short_bio = st.text_area("Short Bio", value=profile.short_bio or "")

        if st.button("Update Profile"):
            user.full_name = full_name
            user.email = email
            user.college = college
            user.degree = degree
            user.branch = branch
            user.graduation_year = int(graduation_year)

            profile.phone_number = phone_number
            profile.location = location
            profile.career_goal = career_goal
            profile.skills = skills
            profile.experience = experience
            profile.projects = projects
            profile.preferred_job_role = preferred_job_role
            profile.preferred_location = preferred_location
            profile.github_url = github_url
            profile.linkedin_url = linkedin_url
            profile.portfolio_url = portfolio_url
            profile.short_bio = short_bio

            db.commit()
            st.session_state.user_name = full_name
            st.session_state.user_email = email
            st.success("Profile updated successfully.")
            st.rerun()

        st.markdown("---")
        st.subheader("Danger Zone")
        confirm_delete = st.checkbox("I understand this will permanently delete my account and all associated data.")
        if st.button("Delete Account") and confirm_delete:
            db.delete(profile)
            db.delete(user)
            db.commit()
            st.session_state.clear()
            st.success("Account deleted successfully.")
            st.rerun()

        if st.button("Logout"):
            logout_user()
    finally:
        db.close()


if __name__ == "__main__":
    render_profile_page()
