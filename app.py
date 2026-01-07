import streamlit as st
import google.generativeai as genai
from pypdf import PdfReader

# --- PAGE SETUP ---
st.set_page_config(page_title="Exam Bot", page_icon="🎓")

# --- SIDEBAR ---
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Enter Google API Key:", type="password")
    uploaded_file = st.file_uploader("Upload PDF Handbook", type=['pdf'])

# --- MAIN APP ---
st.title("🎓 Exam Process Explainer")

# Check if API Key and File are ready
if not api_key:
    st.warning("⬅️ Please enter your Google API Key in the sidebar.")
    st.stop()

if not uploaded_file:
    st.info("⬅️ Please upload your Academic Regulations PDF to start.")
    st.stop()

# --- LOGIC START ---
genai.configure(api_key=api_key)

# 1. Read the PDF
try:
    text = ""
    pdf_reader = PdfReader(uploaded_file)
    for page in pdf_reader.pages:
        text += page.extract_text()
except Exception as e:
    st.error(f"Error reading PDF: {e}")
    st.stop()

# 2. Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. User Input & AI Response
if prompt := st.chat_input("Ask about exam rules..."):
    # Show user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate AI answer
    try:
        # We use the correct model name here:
        model = genai.GenerativeModel('gemini-3-flash-preview')
        
        system_prompt = f"""
        You are an expert academic assistant. Use the text below to answer the student's question.
        
        RULES FROM PDF:
        {text}
        
        STUDENT QUESTION:
        {prompt}
        
        INSTRUCTIONS:
        1. Answer ONLY based on the text above.
        2. Do not predict grades.
        3. Keep it short and helpful.
        """
        
        with st.spinner("Thinking..."):
            response = model.generate_content(system_prompt)
            
            with st.chat_message("assistant"):
                st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
            
    except Exception as e:
        st.error(f"An error occurred: {e}")