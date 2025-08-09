# youtube_summarizer.py
import streamlit as st
from common import (
    fetch_video_details,
    fetch_transcript,
    format_duration,
    initialize_client,
    generate_video_summary,
    generate_chatbot_response,
    display_typing_simulation,
    display_download_button
)

def video_analysis_section():
    st.header("Video Analysis")
    st.markdown("Enter a YouTube URL to analyze the video and fetch its transcript details.")
    url = st.text_input("Enter YouTube URL:", placeholder="https://www.youtube.com/...")
    
    if url:
        with st.spinner("Analyzing video..."):
            details = fetch_video_details(url)
        if details:
            col1, col2 = st.columns([1, 3])
            with col1:
                st.image(details.get('thumbnail'), use_container_width=True)
            with col2:
                st.subheader(details['title'])
                st.markdown(f"""
                    - **Channel:** {details['uploader']}
                    - **Duration:** {format_duration(details['duration'])}
                    - **Upload Date:** {details.get('upload_date', 'N/A')}
                    - **Views:** {details.get('view_count', 'N/A'):,}
                """)
                st.caption("Description:")
                st.markdown(f'<div style="font-size:0.9rem; color:#666;">{details["description"][:400]}...</div>', unsafe_allow_html=True)
            st.divider()
            st.subheader("Transcript Analysis")
            transcript = fetch_transcript(url)
            if isinstance(transcript, list):
                transcript_text = "\n".join([f"{entry['start']:.2f}s: {entry['text']}" for entry in transcript])
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        label="Download Full Transcript",
                        data=transcript_text,
                        file_name=f"transcript_{details['title'][:20]}.txt",
                        help="Download transcript as a text file"
                    )
                with col2:
                    with st.expander("View First 10 Entries"):
                        for entry in transcript[:10]:
                            st.markdown(f"`{entry['start']:.2f}s:` {entry['text']}")
                st.markdown(f"""
                    **Transcript Statistics:**
                    - Total entries: {len(transcript)}
                    - Duration: {transcript[-1]['start']:.2f}s
                    - Average speed: {len(transcript)/transcript[-1]['start']:.2f} entries/second
                """)
                # Save transcript text into session state for further processing.
                st.session_state.transcript_text = transcript_text
            elif transcript:
                st.error(transcript)
            else:
                st.info("No transcript available for this video.")
        else:
            st.error("Unable to fetch video details.")

def chat_assistant_section():
    st.header("Chat Assistant")
    st.markdown("Interact with the video summary below. Please enter your Groq API Key in the sidebar to enable chat.")
    api_key = st.sidebar.text_input("Groq API Key", type="password")
    
    if api_key:
        client = initialize_client(api_key)
        # Generate video summary if not already stored.
        if not st.session_state.get("video_summary", ""):
            transcript_text = st.session_state.get("transcript_text", "")
            if transcript_text:
                with st.spinner("Generating video summary..."):
                    summary = generate_video_summary(client, transcript_text)
                    st.session_state.video_summary = summary
                    st.success("Video summary generated!")
            else:
                st.info("Please analyze a video first to load a transcript.")
        if st.session_state.get("video_summary", ""):
            st.subheader("Video Summary")
            st.write(st.session_state.video_summary)
            st.divider()
            st.markdown("### Chat with the Video Summary")
            if "messages" not in st.session_state:
                st.session_state.messages = []
            container = st.container()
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
                        except Exception as e:
                            st.error(f"Error generating response: {e}")
    else:
        st.info("Please enter your Groq API Key in the sidebar to enable chat.")

def main():
    st.set_page_config(page_title="YouTube Summarizer", layout="wide")
    st.sidebar.title("YouTube Summarizer")
    st.sidebar.markdown("This app analyzes YouTube videos and provides an interactive chat interface using an LLM.")
    
    video_analysis_section()
    st.divider()
    chat_assistant_section()

if __name__ == "__main__":
    main()

