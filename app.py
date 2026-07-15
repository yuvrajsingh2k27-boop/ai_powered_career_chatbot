import streamlit as st
from auth import auth_page
from chatt_app import chat_page

# -------- SESSION INIT --------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "page" not in st.session_state:
    st.session_state.page = "login"

# -------- ROUTING --------
if not st.session_state.logged_in:
    auth_page()
else:
    chat_page()