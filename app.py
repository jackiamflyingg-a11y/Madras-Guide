import streamlit as st
import requests
from PIL import Image
import io
import datetime
import random
import streamlit.components.v1 as components

# ---------- Streamlit Config ----------
st.set_page_config(page_title="Madras Guide", layout="centered")

# ---------- Custom Vintage Styling ----------
st.markdown(
    """
    <style>
    @import url('https://googleapis.com');
    .stApp { background-color: #FFCB05; font-family: 'Playfair Display', serif; }
    .main-title { text-align: center; color: #2D2926; font-size: 3.5rem; font-weight: 900; text-transform: uppercase; letter-spacing: 5px; margin-top: -40px; }
    .main-subtitle { text-align: center; font-style: italic; color: #444; font-size: 1.1rem; margin-top: -10px; }
    .result-card { background-color: rgba(255, 255, 255, 0.3); padding: 25px; border-radius: 10px; border: 2px solid #2D2926; margin-top: 20px; }
    .stFileUploader section { background-color: rgba(255, 255, 255, 0.2); border: 1px dashed #2D2926; }
    </style>
    """,
    unsafe_allow_html=True
)

# --- Dynamic Sidebar: Archive Index ---
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #2D2926;'>🏛️ ARCHIVE INDEX</h2>", unsafe_allow_html=True)
    today = datetime.datetime.now()
    st.markdown(f"<p style='text-align: center; font-weight: bold;'>{today.strftime('%B %d')}</p>", unsafe_allow_html=True)
    st.markdown("---")

    # FIX: Today in History logic
    if today.month == 4 and today.day == 5:
        st.markdown("### ⚓ National Maritime Day")
        st.info("Today is National Maritime Day. Chennai Port (1881) is one of India's oldest artificial ports.")
    elif today.month == 8 and today.day == 22:
        st.markdown("### 🎂 Madras Day")
        st.info("Happy Birthday, Chennai! Founded on this day in 1639.")
    else:
        st.markdown("### 📜 Ancient Roots")
        st.info("Mylapore and Triplicane were Roman trade ports long before 1639.")

    st.markdown("---")
    st.markdown("### 💡 Did You Know?")
    st.success("Marina Beach is the 2nd longest natural urban beach in the world.")

# --- Main Page Layout ---
st.markdown('<h1 class="main-title">Madras Guide</h1>', unsafe_allow_html=True)
st.markdown('<p class="main-subtitle">Consult the Archives. Provide a photograph to uncover the city\'s heritage.</p>', unsafe_allow_html=True)
st.markdown('<hr style="border: 1px solid #2D2926; width: 60%; margin: auto; margin-bottom: 30px;">', unsafe_allow_html=True)

display_area = st.empty()
uploaded_file = st.file_uploader("Choose a photograph...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    try:
        image = Image.open(uploaded_file).convert("RGB")
        with display_area.container():
            st.image(image, caption="Previewing Photograph...", use_container_width=True)
            st.divider()

        with st.spinner("Consulting the archives..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
            response = requests.post("http://localhost:8000/process-image", files=files)
            data = response.json()

        if "error" in data:
            st.error(data["error"])
        else:
            current_time = datetime.datetime.now().strftime("%B %d, %Y")
            with display_area.container():
                st.image(image, caption="Archive Match Verified", use_container_width=True)
                st.markdown(f"""
                    <div class="result-card">
                        <h3 style="margin-top:0;">Best Match</h3>
                        <p style='font-size: 26px; font-weight: bold;'>{data['best_match']}</p>
                        <hr style='border: 1px solid #2D2926;'>
                        <h3>Historical Record</h3>
                        <p style='font-size: 18px; line-height: 1.6;'>{data['rag_description']}</p>
                    </div>
                """, unsafe_allow_html=True)

                # --- ARCHIVAL PRINT COMPONENT ---
                cert_html = f"""
                <div style="display: flex; justify-content: center; margin-top: 20px;">
                    <button id="printBtn" style="background-color:#2D2926; color:#FFCB05; padding:10px 25px; border:none; border-radius:5px; font-family:serif; font-weight:bold; cursor:pointer; text-transform:uppercase; letter-spacing:2px;">
                        🖨️ Print Archive Entry
                    </button>
                </div>
                <script>
                document.getElementById('printBtn').addEventListener('click', function() {{
                    const printWindow = window.open('', '_blank');
                    printWindow.document.write(`
                        <html>
                            <head>
                                <style>
                                    @import url('https://googleapis.com');
                                    body {{ padding: 20px; background: white; }}
                                    .outer-border {{ border: 4px double #2D2926; padding: 10px; height: 95vh; box-sizing: border-box; }}
                                    .inner-border {{ border: 1px solid #2D2926; padding: 50px; height: 100%; position: relative; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; text-align: center; }}
                                    .seal {{ position: absolute; top: 30px; right: 30px; width: 100px; height: 100px; border: 1px solid #2D2926; border-radius: 50%; display: flex; align-items: center; justify-content: center; transform: rotate(-15deg); font-family: serif; font-weight: bold; font-size: 10px; }}
                                    h1 {{ font-family: 'Playfair Display', serif; font-size: 36px; letter-spacing: 6px; margin-bottom: 0; }}
                                    .subtitle {{ font-family: 'Lora', serif; font-style: italic; font-size: 16px; margin-top: 5px; }}
                                    .divider {{ width: 60%; border-top: 1px solid #2D2926; margin: 30px 0; }}
                                    .match-title {{ font-family: 'Playfair Display', serif; font-size: 30px; margin-bottom: 20px; font-weight: 700; }}
                                    .record-text {{ font-family: 'Lora', serif; font-size: 16px; line-height: 1.8; text-align: justify; color: #333; }}
                                    footer {{ position: absolute; bottom: 30px; font-family: 'Lora', serif; font-style: italic; font-size: 12px; border-top: 1px dashed #ccc; width: 80%; padding-top: 15px; }}
                                </style>
                            </head>
                            <body>
                                <div class="outer-border">
                                    <div class="inner-border">
                                        <div class="seal">MADRAS<br>HERITAGE<br>ARCHIVE</div>
                                        <h1>MADRAS GUIDE</h1>
                                        <p class="subtitle">Official Heritage Archive Record</p>
                                        <div class="divider"></div>
                                        <div class="match-title">{data['best_match']}</div>
                                        <div class="record-text">{data['rag_description']}</div>
                                        <footer>
                                            Authenticated via Digital Repository on {current_time}<br>
                                            Reference ID: MG-2026-ARCHIVE
                                        </footer>
                                    </div>
                                </div>
                                <script>
                                    window.onload = function() {{ 
                                        window.print(); 
                                        setTimeout(() => {{ window.close(); }}, 500); 
                                    }};
                                <\/script>
                            </body>
                        </html>
                    `);
                    printWindow.document.close();
                }});
                </script>
                """
                components.html(cert_html, height=120)
    except Exception as e:
        st.error(f"Error: {e}")
