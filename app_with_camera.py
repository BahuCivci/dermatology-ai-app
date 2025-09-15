import streamlit as st
import cv2
import numpy as np
from PIL import Image
import os
import json
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
import av
import tempfile

# Import our simplified modules
import sys
sys.path.append('src')
from skin_analyzer_simple import SimpleSkinAnalyzer
from scientific_info import SkinConditionDatabase

# Configure Streamlit page
st.set_page_config(
    page_title="AI Dermatology Skin Analyzer",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #4ECDC4;
        margin: 1rem 0;
    }
    
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    
    .camera-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2196f3;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'captured_image' not in st.session_state:
    st.session_state.captured_image = None
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = None

@st.cache_resource
def load_analyzer():
    """Load the simplified skin analyzer with caching"""
    return SimpleSkinAnalyzer()

@st.cache_resource
def load_scientific_db():
    """Load scientific database with caching"""
    return SkinConditionDatabase()

class CameraProcessor:
    """Process camera frames for face detection and capture"""
    
    def __init__(self):
        self.captured_frame = None
        self.face_detected = False
        
    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        
        # Simple face detection for preview
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Load face cascade if available
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            face_cascade = cv2.CascadeClassifier(cascade_path)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(img, 'Face Detected', (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                self.face_detected = True
            
            if len(faces) == 0:
                self.face_detected = False
                # Add instruction text
                cv2.putText(img, 'Position your face in the frame', (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
        except Exception as e:
            # If face detection fails, just show the frame
            cv2.putText(img, 'Camera Ready', (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return av.VideoFrame.from_ndarray(img, format="bgr24")
    
    def capture_frame(self, frame):
        """Capture the current frame"""
        if frame is not None:
            img = frame.to_ndarray(format="bgr24")
            self.captured_frame = img
            return True
        return False

def main():
    # Header
    st.markdown('<h1 class="main-header">🔬 AI Dermatology Skin Analyzer</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box">
    <h3>Welcome to AI-Powered Skin Analysis</h3>
    <p>This application uses computer vision to analyze skin conditions including acne, dark spots, and texture issues. You can either upload a photo or use your camera to take a picture for analysis.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize components
    try:
        analyzer = load_analyzer()
        science_db = load_scientific_db()
    except Exception as e:
        st.error(f"Error initializing components: {e}")
        return
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.selectbox("Choose a section:", [
        "📸 Skin Analysis",
        "📚 Scientific Information", 
        "📊 Skin Health Education",
        "🔬 About the Technology"
    ])
    
    if page == "📸 Skin Analysis":
        skin_analysis_page(analyzer, science_db)
    elif page == "📚 Scientific Information":
        scientific_info_page(science_db)
    elif page == "📊 Skin Health Education":
        education_page(science_db)
    elif page == "🔬 About the Technology":
        technology_page()

def skin_analysis_page(analyzer, science_db):
    """Main skin analysis interface with camera support"""
    st.header("📸 Capture or Upload Your Photo")
    
    # Create tabs for different input methods
    tab1, tab2 = st.tabs(["📱 Use Camera", "📁 Upload File"])
    
    with tab1:
        camera_capture_interface(analyzer, science_db)
    
    with tab2:
        file_upload_interface(analyzer, science_db)

def camera_capture_interface(analyzer, science_db):
    """Camera capture interface"""
    st.markdown("""
    <div class="camera-box">
    <h4>📱 Camera Capture</h4>
    <p>Use your device's camera to take a photo for skin analysis. Make sure you have good lighting and your face is clearly visible.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Camera instructions
        st.markdown("""
        **📋 Camera Guidelines:**
        1. Allow camera access when prompted
        2. Position your face in the center of the frame
        3. Ensure good, even lighting
        4. Remove makeup if possible
        5. Look directly at the camera
        6. Click "Capture Photo" when ready
        """)
        
        # WebRTC camera streamer
        processor = CameraProcessor()
        
        webrtc_ctx = webrtc_streamer(
            key="skin-analyzer-camera",
            mode=WebRtcMode.SENDRECV,
            video_processor_factory=lambda: processor,
            media_stream_constraints={"video": True, "audio": False},
            rtc_configuration=RTCConfiguration(
                {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
            )
        )
        
        # Capture button
        if st.button("📸 Capture Photo", type="primary"):
            if webrtc_ctx.video_processor:
                if hasattr(webrtc_ctx.video_processor, 'captured_frame') and webrtc_ctx.video_processor.captured_frame is not None:
                    # Save captured frame
                    captured_img = webrtc_ctx.video_processor.captured_frame
                    
                    # Convert BGR to RGB for display
                    captured_img_rgb = cv2.cvtColor(captured_img, cv2.COLOR_BGR2RGB)
                    st.session_state.captured_image = captured_img_rgb
                    
                    st.success("📸 Photo captured successfully!")
                    st.image(captured_img_rgb, caption="Captured Photo", use_column_width=True)
                    
                    # Analyze button
                    if st.button("🔍 Analyze Captured Photo", type="primary"):
                        analyze_captured_image(captured_img, analyzer, science_db)
                else:
                    st.warning("No frame captured. Make sure your camera is working and try again.")
            else:
                st.warning("Camera not ready. Please wait for the camera to initialize.")
    
    with col2:
        st.markdown("""
        <div class="info-box">
        <h4>💡 Camera Tips</h4>
        <ul>
            <li>Use natural light or bright indoor lighting</li>
            <li>Avoid shadows on your face</li>
            <li>Keep the camera steady</li>
            <li>Make sure your face fills most of the frame</li>
            <li>Clean your camera lens for clarity</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Display captured image if available
        if st.session_state.captured_image is not None:
            st.markdown("**Last Captured Photo:**")
            st.image(st.session_state.captured_image, use_column_width=True)
            
            if st.button("🔄 Analyze Again"):
                # Convert RGB back to BGR for analysis
                bgr_image = cv2.cvtColor(st.session_state.captured_image, cv2.COLOR_RGB2BGR)
                analyze_captured_image(bgr_image, analyzer, science_db)

def file_upload_interface(analyzer, science_db):
    """File upload interface"""
    st.markdown("""
    <div class="info-box">
    <h4>📁 File Upload</h4>
    <p>Upload a clear photo of your face for analysis. Supported formats: PNG, JPG, JPEG</p>
    </div>
    """, unsafe_allow_html=True)
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=['png', 'jpg', 'jpeg'],
        help="Upload a clear, well-lit photo of your face for best results"
    )
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.markdown("""
        <div class="info-box">
        <h4>📋 Photo Guidelines</h4>
        <ul>
            <li>Use good natural or bright lighting</li>
            <li>Face the camera directly</li>
            <li>Remove makeup if possible</li>
            <li>Avoid shadows on face</li>
            <li>High resolution preferred</li>
            <li>Neutral expression works best</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
    
    if uploaded_file is not None:
        with col1:
            # Display uploaded image
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_column_width=True)
            
            # Analysis button
            if st.button("🔍 Analyze Uploaded Photo", type="primary"):
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                    image.save(tmp_file.name)
                    analyze_uploaded_image(tmp_file.name, analyzer, science_db)
                    os.unlink(tmp_file.name)  # Clean up temp file

def analyze_captured_image(image_array, analyzer, science_db):
    """Analyze image captured from camera"""
    with st.spinner("Analyzing your captured photo... This may take a few moments."):
        try:
            # Save array as temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                # Convert BGR to RGB if needed and save
                if len(image_array.shape) == 3 and image_array.shape[2] == 3:
                    cv2.imwrite(tmp_file.name, image_array)
                    
                    # Perform analysis
                    results = analyzer.comprehensive_analysis(tmp_file.name)
                    st.session_state.analysis_results = results
                    
                    # Display results
                    display_analysis_results(results, analyzer, science_db, tmp_file.name)
                    
                    # Clean up temp file
                    os.unlink(tmp_file.name)
                else:
                    st.error("Invalid image format captured")
                    
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            st.info("Please try capturing another photo or check camera permissions.")

def analyze_uploaded_image(image_path, analyzer, science_db):
    """Analyze uploaded image file"""
    with st.spinner("Analyzing your uploaded photo... This may take a few moments."):
        try:
            # Perform analysis
            results = analyzer.comprehensive_analysis(image_path)
            st.session_state.analysis_results = results
            
            # Display results
            display_analysis_results(results, analyzer, science_db, image_path)
            
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            st.info("Please try with a different image or check that your face is clearly visible.")

def display_analysis_results(results, analyzer, science_db, image_path):
    """Display comprehensive analysis results"""
    st.header("📊 Analysis Results")
    
    if 'error' in results:
        st.error(f"❌ Analysis Error: {results['error']}")
        return
    
    if not results.get('face_detected'):
        st.markdown("""
        <div class="warning-box">
        <h4>⚠️ Face Not Detected</h4>
        <p>Please try again with a clearer image where your face is clearly visible and well-lit. Make sure:</p>
        <ul>
            <li>Your face takes up a good portion of the image</li>
            <li>Lighting is even across your face</li>
            <li>There are no obstructions (hair, hands, etc.)</li>
            <li>The image is not blurry</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Success message
    st.markdown("""
    <div class="success-box">
    <h4>✅ Face Successfully Detected and Analyzed</h4>
    <p>Analysis completed! Review your detailed results below.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for different result sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Overview", 
        "🔬 Detailed Analysis", 
        "📈 Skin Metrics", 
        "💡 Recommendations",
        "🖼️ Visual Analysis"
    ])
    
    with tab1:
        display_overview(results)
    
    with tab2:
        display_detailed_analysis(results, science_db)
    
    with tab3:
        display_skin_metrics(results)
    
    with tab4:
        display_recommendations(results, science_db)
    
    with tab5:
        display_visual_analysis(results, analyzer, image_path)

# Include all the display functions from the previous app_simple.py
def display_overview(results):
    """Display overview of analysis results"""
    st.subheader("📋 Quick Overview")
    
    skin_analysis = results.get('skin_analysis', {})
    issues = skin_analysis.get('issues', {})
    texture = skin_analysis.get('texture', {})
    overall_score = results.get('overall_score', 0.5)
    
    # Create metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        dark_spots_count = issues.get('dark_spots', {}).get('count', 0)
        st.metric("Dark Spots", dark_spots_count, 
                 help="Number of dark spots or potential blackheads detected")
    
    with col2:
        red_spots_count = issues.get('red_spots', {}).get('count', 0)
        st.metric("Red Areas", red_spots_count, 
                 help="Number of inflammatory or red areas detected")
    
    with col3:
        smoothness = texture.get('smoothness_score', 0)
        st.metric("Smoothness", f"{smoothness:.2f}", 
                 help="Skin texture smoothness score (0-1, higher is better)")
    
    with col4:
        uniformity = issues.get('tone_uniformity', {}).get('uniformity_score', 0)
        st.metric("Tone Uniformity", f"{uniformity:.2f}", 
                 help="Skin tone evenness score (0-1, higher is better)")
    
    # Overall skin health score
    st.subheader("🎯 Overall Skin Health Score")
    
    # Create a gauge chart
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = overall_score * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Skin Health Score (%)"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 40], 'color': "lightcoral"},
                {'range': [40, 60], 'color': "lightyellow"},
                {'range': [60, 80], 'color': "lightgreen"},
                {'range': [80, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)
    
    # Score interpretation
    if overall_score >= 0.8:
        st.success("🌟 Excellent skin health! Keep up your current routine.")
    elif overall_score >= 0.6:
        st.info("✅ Good skin health with room for improvement.")
    elif overall_score >= 0.4:
        st.warning("⚠️ Fair skin health. Consider the recommendations below.")
    else:
        st.error("❗ Skin health needs attention. Please review the detailed analysis.")

def display_detailed_analysis(results, science_db):
    """Display detailed analysis breakdown"""
    st.subheader("🔬 Detailed Skin Analysis")
    
    skin_analysis = results.get('skin_analysis', {})
    issues = skin_analysis.get('issues', {})
    texture = skin_analysis.get('texture', {})
    
    # Dark spots analysis
    st.write("### 🔵 Dark Spots Analysis")
    dark_spots = issues.get('dark_spots', {})
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Count:** {dark_spots.get('count', 0)}")
        st.write(f"**Severity:** {dark_spots.get('severity', 'unknown').title()}")
        
    with col2:
        if dark_spots.get('count', 0) > 0:
            st.write("**Possible causes:**")
            st.write("- Blackheads (open comedones)")
            st.write("- Post-inflammatory hyperpigmentation")
            st.write("- Natural skin variations")
            st.write("- Sebaceous filaments")

def display_skin_metrics(results):
    """Display skin metrics charts"""
    st.subheader("📈 Skin Health Metrics")
    
    skin_analysis = results.get('skin_analysis', {})
    issues = skin_analysis.get('issues', {})
    texture = skin_analysis.get('texture', {})
    
    # Create simple metrics display
    metrics_data = {
        'Metric': ['Dark Spots', 'Red Areas', 'Smoothness', 'Uniformity'],
        'Score': [
            max(0, 10 - issues.get('dark_spots', {}).get('count', 0)),
            max(0, 10 - issues.get('red_spots', {}).get('count', 0)),
            texture.get('smoothness_score', 0) * 10,
            issues.get('tone_uniformity', {}).get('uniformity_score', 0) * 10
        ]
    }
    
    fig = go.Figure(data=[
        go.Bar(x=metrics_data['Metric'], y=metrics_data['Score'],
               marker_color=['#ff6b6b', '#ffa726', '#66bb6a', '#42a5f5'])
    ])
    fig.update_layout(title="Skin Health Metrics", yaxis_title="Score (0-10)")
    st.plotly_chart(fig, use_container_width=True)

def display_recommendations(results, science_db):
    """Display personalized recommendations"""
    st.subheader("💡 Personalized Skincare Recommendations")
    
    recommendations = results.get('recommendations', [])
    
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            st.write(f"{i}. {rec}")
    else:
        st.info("No specific recommendations. Your skin analysis looks good!")

def display_visual_analysis(results, analyzer, image_path):
    """Display visual analysis"""
    st.subheader("🖼️ Visual Analysis")
    
    if os.path.exists(image_path):
        original_image = Image.open(image_path)
        st.image(original_image, caption="Analyzed Image", use_column_width=True)
        
        # Display detection summary
        issues = results.get('skin_analysis', {}).get('issues', {})
        dark_count = issues.get('dark_spots', {}).get('count', 0)
        red_count = issues.get('red_spots', {}).get('count', 0)
        
        st.info(f"**Analysis Summary**: Detected {dark_count} dark spots and {red_count} red areas.")

def scientific_info_page(science_db):
    """Simplified scientific info page"""
    st.header("📚 Scientific Information")
    st.info("Explore research-based information about skin health and conditions.")
    
    # Add basic scientific content here
    st.subheader("Common Skin Conditions")
    st.write("- **Acne**: Affects 85% of people aged 12-24")
    st.write("- **Hyperpigmentation**: Common in darker skin types")
    st.write("- **Texture issues**: Can be improved with proper care")

def education_page(science_db):
    """Simplified education page"""
    st.header("📊 Skin Health Education")
    st.info("Learn about maintaining healthy skin.")
    
    st.subheader("Basic Skincare Tips")
    st.write("1. Cleanse gently twice daily")
    st.write("2. Use sunscreen daily (SPF 30+)")
    st.write("3. Moisturize regularly")
    st.write("4. Stay hydrated")
    st.write("5. Get adequate sleep")

def technology_page():
    """Simplified technology page"""
    st.header("🔬 About the Technology")
    st.info("Learn about the AI and computer vision behind this app.")
    
    st.subheader("How It Works")
    st.write("1. **Face Detection**: OpenCV algorithms locate your face")
    st.write("2. **Image Analysis**: Computer vision analyzes skin texture and color")
    st.write("3. **Pattern Recognition**: AI identifies potential skin issues")
    st.write("4. **Scoring**: Mathematical models calculate skin health metrics")
    st.write("5. **Recommendations**: Evidence-based suggestions for skincare")

if __name__ == "__main__":
    main()