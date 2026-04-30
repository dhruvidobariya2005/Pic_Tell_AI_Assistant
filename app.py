import streamlit as st
from PIL import Image
import os
from gtts import gTTS
import io
import base64
import streamlit.components.v1 as components

from model import generate_caption
from database import create_table, insert_data, connect_db, clear_history, delete_element

create_table()

st.set_page_config(page_title="PicTell AI - Scan & Describe", page_icon="📸", layout="wide")

# Custom CSS for Light PicTell Aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #202123;
    }

    [data-testid="stSidebar"] {
        background-color: #f9f9f9;
        border-right: 1px solid rgba(0,0,0,0.05);
    }

    [data-testid="stAppViewContainer"] {
        background-color: #ffffff;
    }

    /* Minimalist Sidebar Library */
    .history-item {
        padding: 10px;
        border-radius: 6px;
        margin-bottom: 5px;
        background: #ffffff;
        border: 1px solid rgba(0,0,0,0.05);
        font-size: 14px;
        color: #202123;
    }

    /* Centered Main Content */
    .main-container {
        max-width: 800px;
        margin: 0 auto;
        padding-top: 50px;
    }

    /* Chat-like upload box */
    div[data-testid="stFileUploader"] {
        border: 1px solid rgba(0,0,0,0.1) !important;
        background-color: #f7f7f8 !important;
        border-radius: 12px !important;
        padding: 20px !important;
    }

    /* PicTell bubble for results */
    .chat-bubble {
        background-color: #f7f7f8;
        border-radius: 12px;
        padding: 20px;
        margin-top: 20px;
        border: 1px solid rgba(0,0,0,0.05);
        color: #202123;
    }

    /* Primary PicTell Green Button */
    div.stButton > button[kind="primary"] {
        background-color: #10a37f !important;
        color: white !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 500 !important;
    }
    
    /* Secondary Sidebar Buttons */
    div.stSidebar [data-testid="stButton"] button {
        background-color: white !important;
        border: 1px solid rgba(0,0,0,0.1) !important;
        color: #202123 !important;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar: PicTell Library
with st.sidebar:
    st.title("📂 PicTell Library")
    if st.button("➕ New Scan", key="new_scan"):
        st.rerun()
    
    st.divider()
    
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, path, caption FROM images ORDER BY id DESC LIMIT 15")
        rows = cursor.fetchall()
        conn.close()
        
        if rows:
            for item_id, path, caption in rows:
                if os.path.exists(path):
                    with st.expander(f"📷 {caption[:30]}...", expanded=False):
                        st.image(path, use_container_width=True)
                        st.caption(caption)
                        if st.button("🗑️ Remove", key=f"del_{item_id}", use_container_width=True):
                            delete_element(item_id)
                            try: os.remove(path)
                            except: pass
                            st.rerun()
        else:
            st.info("Your library is empty.")
    except Exception as e:
        st.error("Library error.")

# Main Body
st.markdown('<div class="main-container">', unsafe_allow_html=True)

st.title("PicTell AI Assistant")
st.write("Scan an image and I'll tell you what's inside!")

uploaded_file = st.file_uploader("Drop an image here...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    
    display_img = image.copy()
    w, h = display_img.size
    min_dim = min(w, h)
    left = (w - min_dim) / 2
    top = (h - min_dim) / 2
    right = (w + min_dim) / 2
    bottom = (h + min_dim) / 2
    display_img = display_img.crop((left, top, right, bottom))
    
    st.image(display_img, width=400)
    
    if st.button("✨ Identify Image", type="primary"):
        with st.spinner("Analyzing..."):
            try:
                caption = generate_caption(uploaded_file)
                
                try:
                    tts = gTTS(text=caption, lang='en')
                    audio_fp = io.BytesIO()
                    tts.write_to_fp(audio_fp)
                    audio_fp.seek(0)
                    audio_bytes = audio_fp.read()
                    audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
                    
                    html_content = f"""
                    <div style="background: #f7f7f8; color: #202123; padding: 24px; border-radius: 12px; font-family: 'Inter', sans-serif; display: flex; align-items: flex-start; justify-content: space-between; border: 1px solid rgba(0, 0, 0, 0.05); box-shadow: 0 4px 6px rgba(0,0,0,0.02);">
                        <div style="flex: 1;">
                            <strong style="color: #10a37f; display: block; margin-bottom: 8px;">PicTell Insight:</strong>
                            <span style="font-size: 16px; line-height: 1.6;">{caption}</span>
                        </div>
                        <span style="font-size: 28px; cursor: pointer; margin-left: 20px; transition: opacity 0.2s;" onmouseover="this.style.opacity='0.7'" onmouseout="this.style.opacity='1'" onclick="new Audio('data:audio/mp3;base64,{audio_base64}').play()" title="Listen to response">🔊</span>
                    </div>
                    """
                    components.html(html_content, height=180)
                except Exception as e:
                    st.success(caption)
                
                os.makedirs('uploads', exist_ok=True)
                save_path = os.path.join('uploads', uploaded_file.name)
                with open(save_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                insert_data(save_path, caption)
                
            except Exception as e:
                st.error(f"Error: {e}")

st.markdown('</div>', unsafe_allow_html=True)
