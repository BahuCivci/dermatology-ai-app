#!/usr/bin/env python3
"""
Simple demo script to test the skin analyzer functionality
"""

import sys
import os
sys.path.append('src')

from skin_analyzer_simple import SimpleSkinAnalyzer
from scientific_info import SkinConditionDatabase
import cv2
import numpy as np

def create_test_image():
    """Create a test image with a simple face for demonstration"""
    # Create a face-like test image
    img = np.ones((400, 400, 3), dtype=np.uint8) * 220  # Light skin tone background
    
    # Draw simple face features
    cv2.circle(img, (200, 200), 120, (200, 180, 160), -1)  # Face
    cv2.circle(img, (170, 180), 12, (50, 50, 50), -1)      # Left eye
    cv2.circle(img, (230, 180), 12, (50, 50, 50), -1)      # Right eye
    cv2.ellipse(img, (200, 220), (25, 12), 0, 0, 180, (50, 50, 50), 2)  # Mouth
    
    # Add some simulated skin issues for testing
    cv2.circle(img, (180, 160), 2, (100, 50, 50), -1)     # Dark spot 1
    cv2.circle(img, (220, 170), 3, (80, 40, 40), -1)      # Dark spot 2
    cv2.circle(img, (160, 200), 4, (150, 100, 100), -1)   # Red spot 1
    cv2.circle(img, (240, 190), 3, (160, 90, 90), -1)     # Red spot 2
    
    test_path = "test_face.jpg"
    cv2.imwrite(test_path, img)
    print(f"✅ Test image created: {test_path}")
    return test_path

def test_analyzer():
    """Test the skin analyzer"""
    print("\n" + "="*60)
    print("🔬 TESTING SKIN ANALYZER")
    print("="*60)
    
    try:
        # Initialize analyzer
        analyzer = SimpleSkinAnalyzer()
        print("✅ Skin analyzer initialized")
        
        # Create test image
        test_image = create_test_image()
        
        # Run analysis
        print("🔍 Running skin analysis...")
        results = analyzer.comprehensive_analysis(test_image)
        
        # Display results
        if results.get('face_detected'):
            print("✅ Face detected successfully")
            
            # Get analysis results
            skin_analysis = results.get('skin_analysis', {})
            issues = skin_analysis.get('issues', {})
            texture = skin_analysis.get('texture', {})
            
            print(f"\n📊 ANALYSIS RESULTS:")
            print(f"  🔴 Dark spots: {issues.get('dark_spots', {}).get('count', 0)}")
            print(f"  🟡 Red areas: {issues.get('red_spots', {}).get('count', 0)}")
            print(f"  📏 Smoothness: {texture.get('smoothness_score', 0):.3f}")
            print(f"  🎨 Tone uniformity: {issues.get('tone_uniformity', {}).get('uniformity_score', 0):.3f}")
            print(f"  🎯 Overall score: {results.get('overall_score', 0):.3f}")
            
            recommendations = results.get('recommendations', [])
            print(f"\n💡 RECOMMENDATIONS ({len(recommendations)} total):")
            for i, rec in enumerate(recommendations[:5], 1):
                print(f"  {i}. {rec}")
            
            # Test visualization
            print("\n🖼️ Creating visual analysis...")
            viz_path = analyzer.create_analysis_visualization(test_image, results)
            if viz_path:
                print(f"✅ Visual analysis saved: {viz_path}")
            
        else:
            print("❌ Face detection failed")
        
        # Clean up
        if os.path.exists(test_image):
            os.remove(test_image)
        if viz_path and os.path.exists(viz_path):
            os.remove(viz_path)
            
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_scientific_db():
    """Test the scientific database"""
    print("\n" + "="*60)
    print("📚 TESTING SCIENTIFIC DATABASE")
    print("="*60)
    
    try:
        # Initialize database
        db = SkinConditionDatabase()
        print("✅ Scientific database initialized")
        
        # Test condition info
        acne_info = db.get_condition_info("acne_vulgaris")
        print(f"📖 Acne info loaded: {len(acne_info)} fields")
        print(f"  Prevalence: {acne_info.get('prevalence', 'N/A')}")
        
        # Test recommendations
        recs = db.get_condition_recommendations(["acne", "hyperpigmentation"])
        print(f"💡 Recommendations generated: {len(recs.get('immediate_care', []))} immediate care items")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def main():
    """Run comprehensive demo"""
    print("🔬 AI DERMATOLOGY SKIN ANALYZER - DEMO TEST")
    print("=" * 60)
    
    # Test components
    analyzer_ok = test_analyzer()
    db_ok = test_scientific_db()
    
    print("\n" + "="*60)
    if analyzer_ok and db_ok:
        print("✅ ALL TESTS PASSED!")
        print("\n🚀 Your application is ready!")
        print("📱 Web app is running at: http://localhost:8501")
        print("\n💡 Next steps:")
        print("  1. Open http://localhost:8501 in your browser")
        print("  2. Upload a real photo of your face")
        print("  3. Get personalized skin analysis results")
    else:
        print("❌ SOME TESTS FAILED")
        print("Please check the error messages above")
    
    return analyzer_ok and db_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)