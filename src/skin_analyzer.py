import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import img_to_array, load_img
import mediapipe as mp
from roboflow import Roboflow
import os
import json
from typing import Dict, List, Tuple, Optional
import requests
from PIL import Image
import io

class SkinAnalyzer:
    """
    Advanced skin analysis system using computer vision and AI
    Capable of detecting acne, pimples, blackheads, and other skin conditions
    """
    
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.mp_drawing = mp.solutions.drawing_utils
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=0, min_detection_confidence=0.5)
        
        # Skin condition classifications
        self.skin_conditions = {
            'acne': 'Inflammatory papules, pustules, or nodules',
            'blackheads': 'Open comedones with dark appearance',
            'whiteheads': 'Closed comedones',
            'pimples': 'Small inflammatory lesions',
            'nodules': 'Large, painful, deep lesions',
            'cysts': 'Large, pus-filled lesions',
            'scars': 'Post-inflammatory marks or depressions',
            'hyperpigmentation': 'Dark spots or discoloration'
        }
        
        # Initialize RoboFlow client (if API key available)
        self.rf_client = None
        self.model = None
        self._init_roboflow()
        
    def _init_roboflow(self):
        """Initialize RoboFlow client for pre-trained models"""
        try:
            # You can set your RoboFlow API key here or in environment variables
            api_key = os.getenv('ROBOFLOW_API_KEY')
            if api_key:
                self.rf_client = Roboflow(api_key=api_key)
                # Load pre-trained acne detection model
                project = self.rf_client.workspace().project("acne-detection-zukbx")
                self.model = project.version(1).model
                print("RoboFlow model loaded successfully")
        except Exception as e:
            print(f"RoboFlow initialization failed: {e}")
            print("Continuing with local analysis capabilities")
    
    def detect_face(self, image: np.ndarray) -> Tuple[bool, Optional[Tuple[int, int, int, int]]]:
        """
        Detect face in the image using MediaPipe
        Returns: (face_detected, face_bbox)
        """
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_image)
        
        if results.detections:
            detection = results.detections[0]  # Get first face
            bbox = detection.location_data.relative_bounding_box
            h, w, _ = image.shape
            
            # Convert relative coordinates to absolute
            x = int(bbox.xmin * w)
            y = int(bbox.ymin * h)
            width = int(bbox.width * w)
            height = int(bbox.height * h)
            
            return True, (x, y, width, height)
        
        return False, None
    
    def extract_face_region(self, image: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """Extract face region from image"""
        x, y, w, h = bbox
        return image[y:y+h, x:x+w]
    
    def analyze_skin_texture(self, face_region: np.ndarray) -> Dict[str, float]:
        """
        Analyze skin texture using traditional computer vision techniques
        Returns texture analysis scores
        """
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # Calculate texture features
        # 1. Local Binary Pattern (simplified)
        def calculate_lbp_variance(img):
            """Calculate variance of Local Binary Pattern"""
            lbp = np.zeros_like(img)
            for i in range(1, img.shape[0]-1):
                for j in range(1, img.shape[1]-1):
                    center = img[i, j]
                    binary_string = ''
                    for di in [-1, -1, -1, 0, 0, 1, 1, 1]:
                        for dj in [-1, 0, 1, -1, 1, -1, 0, 1]:
                            if img[i+di, j+dj] >= center:
                                binary_string += '1'
                            else:
                                binary_string += '0'
                            break
                    lbp[i, j] = int(binary_string[:8], 2)
            return np.var(lbp)
        
        # 2. Edge density (indicator of skin roughness)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
        
        # 3. Standard deviation (texture roughness)
        texture_roughness = np.std(gray)
        
        # 4. Local variance
        kernel = np.ones((5,5), np.float32) / 25
        local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray.astype(np.float32) - local_mean)**2, -1, kernel)
        mean_local_variance = np.mean(local_variance)
        
        return {
            'edge_density': float(edge_density),
            'texture_roughness': float(texture_roughness),
            'local_variance': float(mean_local_variance),
            'smoothness_score': max(0, 1 - (edge_density * 1000))  # Higher = smoother skin
        }
    
    def detect_skin_issues(self, face_region: np.ndarray) -> Dict[str, any]:
        """
        Detect potential skin issues using computer vision
        """
        # Convert to different color spaces for analysis
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(face_region, cv2.COLOR_BGR2LAB)
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        issues_detected = {}
        
        # 1. Detect dark spots (potential blackheads/dark marks)
        # Focus on low brightness and saturation in HSV
        lower_dark = np.array([0, 0, 0])
        upper_dark = np.array([180, 255, 80])
        dark_mask = cv2.inRange(hsv, lower_dark, upper_dark)
        
        # Filter small noise
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours for dark spots
        contours, _ = cv2.findContours(dark_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        dark_spots = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) > 20]
        
        # 2. Detect red/inflamed areas (potential acne/pimples)
        # Focus on red channel and specific HSV ranges
        lower_red1 = np.array([0, 50, 50])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 50, 50])
        upper_red2 = np.array([180, 255, 255])
        
        red_mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        red_mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(red_mask1, red_mask2)
        
        # Clean up the mask
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        red_spots = [cv2.boundingRect(c) for c in contours if cv2.contourArea(c) > 15]
        
        # 3. Analyze skin tone uniformity
        lab_l = lab[:, :, 0]
        tone_variance = np.var(lab_l)
        
        # Compile results
        issues_detected = {
            'dark_spots': {
                'count': len(dark_spots),
                'locations': dark_spots,
                'severity': 'low' if len(dark_spots) < 5 else 'moderate' if len(dark_spots) < 15 else 'high'
            },
            'red_spots': {
                'count': len(red_spots),
                'locations': red_spots,
                'severity': 'low' if len(red_spots) < 3 else 'moderate' if len(red_spots) < 10 else 'high'
            },
            'tone_uniformity': {
                'variance': float(tone_variance),
                'uniformity_score': max(0, 1 - (tone_variance / 1000))  # Normalized score
            }
        }
        
        return issues_detected
    
    def analyze_with_roboflow(self, image_path: str) -> Optional[Dict]:
        """
        Use RoboFlow pre-trained model for analysis
        """
        if not self.model:
            return None
            
        try:
            prediction = self.model.predict(image_path, confidence=40, overlap=30)
            return prediction.json()
        except Exception as e:
            print(f"RoboFlow analysis failed: {e}")
            return None
    
    def comprehensive_analysis(self, image_path: str) -> Dict[str, any]:
        """
        Perform comprehensive skin analysis
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}
        
        results = {
            'image_path': image_path,
            'analysis_timestamp': str(cv2.getTickCount()),
            'face_detected': False,
            'skin_analysis': {},
            'recommendations': []
        }
        
        # 1. Face detection
        face_detected, face_bbox = self.detect_face(image)
        results['face_detected'] = face_detected
        
        if not face_detected:
            results['recommendations'].append("Please ensure your face is clearly visible in the image")
            return results
        
        # 2. Extract face region
        face_region = self.extract_face_region(image, face_bbox)
        results['face_bbox'] = face_bbox
        
        # 3. Texture analysis
        texture_analysis = self.analyze_skin_texture(face_region)
        results['skin_analysis']['texture'] = texture_analysis
        
        # 4. Skin issues detection
        skin_issues = self.detect_skin_issues(face_region)
        results['skin_analysis']['issues'] = skin_issues
        
        # 5. RoboFlow analysis (if available)
        rf_analysis = self.analyze_with_roboflow(image_path)
        if rf_analysis:
            results['skin_analysis']['roboflow'] = rf_analysis
        
        # 6. Generate recommendations
        recommendations = self._generate_recommendations(results['skin_analysis'])
        results['recommendations'] = recommendations
        
        return results
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate personalized recommendations based on analysis"""
        recommendations = []
        
        # Texture-based recommendations
        texture = analysis.get('texture', {})
        smoothness = texture.get('smoothness_score', 0.5)
        
        if smoothness < 0.3:
            recommendations.append("Consider using a gentle exfoliating cleanser 2-3 times per week")
            recommendations.append("Use a moisturizer with hyaluronic acid to improve skin texture")
        
        # Issue-based recommendations
        issues = analysis.get('issues', {})
        
        # Dark spots
        dark_spots = issues.get('dark_spots', {})
        if dark_spots.get('count', 0) > 5:
            recommendations.append("Consider using products with salicylic acid for blackhead treatment")
            recommendations.append("Use pore strips or clay masks weekly to address dark spots")
        
        # Red spots/inflammation
        red_spots = issues.get('red_spots', {})
        if red_spots.get('count', 0) > 3:
            recommendations.append("Use gentle, non-comedogenic products to avoid irritation")
            recommendations.append("Consider products with niacinamide to reduce inflammation")
            recommendations.append("Avoid touching your face and ensure clean pillowcases")
        
        # Tone uniformity
        tone_uniformity = issues.get('tone_uniformity', {})
        if tone_uniformity.get('uniformity_score', 0.5) < 0.4:
            recommendations.append("Use vitamin C serum to improve skin tone uniformity")
            recommendations.append("Always apply broad-spectrum SPF 30+ sunscreen")
        
        # General recommendations
        recommendations.extend([
            "Maintain a consistent skincare routine",
            "Stay hydrated (8+ glasses of water daily)",
            "Get adequate sleep (7-8 hours per night)",
            "Consider consulting a dermatologist for persistent issues"
        ])
        
        return recommendations

    def create_analysis_visualization(self, image_path: str, analysis_results: Dict) -> str:
        """
        Create a visual representation of the analysis results
        """
        image = cv2.imread(image_path)
        if image is None or not analysis_results.get('face_detected'):
            return None
        
        # Draw face bounding box
        if 'face_bbox' in analysis_results:
            x, y, w, h = analysis_results['face_bbox']
            cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(image, 'Face Detected', (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Draw detected issues
        issues = analysis_results.get('skin_analysis', {}).get('issues', {})
        
        # Dark spots
        dark_spots = issues.get('dark_spots', {}).get('locations', [])
        for i, (x, y, w, h) in enumerate(dark_spots):
            # Adjust coordinates relative to face region
            face_x, face_y, _, _ = analysis_results.get('face_bbox', (0, 0, 0, 0))
            abs_x, abs_y = face_x + x, face_y + y
            cv2.rectangle(image, (abs_x, abs_y), (abs_x+w, abs_y+h), (0, 0, 255), 1)
            cv2.putText(image, 'Dark', (abs_x, abs_y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 255), 1)
        
        # Red spots
        red_spots = issues.get('red_spots', {}).get('locations', [])
        for i, (x, y, w, h) in enumerate(red_spots):
            face_x, face_y, _, _ = analysis_results.get('face_bbox', (0, 0, 0, 0))
            abs_x, abs_y = face_x + x, face_y + y
            cv2.rectangle(image, (abs_x, abs_y), (abs_x+w, abs_y+h), (255, 0, 0), 1)
            cv2.putText(image, 'Red', (abs_x, abs_y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 0, 0), 1)
        
        # Save annotated image
        output_path = image_path.replace('.', '_analyzed.')
        cv2.imwrite(output_path, image)
        
        return output_path


# Usage example and testing
if __name__ == "__main__":
    analyzer = SkinAnalyzer()
    print("Skin Analyzer initialized successfully!")
    print("Available skin conditions:", list(analyzer.skin_conditions.keys()))