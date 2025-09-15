"""
RoboFlow Integration Module for Dermatology AI Application
Handles integration with RoboFlow Universe datasets and pre-trained models
"""

import os
import requests
import json
from typing import Dict, List, Optional, Tuple
import cv2
import numpy as np
from roboflow import Roboflow
import tempfile
from PIL import Image
import io

class RoboFlowIntegration:
    """
    Integration class for RoboFlow Universe dermatology datasets and models
    Provides access to pre-trained skin analysis models
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize RoboFlow integration
        
        Args:
            api_key: RoboFlow API key (optional, can be set via environment variable)
        """
        self.api_key = api_key or os.getenv('ROBOFLOW_API_KEY')
        self.rf = None
        self.models = {}
        self.available_datasets = self._get_available_datasets()
        
        if self.api_key:
            self._initialize_roboflow()
        else:
            print("RoboFlow API key not provided. Some features will be limited.")
    
    def _initialize_roboflow(self):
        """Initialize RoboFlow client and load models"""
        try:
            self.rf = Roboflow(api_key=self.api_key)
            print("RoboFlow client initialized successfully")
            self._load_available_models()
        except Exception as e:
            print(f"Failed to initialize RoboFlow: {e}")
    
    def _get_available_datasets(self) -> Dict[str, Dict]:
        """
        Get information about available dermatology datasets from RoboFlow Universe
        Based on 2024 research findings
        """
        return {
            "acne_detection_main": {
                "workspace": "acne-detection-lhbzl",
                "project": "acne-detection-zukbx",
                "version": 1,
                "description": "Main acne detection dataset with 1,705 annotated images",
                "conditions": ["acne", "pimples", "blackheads", "whiteheads"],
                "created": "2024-02-15",
                "images": 1705,
                "classes": ["acne", "blackhead", "whitehead", "papule", "pustule"]
            },
            
            "face_skin_disease": {
                "workspace": "skin-diseases-jzde4",
                "project": "face-skin-disease",
                "version": 8,
                "description": "Comprehensive skin disease dataset with multiple conditions",
                "conditions": ["acne", "pimples", "vitiligo", "psoriasis"],
                "created": "2024-03-18",
                "images": 374,
                "classes": ["acne-pimples", "vitiligo", "psoriasis", "normal"]
            },
            
            "skin_analysis_segmentation": {
                "workspace": "class-ag7ih",
                "project": "skin-analysis-2iseo",
                "version": 1,
                "description": "Instance segmentation dataset for detailed skin analysis",
                "conditions": ["acne", "eye_bags", "hyperpigmentation", "blackheads", "wrinkles"],
                "created": "2023-12-01",
                "images": 169,
                "classes": ["acne", "eye-bags", "hyperpigmentation", "blackheads", "wrinkles"]
            },
            
            "acne_kritsakorn": {
                "workspace": "kritsakorn",
                "project": "acne-kbm0q",
                "version": 1,
                "description": "Acne detection dataset by Kritsakorn",
                "conditions": ["acne"],
                "created": "2024-01-10",
                "images": 892,
                "classes": ["acne"]
            },
            
            "acne_project_v1": {
                "workspace": "acne-project-2auvb",
                "project": "acne-detection-v1",
                "version": 1,
                "description": "Acne detection v1 dataset",
                "conditions": ["acne"],
                "created": "2023-11-20",
                "images": 1250,
                "classes": ["acne", "normal"]
            }
        }
    
    def _load_available_models(self):
        """Load available pre-trained models from RoboFlow"""
        if not self.rf:
            return
        
        for dataset_name, dataset_info in self.available_datasets.items():
            try:
                workspace = self.rf.workspace(dataset_info["workspace"])
                project = workspace.project(dataset_info["project"])
                model = project.version(dataset_info["version"]).model
                
                self.models[dataset_name] = {
                    "model": model,
                    "info": dataset_info
                }
                print(f"Loaded model: {dataset_name}")
                
            except Exception as e:
                print(f"Failed to load model {dataset_name}: {e}")
    
    def get_dataset_info(self, dataset_name: str) -> Optional[Dict]:
        """Get information about a specific dataset"""
        return self.available_datasets.get(dataset_name)
    
    def list_available_datasets(self) -> List[str]:
        """List all available dataset names"""
        return list(self.available_datasets.keys())
    
    def predict_with_model(self, image_path: str, dataset_name: str = "acne_detection_main", 
                          confidence: int = 40, overlap: int = 30) -> Optional[Dict]:
        """
        Make predictions using a specific RoboFlow model
        
        Args:
            image_path: Path to the image file
            dataset_name: Name of the dataset/model to use
            confidence: Confidence threshold (0-100)
            overlap: Overlap threshold (0-100)
            
        Returns:
            Prediction results in JSON format
        """
        if dataset_name not in self.models:
            print(f"Model {dataset_name} not available")
            return None
        
        try:
            model = self.models[dataset_name]["model"]
            prediction = model.predict(image_path, confidence=confidence, overlap=overlap)
            return prediction.json()
            
        except Exception as e:
            print(f"Prediction failed: {e}")
            return None
    
    def predict_multiple_models(self, image_path: str, 
                               models: List[str] = None) -> Dict[str, Dict]:
        """
        Run predictions using multiple models for comprehensive analysis
        
        Args:
            image_path: Path to the image file
            models: List of model names to use (default: all available)
            
        Returns:
            Dictionary with results from each model
        """
        if models is None:
            models = list(self.models.keys())
        
        results = {}
        for model_name in models:
            if model_name in self.models:
                result = self.predict_with_model(image_path, model_name)
                if result:
                    results[model_name] = result
        
        return results
    
    def analyze_predictions(self, predictions: Dict) -> Dict[str, any]:
        """
        Analyze and consolidate predictions from multiple models
        
        Args:
            predictions: Dictionary of predictions from multiple models
            
        Returns:
            Consolidated analysis results
        """
        consolidated = {
            "total_detections": 0,
            "condition_counts": {},
            "confidence_scores": [],
            "bounding_boxes": [],
            "model_agreement": {},
            "severity_assessment": "unknown"
        }
        
        all_conditions = set()
        
        for model_name, prediction in predictions.items():
            if "predictions" in prediction:
                model_detections = len(prediction["predictions"])
                consolidated["total_detections"] += model_detections
                
                for detection in prediction["predictions"]:
                    class_name = detection.get("class", "unknown")
                    confidence = detection.get("confidence", 0)
                    
                    # Count conditions
                    if class_name not in consolidated["condition_counts"]:
                        consolidated["condition_counts"][class_name] = 0
                    consolidated["condition_counts"][class_name] += 1
                    
                    # Store confidence scores
                    consolidated["confidence_scores"].append(confidence)
                    
                    # Store bounding boxes
                    if "x" in detection and "y" in detection:
                        bbox = {
                            "x": detection["x"],
                            "y": detection["y"], 
                            "width": detection.get("width", 0),
                            "height": detection.get("height", 0),
                            "class": class_name,
                            "confidence": confidence,
                            "model": model_name
                        }
                        consolidated["bounding_boxes"].append(bbox)
                    
                    all_conditions.add(class_name)
        
        # Calculate average confidence
        if consolidated["confidence_scores"]:
            consolidated["average_confidence"] = np.mean(consolidated["confidence_scores"])
        else:
            consolidated["average_confidence"] = 0
        
        # Assess severity based on detection counts
        total_acne_related = sum(
            count for condition, count in consolidated["condition_counts"].items()
            if any(keyword in condition.lower() for keyword in ["acne", "pimple", "pustule", "papule"])
        )
        
        if total_acne_related == 0:
            consolidated["severity_assessment"] = "clear"
        elif total_acne_related <= 5:
            consolidated["severity_assessment"] = "mild"
        elif total_acne_related <= 15:
            consolidated["severity_assessment"] = "moderate"
        else:
            consolidated["severity_assessment"] = "severe"
        
        # Model agreement analysis
        for condition in all_conditions:
            model_count = sum(
                1 for model_name, prediction in predictions.items()
                if any(det.get("class") == condition for det in prediction.get("predictions", []))
            )
            consolidated["model_agreement"][condition] = model_count / len(predictions)
        
        return consolidated
    
    def create_annotated_image(self, image_path: str, predictions: Dict, 
                              output_path: Optional[str] = None) -> str:
        """
        Create an annotated image with bounding boxes from predictions
        
        Args:
            image_path: Path to the original image
            predictions: Prediction results from RoboFlow models
            output_path: Output path for annotated image (optional)
            
        Returns:
            Path to the annotated image
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Define colors for different conditions
        colors = {
            "acne": (0, 0, 255),        # Red
            "pimple": (0, 0, 255),      # Red
            "blackhead": (0, 0, 0),     # Black
            "whitehead": (255, 255, 255), # White
            "papule": (255, 0, 0),      # Blue
            "pustule": (0, 255, 255),   # Yellow
            "normal": (0, 255, 0),      # Green
            "default": (128, 128, 128)  # Gray
        }
        
        # Process all predictions
        for model_name, prediction in predictions.items():
            if "predictions" in prediction:
                for detection in prediction["predictions"]:
                    class_name = detection.get("class", "unknown").lower()
                    confidence = detection.get("confidence", 0)
                    
                    if "x" in detection and "y" in detection:
                        # RoboFlow typically returns center coordinates
                        center_x = int(detection["x"])
                        center_y = int(detection["y"])
                        width = int(detection.get("width", 50))
                        height = int(detection.get("height", 50))
                        
                        # Convert to corner coordinates
                        x1 = center_x - width // 2
                        y1 = center_y - height // 2
                        x2 = center_x + width // 2
                        y2 = center_y + height // 2
                        
                        # Get color for this condition
                        color = colors.get(class_name, colors["default"])
                        
                        # Draw bounding box
                        cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
                        
                        # Add label
                        label = f"{class_name}: {confidence:.1f}%"
                        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
                        cv2.rectangle(image, (x1, y1 - label_size[1] - 10), 
                                    (x1 + label_size[0], y1), color, -1)
                        cv2.putText(image, label, (x1, y1 - 5), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Save annotated image
        if output_path is None:
            name, ext = os.path.splitext(image_path)
            output_path = f"{name}_roboflow_annotated{ext}"
        
        cv2.imwrite(output_path, image)
        return output_path
    
    def get_model_performance_info(self, dataset_name: str) -> Dict:
        """
        Get performance information for a specific model/dataset
        
        Args:
            dataset_name: Name of the dataset
            
        Returns:
            Performance metrics and information
        """
        if dataset_name not in self.available_datasets:
            return {}
        
        dataset_info = self.available_datasets[dataset_name]
        
        # Return available performance information
        # Note: Actual model performance metrics would need to be retrieved from RoboFlow API
        performance_info = {
            "dataset_size": dataset_info.get("images", 0),
            "classes": dataset_info.get("classes", []),
            "conditions_detected": dataset_info.get("conditions", []),
            "last_updated": dataset_info.get("created", "unknown"),
            "recommended_use_cases": []
        }
        
        # Add use case recommendations based on dataset type
        if "acne" in dataset_name:
            performance_info["recommended_use_cases"] = [
                "Acne severity assessment",
                "Lesion counting",
                "Treatment progress monitoring"
            ]
        elif "segmentation" in dataset_name:
            performance_info["recommended_use_cases"] = [
                "Detailed skin analysis",
                "Precise lesion boundaries",
                "Advanced texture analysis"
            ]
        
        return performance_info
    
    def export_analysis_report(self, image_path: str, analysis_results: Dict, 
                              output_path: str = "roboflow_analysis_report.json"):
        """
        Export comprehensive analysis report to JSON
        
        Args:
            image_path: Path to analyzed image
            analysis_results: Results from RoboFlow analysis
            output_path: Output path for the report
        """
        report = {
            "analysis_metadata": {
                "image_path": image_path,
                "analysis_timestamp": str(cv2.getTickCount()),
                "roboflow_api_version": "1.0",
                "models_used": list(analysis_results.keys()) if isinstance(analysis_results, dict) else []
            },
            "raw_predictions": analysis_results,
            "consolidated_analysis": self.analyze_predictions(analysis_results) if isinstance(analysis_results, dict) else {},
            "dataset_information": {
                name: self.get_dataset_info(name) 
                for name in self.list_available_datasets()
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"Analysis report exported to: {output_path}")
        return output_path


# Usage example and testing functions
def demo_roboflow_integration():
    """Demonstrate RoboFlow integration capabilities"""
    print("RoboFlow Integration Demo")
    print("=" * 50)
    
    # Initialize integration
    integration = RoboFlowIntegration()
    
    # List available datasets
    print("Available datasets:")
    for dataset in integration.list_available_datasets():
        info = integration.get_dataset_info(dataset)
        print(f"- {dataset}: {info['description']}")
    
    print("\nNote: Set ROBOFLOW_API_KEY environment variable to enable model predictions.")
    
    return integration

if __name__ == "__main__":
    demo_roboflow_integration()