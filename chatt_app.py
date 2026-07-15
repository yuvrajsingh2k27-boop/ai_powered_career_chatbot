
import streamlit as st
from db import create_chat_session, get_sessions, save_message, load_messages
from dotenv import load_dotenv
from google import genai
import os
import PyPDF2
# from docx import Document

# -------- PDF TEXT EXTRACT --------
def extract_pdf_text(pdf_file):

    text = ""
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    for page in pdf_reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text

# -------- DOCX TEXT EXTRACT --------
# def extract_docx_text(docx_file):
#     doc = Document(docx_file)
#     text = ""
#     for para in doc.paragraphs:
#         text += para.text + "\n"
#     return text

def chat_page():
    # -------- SIDEBAR --------
    st.sidebar.title(" Chats")
    if st.sidebar.button("➕ New Chat"):
        st.session_state.current_session = create_chat_session(
            st.session_state.username
        )
        st.rerun()

    sessions = get_sessions(st.session_state.username)

    # -------- CHAT LIST --------
    for index, (s_id, title) in enumerate(sessions, start=1):
        if st.sidebar.button(f"Chat {index}", key=f"chat_{s_id}"):
            st.session_state.current_session = s_id
            st.rerun()

    st.sidebar.markdown("---")

    # -------- LOGOUT --------
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.current_session = None
        st.session_state.chat_session = None
        st.rerun()

    # -------- SESSION --------
    if (
        "current_session" not in st.session_state
        or not st.session_state.current_session
    ):

        st.session_state.current_session = create_chat_session(
            st.session_state.username
        )

    session_id = st.session_state.current_session

    # -------- GEMINI SETUP --------
    load_dotenv()
    os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")

    if "client" not in st.session_state:
        st.session_state.client = genai.Client()

    # -------- SYSTEM PROMPT --------
    system_prompt = """
You are an advanced AI Career Advisor Assistant.

Your role is to:
- Help users choose careers
- Suggest future opportunities
- Analyze uploaded resumes
- Recommend skills to learn
- Suggest certifications and technologies
- Create career roadmaps
- Suggest improvements in resume

Rules:
- Give practical and realistic advice
- Keep answers concise and useful
- For roadmap questions use bullet points only
- If resume is uploaded, use it while answering
- Maintain natural conversation flow
"""

    # -------- FREE GEMINI MODELS --------
    FREE_MODELS = [
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-1.5-flash"
    ]

    st.title(" Career Advisor Chatbot")

    # -------- RESUME UPLOAD --------
    st.subheader(" Upload Resume")

    uploaded_file = st.file_uploader(
        "Upload Resume (PDF or DOCX)",
        type=["pdf", "docx"]
    )

    resume_text = ""

    if uploaded_file:
        if uploaded_file.type == "application/pdf":
            resume_text = extract_pdf_text(uploaded_file)
        # elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        #     resume_text = extract_docx_text(uploaded_file)
        st.success("Resume uploaded successfully")

    # -------- LOAD CHAT --------
    messages = load_messages(session_id)
    username = st.session_state.username

    for role, text in messages:
        if role == "user":
            st.markdown(f"**{username}:** {text}")
        else:
            st.markdown(f" **Bot:** {text}")

    # -------- INPUT --------
    user_input = st.chat_input("Type your message...")

    if user_input:
        # save user message
        save_message(session_id, "user", user_input)

        # -------- LOAD RECENT CHAT HISTORY --------
        messages = load_messages(session_id)

        # recent history only
        messages = messages[-6:]

        # -------- BUILD CONTEXT --------
        context = ""

        # resume context
        if resume_text:
            context += f"""
User Resume:
{resume_text}

Use this resume information while answering.
Give personalized career advice based on skills,
education, projects, and technologies mentioned.

"""
        # previous chat history
        for role, text in messages:
            if role == "user":
                context += f"User: {text}\n"
            else:
                context += f"Assistant: {text}\n"

        context += f"User: {user_input}\nAssistant:"
        bot_reply = None

        # -------- TRY FREE MODELS --------
        for model in FREE_MODELS:
            try:

                chat = st.session_state.client.chats.create(
                    model=model,
                    config={
                        "system_instruction": system_prompt
                    }
                )

                response = chat.send_message(context)
                bot_reply = response.text
                st.session_state.chat_session = chat
                st.session_state.active_model = model

                break

            except:
                continue

        # -------- IF ALL FAIL --------
        if not bot_reply:
            bot_reply = "Try again later."

        # save bot reply
        save_message(session_id, "bot", bot_reply)
        st.rerun()