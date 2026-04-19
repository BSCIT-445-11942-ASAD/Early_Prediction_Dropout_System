#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from model import DropoutPredictionModel

# Test the complete prediction flow
print("=== TESTING PREDICTION FLOW ===")

# Initialize model
ml_model = DropoutPredictionModel()

# Test cases with different risk levels
test_cases = [
    {"name": "High Risk Student", "attendance": 20, "marks": 25, "engagement": 15},
    {"name": "Medium Risk Student", "attendance": 65, "marks": 55, "engagement": 45},
    {"name": "Low Risk Student", "attendance": 85, "marks": 90, "engagement": 80},
    {"name": "Zero Risk Student", "attendance": 100, "marks": 95, "engagement": 95}
]

for i, test_case in enumerate(test_cases, 1):
    print(f"\n{i}. Testing: {test_case['name']}")
    
    # Make prediction
    result = ml_model.predict_risk(
        test_case['attendance'], 
        test_case['marks'], 
        test_case['engagement']
    )
    
    print(f"   Input: Attendance={test_case['attendance']}%, Marks={test_case['marks']}%, Engagement={test_case['engagement']}%")
    print(f"   Output:")
    print(f"     - Prediction: {result['prediction']}")
    print(f"     - Risk Score: {result['risk_score']}%")
    print(f"     - Risk Level: {result['risk_level']}")
    print(f"     - Explanation: {len(result['explanation'])} factors")
    
    # Verify risk level matches score
    expected_level = ml_model.get_risk_level(result['risk_score'])
    level_match = result['risk_level'] == expected_level
    print(f"     - Level Match: {level_match} ✅" if level_match else f"     - Level Mismatch: {level_match} ❌")
    
    if not level_match:
        print(f"     - Expected: {expected_level}, Got: {result['risk_level']}")

print("\n=== PREDICTION FLOW TEST COMPLETE ===")

# Test edge cases
print("\n=== EDGE CASES ===")

edge_cases = [
    {"name": "All Zero", "attendance": 0, "marks": 0, "engagement": 0},
    {"name": "All Perfect", "attendance": 100, "marks": 100, "engagement": 100},
    {"name": "Mixed Values", "attendance": 30, "marks": 80, "engagement": 60}
]

for test_case in edge_cases:
    print(f"\nTesting: {test_case['name']}")
    result = ml_model.predict_risk(
        test_case['attendance'], 
        test_case['marks'], 
        test_case['engagement']
    )
    print(f"   Risk Score: {result['risk_score']}%, Level: {result['risk_level']}")

print("\n=== EDGE CASES COMPLETE ===")
