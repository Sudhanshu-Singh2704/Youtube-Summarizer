# YouTube Video Summarizer & Chat Assistant

An interactive Streamlit app that analyzes YouTube videos by extracting their transcripts, generating concise summaries using a Large Language Model (LLM), and providing a conversational chat interface for deeper exploration of the content.

---

## Features

- **Video Analysis**: Fetch video metadata (title, channel, duration, views, thumbnail) and transcript from any YouTube URL.  
- **Transcript Viewer & Download**: View full or partial video transcripts with options to download them as text files.  
- **Automated Summarization**: Generate concise video summaries using a powerful LLM (Groq API).  
- **Chat Assistant**: Engage in an interactive chat with the LLM based on the video summary, asking questions or clarifying details.  
- **Typing Animation & Downloadable Responses**: Enhanced user experience with typing simulation and downloadable assistant answers.

---

## Technologies Used

- **Python & Streamlit**: For building the interactive web interface.  
- **yt-dlp**: To fetch YouTube video details without downloading the video.  
- **youtube-transcript-api**: To retrieve video transcripts reliably.  
- **imageio-ffmpeg**: For handling video processing dependencies.  
- **Groq LLM Client**: To generate summaries and chat responses using a state-of-the-art language model.

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sudhanshu_singh2704/Youtube-Summarizer.git
cd Youtube-Summarizer
