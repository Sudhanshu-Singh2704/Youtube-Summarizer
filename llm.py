# chatbot.py
import streamlit as st
from common import initialize_client, generate_video_summary, generate_chatbot_response, display_typing_simulation, display_download_button

def display_chat(client):
    st.markdown("### Chat with the Video Summary")
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    container = st.container()
    
    # Display previous chat messages.
    with container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.chat_message("user").markdown(message["content"])
            else:
                st.chat_message("assistant").markdown(message["content"])
    
    user_input = st.chat_input("Type your query here...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with container:
            st.chat_message("user").markdown(user_input)
            with st.chat_message("assistant"):
                try:
                    assistant_response = generate_chatbot_response(client, user_input)
                    display_typing_simulation(assistant_response)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_response})
                    file_name = st.session_state.get('summary_file_name', "response.txt")
                    display_download_button(assistant_response, file_name)
                except Exception as e:
                    st.error(f"Error generating response: {e}")

def main():
    st.set_page_config(page_title="Chat Assistant", page_icon="💬", layout="wide")
    st.title("💬 Chat Assistant")
    
    st.sidebar.header("LLM Configuration")
    api_key = st.sidebar.text_input("Groq API Key", type="password")
    st.sidebar.checkbox("Show Chat Prompt", value=True, key="show_prompt")
    
    # Check that an API key exists and (optionally) that a transcript/summary is loaded.
    if api_key:
        client = initialize_client(api_key)
        # If there's no video summary yet, you might choose to generate one here automatically.
        if not st.session_state.get('video_summary', ""):
            transcript_text = st.session_state.get('transcript_text', "")
            if transcript_text:
                with st.spinner("Generating video summary..."):
                    summary = generate_video_summary(client, transcript_text)
                    st.session_state.video_summary = summary
                    st.success("Summary generated!")
            else:
                st.info("No transcript available. Please load a video on the main page first.")
        display_chat(client)
    else:
        st.info("Please enter your Groq API Key in the sidebar to start.")
        
    # OPTIONAL: You can add a navigation button here if desired.
    if st.button("Go to Chat Assistant"):
        st.session_state.current_page = "chat"
        st.experimental_rerun()

if __name__ == "__main__":
    main()
