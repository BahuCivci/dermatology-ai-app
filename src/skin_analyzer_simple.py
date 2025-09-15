import cv2
import numpy as np
from PIL import Image
import os
import json
from typing import Dict, List, Tuple, Optional

class SimpleSkinAnalyzer:
    """
    Simplified skin analysis system using basic computer vision
    Works without TensorFlow, MediaPipe, or RoboFlow dependencies
    """
    
    def __init__(self):
        self.skin_conditions = {
            'acne': 'Inflammatory papules, pustules, or nodules',
            'blackheads': 'Open comedones with dark appearance',
            'whiteheads': 'Closed comedones',
            'pimples': 'Small inflammatory lesions',
            'dark_spots': 'Hyperpigmented areas',
            'red_areas': 'Inflammatory regions'
        }
        
        # Load OpenCV face cascade
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            print("✅ Face detection cascade loaded successfully")
        except Exception as e:
            print(f"⚠️ Face detection cascade could not be loaded: {e}")
            self.face_cascade = None
    
    def detect_face(self, image: np.ndarray) -> Tuple[bool, Optional[Tuple[int, int, int, int]]]:
        """
        Detect face using OpenCV Haar cascade
        Returns: (face_detected, face_bbox)
        """
        if self.face_cascade is None:
            return False, None
            
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
        )
        
        if len(faces) > 0:
            # Return the largest face
            largest_face = max(faces, key=lambda f: f[2] * f[3])
            x, y, w, h = largest_face
            return True, (x, y, w, h)
        
        return False, None
    
    def extract_face_region(self, image: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """Extract face region from image"""
        x, y, w, h = bbox
        return image[y:y+h, x:x+w]
    
    def analyze_skin_texture(self, face_region: np.ndarray) -> Dict[str, float]:
        """
        Analyze skin texture using basic computer vision techniques
        """
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        # 1. Calculate texture roughness (standard deviation)
        texture_roughness = float(np.std(gray))
        
        # 2. Edge density analysis
        edges = cv2.Canny(gray, 50, 150)
        edge_density = float(np.sum(edges > 0) / edges.size)
        
        # 3. Local variance analysis
        kernel = np.ones((5,5), np.float32) / 25
        local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        local_variance = cv2.filter2D((gray.astype(np.float32) - local_mean)**2, -1, kernel)
        mean_local_variance = float(np.mean(local_variance))
        
        # 4. Smoothness score (inverse of roughness, normalized)
        max_roughness = 100.0  # Typical maximum for skin images
        smoothness_score = max(0, 1 - (texture_roughness / max_roughness))
        
        return {
            'texture_roughness': texture_roughness,
            'edge_density': edge_density,
            'local_variance': mean_local_variance,
            'smoothness_score': smoothness_score
        }
    
    def detect_skin_issues(self, face_region: np.ndarray) -> Dict[str, any]:
        """
        Detect potential skin issues using color and intensity analysis
        """
        # Convert to different color spaces
        hsv = cv2.cvtColor(face_region, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(face_region, cv2.COLOR_BGR2LAB)
        gray = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        issues_detected = {}
        
        # 1. Detect dark spots (potential blackheads/hyperpigmentation)
        # Use adaptive thresholding to find dark regions
        adaptive_thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # Filter small noise and find contours
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        cleaned = cv2.morphologyEx(adaptive_thresh, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        dark_spots = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 10 < area < 500:  # Filter by size
                x, y, w, h = cv2.boundingRect(contour)
                # Check if it's roughly circular (aspect ratio close to 1)
                aspect_ratio = w / h
                if 0.5 < aspect_ratio < 2.0:
                    dark_spots.append((x, y, w, h))
        
        # 2. Detect red/inflamed areas using HSV color space
        # Define red color ranges in HSV
        lower_red1 = np.array([0, 30, 30])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([160, 30, 30])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        red_mask = cv2.bitwise_or(mask1, mask2)
        
        # Clean up the mask
        red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        red_spots = []
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if 15 < area < 1000:  # Filter by size
                x, y, w, h = cv2.boundingRect(contour)
                red_spots.append((x, y, w, h))
        
        # 3. Analyze overall skin tone uniformity
        lab_l = lab[:, :, 0]  # Lightness channel
        tone_variance = float(np.var(lab_l))
        uniformity_score = max(0, 1 - (tone_variance / 1000))  # Normalize
        
        # 4. Calculate severity levels
        def get_severity(count, thresholds):
            if count < thresholds[0]:
                return 'clear'
            elif count < thresholds[1]:
                return 'mild'
            elif count < thresholds[2]:
                return 'moderate'
            else:
                return 'severe'
        
        issues_detected = {
            'dark_spots': {
                'count': len(dark_spots),
                'locations': dark_spots,
                'severity': get_severity(len(dark_spots), [1, 5, 15])
            },
            'red_spots': {
                'count': len(red_spots),
                'locations': red_spots,
                'severity': get_severity(len(red_spots), [1, 3, 10])
            },
            'tone_uniformity': {
                'variance': tone_variance,
                'uniformity_score': uniformity_score,
                'assessment': 'good' if uniformity_score > 0.7 else 'fair' if uniformity_score > 0.4 else 'poor'
            }
        }
        
        return issues_detected
    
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
            'recommendations': [],
            'overall_score': 0.0
        }
        
        # 1. Face detection
        face_detected, face_bbox = self.detect_face(image)
        results['face_detected'] = face_detected
        
        if not face_detected:
            results['recommendations'].append("Please ensure your face is clearly visible and well-lit in the image")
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
        
        # 5. Calculate overall score
        overall_score = self._calculate_overall_score(texture_analysis, skin_issues)
        results['overall_score'] = overall_score
        
        # 6. Generate recommendations
        recommendations = self._generate_recommendations(texture_analysis, skin_issues)
        results['recommendations'] = recommendations
        
        return results
    
    def _calculate_overall_score(self, texture: Dict, issues: Dict) -> float:
        """Calculate overall skin health score (0-1)"""
        base_score = 1.0
        
        # Penalize for issues
        dark_spots_count = issues.get('dark_spots', {}).get('count', 0)
        red_spots_count = issues.get('red_spots', {}).get('count', 0)
        
        # Reduce score based on issue counts
        base_score -= min(0.3, dark_spots_count * 0.02)
        base_score -= min(0.4, red_spots_count * 0.04)
        
        # Factor in texture quality
        smoothness = texture.get('smoothness_score', 0.5)
        base_score *= (0.7 + 0.3 * smoothness)
        
        # Factor in tone uniformity
        uniformity = issues.get('tone_uniformity', {}).get('uniformity_score', 0.5)
        base_score *= (0.8 + 0.2 * uniformity)
        
        return max(0.0, min(1.0, base_score))
    
    def _generate_recommendations(self, texture: Dict, issues: Dict) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        # Texture-based recommendations
        smoothness = texture.get('smoothness_score', 0.5)
        if smoothness < 0.4:
            recommendations.extend([
                "Consider using a gentle exfoliating cleanser 2-3 times per week",
                "Use a moisturizer with hyaluronic acid to improve skin texture"
            ])
        
        # Issue-based recommendations
        dark_spots_count = issues.get('dark_spots', {}).get('count', 0)
        red_spots_count = issues.get('red_spots', {}).get('count', 0)
        
        if dark_spots_count > 3:
            recommendations.extend([
                "Consider using products with salicylic acid for dark spot treatment",
                "Use clay masks weekly to help with pore appearance"
            ])
        
        if red_spots_count > 2:
            recommendations.extend([
                "Use gentle, non-comedogenic products to avoid irritation",
                "Consider products with niacinamide to reduce redness",
                "Avoid touching your face and ensure clean pillowcases"
            ])
        
        # Tone uniformity recommendations
        uniformity_score = issues.get('tone_uniformity', {}).get('uniformity_score', 0.5)
        if uniformity_score < 0.5:
            recommendations.extend([
                "Use vitamin C serum to improve skin tone uniformity",
                "Always apply broad-spectrum SPF 30+ sunscreen daily"
            ])
        
        # General recommendations
        recommendations.extend([
            "Maintain a consistent skincare routine twice daily",
            "Stay hydrated with 8+ glasses of water daily",
            "Get adequate sleep (7-8 hours per night)",
            "Consider consulting a dermatologist for persistent concerns"
        ])
        
        return recommendations
    
    def create_analysis_visualization(self, image_path: str, analysis_results: Dict) -> Optional[str]:
        """
        Create a visual representation of the analysis results
        """
        try:
            image = cv2.imread(image_path)
            if image is None or not analysis_results.get('face_detected'):
                return None
            
            # Draw face bounding box
            if 'face_bbox' in analysis_results:
                x, y, w, h = analysis_results['face_bbox']
                cv2.rectangle(image, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(image, 'Face Detected', (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Draw detected issues
            issues = analysis_results.get('skin_analysis', {}).get('issues', {})
            
            # Dark spots
            dark_spots = issues.get('dark_spots', {}).get('locations', [])
            for i, (dx, dy, dw, dh) in enumerate(dark_spots):
                # Adjust coordinates relative to face region
                face_x, face_y, _, _ = analysis_results.get('face_bbox', (0, 0, 0, 0))
                abs_x, abs_y = face_x + dx, face_y + dy
                cv2.rectangle(image, (abs_x, abs_y), (abs_x+dw, abs_y+dh), (0, 0, 255), 1)
                cv2.putText(image, 'Dark', (abs_x, abs_y-3), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 255), 1)
            
            # Red spots
            red_spots = issues.get('red_spots', {}).get('locations', [])
            for i, (rx, ry, rw, rh) in enumerate(red_spots):
                face_x, face_y, _, _ = analysis_results.get('face_bbox', (0, 0, 0, 0))
                abs_x, abs_y = face_x + rx, face_y + ry
                cv2.rectangle(image, (abs_x, abs_y), (abs_x+rw, abs_y+rh), (255, 0, 0), 1)
                cv2.putText(image, 'Red', (abs_x, abs_y-3), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 0, 0), 1)
            
            # Save annotated image
            output_path = image_path.replace('.', '_analyzed.')
            cv2.imwrite(output_path, image)
            return output_path
            
        except Exception as e:
            print(f"Error creating visualization: {e}")
            return None


# Usage example
if __name__ == "__main__":
    analyzer = SimpleSkinAnalyzer()
    print("Simple Skin Analyzer initialized successfully!")
    print("Available conditions:", list(analyzer.skin_conditions.keys()))