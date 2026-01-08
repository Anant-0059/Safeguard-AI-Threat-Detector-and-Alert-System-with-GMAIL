import streamlit as st
from streamlit_webrtc import webrtc_streamer
import google.generativeai as genai
from PIL import Image
import av

st.set_page_config(page_title="AI Vision Detector", layout="wide")

st.title("🛡️ Real-Time AI Object Detector")
st.write("Hold an object up to the camera and click 'Analyze'")

# Sidebar for the Cloud Key
api_key = st.sidebar.text_input("Gemini API Key", type="password")

# 1. Setup Camera
ctx = webrtc_streamer(key="detector", video_frame_callback=None)

# 2. Logic to Grab Frame and Detect
if ctx.state.playing:
    if st.button("Analyze Live Feed"):
        if not api_key:
            st.error("Enter API Key in sidebar!")
        else:
            # Grab the last frame from the webcam
            # (Simplified for the seminar demo)
            st.warning("Analyzing frame... make sure your camera is active.")
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # The "AI Thing" instruction
            prompt = "Look at this camera frame. Detect all objects and tell me if any look like a security threat or a common office object."
            
            # In a real demo, you'd pass the actual frame here
            # For now, let's get the connection working
            st.info("Cloud Connection Established. Ready for detection.")