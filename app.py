import streamlit as st
import os
import google.generativeai as genai
from rag_engine import get_pdf_text, get_text_chunks, get_vector_store, user_input

# --- Streamlit Page Configuration ---
st.set_page_config(page_title="NHAI Sahayak", page_icon="🛣️")

st.title("NHAI Sahayak: Your AI Highway Assistant 🛣️")
st.write("Ask questions about NHAI policies, tenders, or reports.")

# --- API Key Configuration ---
# For deployment, use Streamlit's secrets management
try:
    # Attempt to get the key from Streamlit secrets
    api_key = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    # Fallback for local development
    st.warning("GOOGLE_API_KEY not found in Streamlit secrets. Please add it.")
    api_key = st.text_input("Enter your Google API Key:", type="password")
    if api_key:
        genai.configure(api_key=api_key)

# --- Sidebar for Document Processing ---
with st.sidebar:
    st.header("📄 Document Processing")
    pdf_docs = st.file_uploader("Upload your PDF files here", accept_multiple_files=True, type="pdf")

    if st.button("Process Documents"):
        if pdf_docs:
            with st.spinner("Processing documents... this may take a moment."):
                # 1. Extract text
                raw_text = get_pdf_text(pdf_docs)

                # 2. Split into chunks
                text_chunks = get_text_chunks(raw_text)

                # 3. Create and save vector store
                get_vector_store(text_chunks)

            st.success("✅ Documents processed successfully!")
            st.info("You can now ask questions in the main chat area.")
        else:
            st.error("Please upload at least one PDF file.")

# --- Main Chat Interface ---
st.header("💬 Chat with your Documents")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Ask a question about your documents..."):
    # Check if documents have been processed
    if not os.path.exists("faiss_index"):
        st.warning("Please upload and process documents first using the sidebar.")
    else:
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Get the assistant's response
        with st.spinner("Thinking..."):
            response = user_input(prompt)

        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            st.markdown(response)
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})