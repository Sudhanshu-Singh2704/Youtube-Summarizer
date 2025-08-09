# common.py
import streamlit as st
from yt_dlp import YoutubeDL
from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled, VideoUnavailable
import imageio_ffmpeg
from groq import Groq  # Replace with your preferred LLM client if needed
import time

# Custom logger to suppress unnecessary warnings
class SuppressLogger:
    def debug(self, msg): 
        pass
    def warning(self, msg): 
        pass
    def error(self, msg): 
        pass

def fetch_video_details(url):
    """Fetch video metadata with improved error handling."""
    try:
        ydl_opts = {
            'quiet': True,
            'logger': SuppressLogger(),
            'format': 'best',
            'ffmpeg_location': imageio_ffmpeg.get_ffmpeg_exe(),
        }
        with YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=False)
    except Exception as e:
        st.error(f"❌ Failed to fetch video details: {str(e)}")
        return None

def fetch_transcript(video_url):
    """
    Fetch transcript for the given YouTube video URL.
    First, attempts to retrieve an English transcript.
    If not available, it lists all transcripts, picks one (manually created if available,
    otherwise generated) and translates it to English if needed.
    """
    try:
        # Extract the video ID from various YouTube URL formats.
        if "youtu.be/" in video_url:
            video_id = video_url.split("youtu.be/")[1].split("?")[0]
        elif "shorts/" in video_url:
            video_id = video_url.split("shorts/")[1].split("?")[0]
        else:
            video_id = video_url.split("v=")[1].split("&")[0]

        # First, try to fetch an English transcript directly.
        try:
            transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
            return transcript
        except NoTranscriptFound:
            # If no English transcript is found, list all available transcripts.
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            available_languages = [t.language_code for t in transcript_list]
            try:
                # Try to get a manually created transcript first.
                t = transcript_list.find_manually_created_transcript(available_languages)
            except NoTranscriptFound:
                # Otherwise, fall back to an auto-generated transcript.
                t = transcript_list.find_generated_transcript(available_languages)
            # If the transcript is not in English, translate it.
            if t.language_code.lower() != 'en':
                transcript = t.translate('en').fetch()
            else:
                transcript = t.fetch()
            return transcript
    except (TranscriptsDisabled, VideoUnavailable) as e:
        return str(e)
    except Exception as e:
        return f"Unknown error: {str(e)}"

def format_duration(seconds):
    """Convert seconds to minutes:seconds format."""
    return f"{int(seconds // 60)}m {int(seconds % 60)}s"

# --- LLM / Chat Functions ---

def initialize_client(api_key):
    """Initialize the Groq client (or your LLM client) with the provided API key."""
    return Groq(api_key=api_key)

def generate_video_summary(client, transcript_text):
    """Generate a concise summary from the video transcript."""
    summary_prompt_template = (
        "Summarize the following YouTube video transcript in a concise manner:\n\n"
        "{transcript}\n\nSummary:"
    )
    formatted_prompt = summary_prompt_template.format(transcript=transcript_text)
    completion = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "user", "content": formatted_prompt}],
        temperature=1,
        max_tokens=512,
        top_p=1,
        stream=False,
        stop=None,
    )
    summary = completion.choices[0].message.content.strip()
    return summary

def generate_chatbot_response(client, user_question):
    """
    Generate an assistant response based on the video summary and the user question.
    If no summary exists in session state, generate it from the transcript.
    """
    summary = st.session_state.get('video_summary', "")
    if not summary:
        transcript_text = st.session_state.get('transcript_text', "")
        if transcript_text:
            summary = generate_video_summary(client, transcript_text)
            st.session_state.video_summary = summary
        else:
            return "No transcript available. Please analyze a video first."

    chatbot_prompt_template = (
        "The following is a summary of a YouTube video: {summary}.\n"
        "You are an assistant that can provide more details based on this summary.\n"
        "User question: {question}\n"
        "Assistant response:"
    )
    formatted_prompt = chatbot_prompt_template.format(summary=summary, question=user_question)
    completion = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[{"role": "user", "content": formatted_prompt}],
        temperature=1,
        max_tokens=1024,
        top_p=1,
        stream=True,
        stop=None,
    )
    response = ""
    for chunk in completion:
        delta = chunk.choices[0].delta
        # Use getattr to safely retrieve content; if it returns None, replace with an empty string.
        content = getattr(delta, "content", "") or ""
        response += content
    return response


def display_typing_simulation(text, delay=0.008):
    """Simulate a typing effect for the assistant's response."""
    response_placeholder = st.empty()
    displayed_text = ""
    for char in text:
        displayed_text += char
        response_placeholder.markdown(displayed_text + "▌")
        time.sleep(delay)
    response_placeholder.markdown(displayed_text)

def display_download_button(content, file_name):
    """Display a download button for the assistant's response."""
    if st.download_button(
        label="📥 Download Response",
        data=content,
        file_name=file_name,
        mime="text/plain",
        icon=":material/download:"
    ):
        st.toast("Response downloaded successfully!", icon="✅")

