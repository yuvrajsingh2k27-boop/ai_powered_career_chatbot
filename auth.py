import streamlit as st
from db import login, signup

def auth_page():

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        # -------- LOGIN --------
        if st.session_state.page == "login":

            st.title("Login")

            user = st.text_input("Username", key="login_user")
            pwd = st.text_input("Password", type="password", key="login_pass")

            if st.button("Login"):
                if user == "" or pwd == "":
                    st.warning("⚠️ Please fill all fields")

                else:
                    if login(user, pwd):
                        st.session_state.logged_in = True
                        st.session_state.username = user
                        st.success("Login successful 🎉")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")

            if st.button("Go to Sign Up"):
                st.session_state.page = "signup"
                st.rerun()

        # -------- SIGNUP --------
        else:

            st.title("Sign Up")

            new_user = st.text_input("Username", key="signup_user")
            new_pass = st.text_input("Password", type="password", key="signup_pass")

            if st.button("Create Account"):
                if new_user == "" or new_pass == "":
                    st.warning("⚠️ Fill all fields")

                else:
                    if signup(new_user, new_pass):
                        st.success("Account created! Please login")
                        st.session_state.page = "login"
                        st.rerun()
                    else:
                        st.error("User already exists")

            if st.button("Go to Login"):
                st.session_state.page = "login"
                st.rerun()