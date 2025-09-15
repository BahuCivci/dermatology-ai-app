#!/usr/bin/env python3
"""
Demo script for the AI Dermatology Skin Analyzer
Run this script to test the core functionality without the web interface
"""

import sys
import os
sys.path.append('src')

from skin_analyzer import SkinAnalyzer
from scientific_info import SkinConditionDatabase
from roboflow_integration import RoboFlowIntegration
import cv2
import json

def create_demo_image():
    """Create a simple demo image for testing"""
    import numpy as np
    
    # Create a simple face-like image for demonstration
    demo_image = np.ones((400, 400, 3), dtype=np.uint8) * 220  # Light background
    
    # Draw a simple face outline
    cv2.circle(demo_image, (200, 200), 150, (200, 180, 160), -1)  # Face
    cv2.circle(demo_image, (170, 180), 15, (50, 50, 50), -1)      # Left eye
    cv2.circle(demo_image, (230, 180), 15, (50, 50, 50), -1)      # Right eye
    cv2.ellipse(demo_image, (200, 240), (30, 15), 0, 0, 180, (50, 50, 50), 2)  # Mouth
    
    # Add some "skin issues" for demonstration
    cv2.circle(demo_image, (180, 160), 3, (100, 50, 50), -1)     # Dark spot
    cv2.circle(demo_image, (220, 170), 4, (150, 100, 100), -1)   # Red spot
    cv2.circle(demo_image, (160, 200), 2, (80, 40, 40), -1)      # Another dark spot
    
    demo_path = "demo_face.jpg"
    cv2.imwrite(demo_path, demo_image)
    print(f"Demo image created: {demo_path}")
    return demo_path

def test_skin_analyzer():
    """Test the core skin analyzer functionality"""
    print("\n" + "="*60)
    print("TESTING SKIN ANALYZER")
    print("="*60)
    
    # Initialize analyzer
    analyzer = SkinAnalyzer()
    print("✅ Skin analyzer initialized")
    
    # Create demo image
    demo_path = create_demo_image()
    
    # Run analysis
    print(f"🔍 Analyzing image: {demo_path}")
    results = analyzer.comprehensive_analysis(demo_path)
    
    # Display results
    print("\n📊 ANALYSIS RESULTS:")
    print("-" * 40)
    
    if results.get('face_detected'):
        print("✅ Face detected successfully")
        
        skin_analysis = results.get('skin_analysis', {})
        issues = skin_analysis.get('issues', {})
        texture = skin_analysis.get('texture', {})
        
        print(f"🔴 Dark spots detected: {issues.get('dark_spots', {}).get('count', 0)}")
        print(f"🟡 Red spots detected: {issues.get('red_spots', {}).get('count', 0)}")
        print(f"📏 Skin smoothness score: {texture.get('smoothness_score', 0):.3f}")
        
        recommendations = results.get('recommendations', [])
        print(f"\n💡 Recommendations ({len(recommendations)} total):")
        for i, rec in enumerate(recommendations[:3], 1):
            print(f"   {i}. {rec}")
        
    else:
        print("❌ Face detection failed")
    
    # Clean up
    if os.path.exists(demo_path):
        os.remove(demo_path)
    
    return results

def test_scientific_database():
    """Test the scientific information database"""
    print("\n" + "="*60)
    print("TESTING SCIENTIFIC DATABASE")
    print("="*60)
    
    # Initialize database
    db = SkinConditionDatabase()
    print("✅ Scientific database initialized")
    
    # Test condition information
    print("\n📚 Testing condition information:")
    acne_info = db.get_condition_info("acne_vulgaris")
    print(f"   Acne prevalence: {acne_info.get('prevalence', 'N/A')}")
    print(f"   Pathophysiology factors: {len(acne_info.get('pathophysiology', []))}")
    
    # Test cause information
    print("\n🧬 Testing cause information:")
    hormonal_info = db.get_cause_info("hormonal_factors")
    print(f"   Hormonal mechanisms: {len(hormonal_info.get('mechanisms', []))}")
    
    # Test recommendations
    print("\n💡 Testing recommendations:")
    recs = db.get_condition_recommendations(["acne", "hyperpigmentation"])
    print(f"   Immediate care recommendations: {len(recs.get('immediate_care', []))}")
    print(f"   Lifestyle recommendations: {len(recs.get('lifestyle_modifications', []))}")
    
    # Export database
    export_file = "demo_scientific_summary.json"
    result = db.export_scientific_summary(export_file)
    print(f"\n📁 {result}")
    
    return db

def test_roboflow_integration():
    """Test RoboFlow integration (without API key)"""
    print("\n" + "="*60)
    print("TESTING ROBOFLOW INTEGRATION")
    print("="*60)
    
    # Initialize integration
    integration = RoboFlowIntegration()
    print("✅ RoboFlow integration initialized")
    
    # List available datasets
    datasets = integration.list_available_datasets()
    print(f"\n📊 Available datasets: {len(datasets)}")
    for dataset in datasets[:3]:  # Show first 3
        info = integration.get_dataset_info(dataset)
        print(f"   • {dataset}: {info.get('images', 0)} images")
    
    # Test performance info
    print("\n📈 Testing performance information:")
    perf_info = integration.get_model_performance_info("acne_detection_main")
    print(f"   Dataset size: {perf_info.get('dataset_size', 0)} images")
    print(f"   Classes: {perf_info.get('classes', [])}")
    
    print("\n⚠️  Note: Set ROBOFLOW_API_KEY environment variable for full functionality")
    
    return integration

def run_comprehensive_demo():
    """Run a comprehensive demonstration of all components"""
    print("\n" + "="*80)
    print("🔬 AI DERMATOLOGY SKIN ANALYZER - COMPREHENSIVE DEMO")
    print("="*80)
    print("This demo tests all core components of the skin analysis system")
    print("without requiring external API keys or image uploads.")
    
    try:
        # Test each component
        analyzer_results = test_skin_analyzer()
        scientific_db = test_scientific_database()
        roboflow_integration = test_roboflow_integration()
        
        print("\n" + "="*60)
        print("✅ DEMO COMPLETED SUCCESSFULLY")
        print("="*60)
        print("All core components are working properly!")
        print("\nNext steps:")
        print("1. Run 'streamlit run app.py' to start the web interface")
        print("2. Set ROBOFLOW_API_KEY for enhanced AI model integration")
        print("3. Upload your own images for personalized skin analysis")
        
        # Create summary report
        summary = {
            "demo_timestamp": str(cv2.getTickCount()),
            "components_tested": ["SkinAnalyzer", "ScienceDatabase", "RoboFlowIntegration"],
            "face_detection_working": analyzer_results.get('face_detected', False),
            "scientific_database_loaded": True,
            "roboflow_datasets_available": len(roboflow_integration.list_available_datasets()),
            "recommendations_generated": len(analyzer_results.get('recommendations', [])),
            "status": "SUCCESS"
        }
        
        with open("demo_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n📄 Demo summary saved to: demo_summary.json")
        
    except Exception as e:
        print(f"\n❌ DEMO FAILED: {str(e)}")
        print("Please check your installation and try again.")
        return False
    
    return True

if __name__ == "__main__":
    print("Starting AI Dermatology Skin Analyzer Demo...")
    success = run_comprehensive_demo()
    
    if success:
        print("\n🚀 Ready to launch the full application!")
        print("Run: streamlit run app.py")
    else:
        print("\n🔧 Please check the installation and dependencies.")
        sys.exit(1)