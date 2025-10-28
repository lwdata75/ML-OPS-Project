"""
Streamlit Web Application for Plant Classification
Clean and simple version with robust error handling
"""

import streamlit as st
import requests
from PIL import Image
import io
import time
import json
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Plant Classifier",
    page_icon="🌿",
    layout="wide"
)

# API Configuration
API_URL = "http://localhost:8000"


def check_api():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def predict_image(image_file):
    """Send image to API for prediction"""
    try:
        # Reset file pointer
        image_file.seek(0)
        
        # Prepare the file for upload
        files = {'file': (image_file.name, image_file, 'image/jpeg')}
        
        # Make request
        response = requests.post(f"{API_URL}/predict", files=files, timeout=10)
        
        if response.status_code == 200:
            return True, response.json()
        else:
            error_data = response.json() if response.headers.get('content-type') == 'application/json' else {'error': response.text}
            return False, error_data
    except Exception as e:
        return False, {'error': str(e)}


# Header
st.title("🌿 Plant Classification App")
st.markdown("Upload an image to classify it as **Dandelion** 🌼 or **Grass** 🌱")

# Check API status
with st.sidebar:
    st.header("API Status")
    if check_api():
        st.success("✅ API Connected")
    else:
        st.error("❌ API Offline")
        st.info("Start the API with:\n```bash\npython run_api.py\n```")
        st.stop()
    
    st.markdown("---")
    st.header("About")
    st.markdown("""
    This app uses a ResNet34 model to classify plant images.
    
    **Classes:**
    - 🌼 Dandelion
    - 🌱 Grass
    """)

# Main content
col1, col2 = st.columns(2)

with col1:
    st.subheader("📤 Upload Image")
    
    uploaded_file = st.file_uploader(
        "Choose an image",
        type=['jpg', 'jpeg', 'png'],
        help="Upload a plant image (JPG or PNG)"
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
        
        st.markdown(f"**Size:** {image.size[0]} x {image.size[1]} px")

with col2:
    st.subheader("🔍 Results")
    
    if uploaded_file:
        if st.button("Classify Image", type="primary", use_container_width=True):
            with st.spinner("Analyzing image..."):
                success, result = predict_image(uploaded_file)
                
                if success:
                    # Show prediction
                    prediction = result['prediction']
                    confidence = result['confidence']
                    
                    emoji = "🌼" if prediction == "dandelion" else "🌱"
                    
                    st.success(f"## {emoji} {prediction.upper()}")
                    st.metric("Confidence", f"{confidence:.1%}")
                    st.progress(confidence)
                    
                    # Show all probabilities
                    st.markdown("---")
                    st.markdown("**All Probabilities:**")
                    for pred in result['all_predictions']:
                        col_a, col_b = st.columns([3, 1])
                        with col_a:
                            emoji_class = "🌼" if pred['class'] == "dandelion" else "🌱"
                            st.write(f"{emoji_class} {pred['class'].capitalize()}")
                        with col_b:
                            st.write(f"{pred['confidence']:.1%}")
                    
                    # Performance
                    st.markdown("---")
                    st.caption(f"⏱️ Inference time: {result['prediction_time_ms']:.0f}ms")
                    
                else:
                    st.error("❌ Prediction Failed")
                    if 'detail' in result:
                        st.error(result['detail'])
                    elif 'error' in result:
                        st.error(result['error'])
                    
                    with st.expander("Debug Info"):
                        st.json(result)
    else:
        st.info("Upload an image to get started")

# Footer
st.markdown("---")
st.caption("Plant Classification API v1.0 | FastAI ResNet34")
