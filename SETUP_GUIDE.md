# 🔬 AI Dermatology Skin Analyzer - Setup Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.8 or higher
- Web browser (Chrome, Safari, Firefox, Edge)

### Installation Steps

1. **Download the code**
   ```bash
   # If you have the ZIP file, extract it
   # If from GitHub: git clone <repository-url>
   cd dermatology-ai-app
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   streamlit run app_camera_fixed.py
   ```

5. **Open in browser**
   - Automatic: Browser should open automatically
   - Manual: Go to `http://localhost:8501`

## 📱 How to Use

### Camera Mode (Recommended)
1. Go to "📸 Skin Analysis" → "📱 Use Camera" tab
2. Click "Take a picture for skin analysis"
3. Allow camera permission when prompted
4. Position your face in the frame and take photo
5. Click "Use photo" then "🔍 Analyze This Photo"

### Upload Mode
1. Go to "📸 Skin Analysis" → "📁 Upload File" tab
2. Upload a clear photo of your face
3. Click "🔍 Analyze Uploaded Photo"

## 🔧 Troubleshooting

### Camera Issues
- **Camera not working?** Try refreshing the page and allowing camera permission
- **Poor lighting?** Use natural light or bright indoor lighting
- **Face not detected?** Ensure your face fills most of the frame

### Installation Issues
- **Python not found?** Install Python from [python.org](https://python.org)
- **Pip errors?** Try `python -m pip install -r requirements.txt`
- **Virtual environment issues?** Skip venv and install globally (not recommended for production)

### Performance Issues
- **Slow analysis?** This is normal on first run, subsequent analyses are faster
- **Memory issues?** Close other applications and restart the app

## 🌐 System Requirements

### Minimum Requirements
- **OS**: Windows 10, macOS 10.14, Ubuntu 18.04 or later
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 1GB free space
- **Internet**: Required for initial package installation

### Camera Requirements
- **Desktop**: Webcam (built-in or external)
- **Mobile**: Front or rear camera
- **Browser**: Chrome 70+, Safari 12+, Firefox 65+, Edge 79+

## 📊 Features Available

✅ **Skin Analysis**
- Dark spot detection (blackheads, hyperpigmentation)
- Red area detection (acne, inflammation)
- Skin texture analysis
- Tone uniformity assessment
- Overall skin health scoring

✅ **Camera Integration**
- Real-time photo capture
- Mobile-friendly interface
- Instant analysis
- Photo retake functionality

✅ **Scientific Information**
- Evidence-based skin condition database
- Treatment recommendations
- Educational content
- Research references

✅ **Privacy Protection**
- No image storage
- Local processing
- Automatic cleanup
- GDPR compliant

## ⚠️ Important Notes

### Medical Disclaimer
- **Educational use only** - not for medical diagnosis
- **Consult professionals** for persistent skin concerns
- **Supplement, don't replace** dermatologist visits

### Privacy & Security
- Images are processed locally and deleted immediately
- No personal data is collected or stored
- Camera access is only used for photo capture

## 🆘 Support

### Common Issues
1. **"Face not detected"** - Improve lighting, center your face
2. **"Camera not working"** - Check browser permissions
3. **"Analysis failed"** - Try a different photo or restart app

### Need Help?
- Check this guide first
- Try restarting the application
- Ensure all dependencies are installed correctly

## 🎯 Tips for Best Results

### Photo Guidelines
- ✅ Use natural light or bright indoor lighting
- ✅ Face the camera directly
- ✅ Remove makeup if possible
- ✅ Avoid shadows on face
- ✅ Keep face centered in frame
- ✅ Use neutral expression

### For Developers
- Code is well-documented and modular
- Easy to extend with new features
- Based on OpenCV and Streamlit
- Scientific database is easily updatable

---

**Enjoy analyzing your skin health with AI! 🔬✨**