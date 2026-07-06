import streamlit as st
import os
import subprocess
from openai import OpenAI

# Page Setup
st.set_page_config(page_title="AI Subtitle Generator", page_icon="🎬", layout="centered")
st.title("🎬 AI Auto-Subtitle Generator")
st.write("Apni video upload karein aur AI se automatic subtitles lagayein!")

# API Key aur Video Input
api_key = st.text_input("Enter OpenAI API Key", type="password")
uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "mov", "avi"])

if uploaded_file and api_key:
    if st.button("Generate Subtitles 🔥"):
        client = OpenAI(api_key=api_key)
        
        with st.spinner("Processing... Thoda samay lag sakta hai."):
            input_path = "temp_input.mp4"
            with open(input_path, "wb") as f:
                f.write(uploaded_file.read())
                
            try:
                # 1. Extract Audio
                st.text("🎵 Audio extract ho raha hai...")
                audio_path = "temp_audio.mp3"
                
                # static_ffmpeg ka use karke process run karna
                subprocess.run(['static_ffmpeg', '-y', '-i', input_path, '-q:a', '0', '-map', 'a', audio_path], check=True)
                
                # 2. Whisper Transcription
                st.text("🤖 AI Transcribe kar raha hai...")
                with open(audio_path, "rb") as audio_file:
                    srt_data = client.audio.transcriptions.create(
                        file=audio_file, model="whisper-1", response_format="srt"
                    )
                
                srt_path = "temp_subs.srt"
                with open(srt_path, "w", encoding="utf-8") as f:
                    f.write(srt_data)
                
                # 3. Burn Subtitles
                st.text("📝 Subtitles video par lagaye ja rahe hain...")
                output_path = "output_subtitled.mp4"
                
                ffmpeg_cmd = [
                    'static_ffmpeg', '-y', '-i', input_path, 
                    '-vf', f"subtitles={srt_path}", 
                    '-c:a', 'copy', output_path
                ]
                subprocess.run(ffmpeg_cmd, check=True)
                
                st.success("✅ Video Ready!")
                with open(output_path, "rb") as file:
                    st.download_button(label="📥 Download Video", data=file, file_name="subtitled.mp4", mime="video/mp4")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
            finally:
                for f in [input_path, "temp_audio.mp3", "temp_subs.srt", "output_subtitled.mp4"]:
                    if os.path.exists(f): os.remove(f)
